#!/usr/bin/env python3
"""Inspect a daily reading checkpoint and verify delivery evidence; read-only."""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile, BadZipFile


def inspect(root, date, owner_state="unknown", current_turn=None):
    root = Path(root).resolve()
    ledger = root / "资料/daily-runs.json"
    run = json.loads(ledger.read_text()).get("runs", {}).get(date, {}) if ledger.exists() else {}
    errors = []

    def path(value):
        p = (root / value).resolve()
        if not p.is_relative_to(root):
            raise ValueError("Artifact outside reading root")
        return p

    job_ref = run.get("checkpoint_path")
    if not job_ref or not path(job_ref).is_file():
        errors.append("missing_checkpoint")
        job = {}
    else:
        job = json.loads(path(job_ref).read_text())
    target = run.get("target_count", job.get("target_count", 0))
    papers = job.get("papers", [])
    if not isinstance(target, int) or target < 1 or len(papers) != target:
        errors.append("paper_count_does_not_match_target")
    if job.get("date") != date:
        errors.append("checkpoint_date_mismatch")
    ids = [p.get("id") for p in papers]
    if len(ids) != len(set(ids)) or any(not i for i in ids):
        errors.append("missing_or_duplicate_paper_id")
    complete = 0
    for paper in papers:
        failures = []
        for key in ("pdf_path", "report_path"):
            ref = paper.get(key)
            p = path(ref) if ref else None
            if p is None or not p.is_file() or not p.stat().st_size:
                failures.append("missing_" + key)
                continue
            if key == "pdf_path" and not p.read_bytes().startswith(b"%PDF-"):
                failures.append("invalid_pdf")
            if key == "report_path":
                try:
                    with ZipFile(p) as z:
                        z.read("word/document.xml")
                except (BadZipFile, KeyError):
                    failures.append("invalid_docx")
            if paper.get(key.replace("_path", "_sha256")) != hashlib.sha256(p.read_bytes()).hexdigest():
                failures.append("unverified_or_changed_" + key)
        if paper.get("pdf_path") and paper.get("report_path"):
            if Path(paper["pdf_path"]).stem != Path(paper["report_path"]).stem:
                failures.append("pdf_word_names_differ")
        if paper.get("agent_status") != "report_ready":
            failures.append("reading_not_ready")
        qa = paper.get("qa", {})
        if qa.get("word_reviewed") is not True:
            failures.append("word_review_pending")
        pages = qa.get("rendered_pages", [])
        if not pages or any(not path(p).is_file() for p in pages):
            failures.append("rendered_pages_missing")
        figures = paper.get("figures", [])
        if not figures and not paper.get("no_original_figures_reason"):
            failures.append("figures_missing")
        for fig in figures:
            p = path(fig["path"]) if fig.get("path") else None
            if p is None or not p.is_file():
                failures.append("figure_missing")
            elif fig.get("sha256") != hashlib.sha256(p.read_bytes()).hexdigest():
                failures.append("figure_changed_or_unverified")
            if fig.get("source_checked") is not True or fig.get("word_checked") is not True:
                failures.append("figure_review_pending")
        if failures:
            errors.append({"paper": paper.get("id"), "checks": failures})
        else:
            complete += 1
    index_ref = job.get("index_path")
    if not index_ref or not path(index_ref).is_file():
        errors.append("index_missing")
    if job.get("registry_updated") is not True:
        errors.append("registry_update_pending")
    ready = not errors
    owner = run.get("owner_turn_id")
    if ready:
        decision = "delivery_verified"
    elif owner and owner == current_turn:
        decision = "continue_current_run"
    elif owner and owner_state == "active":
        decision = "existing_worker_active"
    elif owner_state == "exited" or not run:
        decision = "resume_required" if run else "start_required"
    else:
        decision = "verify_owner_then_resume"
    return {"date": date, "decision": decision, "delivery_verified": ready,
            "target_count": target, "verified_paper_count": complete,
            "recorded_status": run.get("status"), "owner_turn_id": owner,
            "checkpoint_path": job_ref, "checks": errors}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", required=True)
    p.add_argument("--date", required=True, help="Beijing date YYYY-MM-DD")
    p.add_argument("--owner-state", choices=["active", "exited", "unknown"], default="unknown")
    p.add_argument("--current-turn")
    a = p.parse_args()
    print(json.dumps(inspect(a.root, a.date, a.owner_state, a.current_turn), ensure_ascii=False, indent=2))
