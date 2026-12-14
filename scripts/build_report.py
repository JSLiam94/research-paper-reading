#!/usr/bin/env python3
"""Build a black-text Songti/Times New Roman DOCX from verified report JSON."""
import argparse
import json
import re
from pathlib import Path
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

def font(obj, size=None):
    obj.font.name = "Times New Roman"
    obj.font.color.rgb = RGBColor(0, 0, 0)
    if size: obj.font.size = Pt(size)
    pr = obj.element.get_or_add_rPr()
    rf = pr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts"); pr.insert(0, rf)
    for k,v in {"ascii":"Times New Roman","hAnsi":"Times New Roman","eastAsia":"宋体","cs":"Times New Roman"}.items():
        rf.set(qn("w:"+k), v)
    for k in ("asciiTheme","hAnsiTheme","eastAsiaTheme","cstheme"):
        rf.attrib.pop(qn("w:"+k), None)

def edge(pr, name, val, size):
    e=OxmlElement("w:"+name)
    for k,v in {"val":val,"sz":str(size),"color":"000000"}.items(): e.set(qn("w:"+k),v)
    pr.append(e)

def table(doc, block):
    rows=block["rows"]; headers=block["headers"]
    if not headers or any(len(r)!=len(headers) for r in rows): raise ValueError("Invalid table dimensions")
    t=doc.add_table(rows=1, cols=len(headers)); t.autofit=True
    borders=OxmlElement("w:tblBorders")
    for e in ("top","bottom","left","right","insideH","insideV"): edge(borders,e,"nil",0)
    t._tbl.tblPr.append(borders)
    for i,h in enumerate(headers): t.rows[0].cells[i].text=str(h)
    for row in rows:
        for c,v in zip(t.add_row().cells,row): c.text=str(v)
    for i,row in enumerate(t.rows):
        trpr=row._tr.get_or_add_trPr(); trpr.append(OxmlElement("w:cantSplit"))
        if i==0: trpr.append(OxmlElement("w:tblHeader"))
        for cell in row.cells:
            cb=OxmlElement("w:tcBorders")
            if i==0: edge(cb,"top","single",8); edge(cb,"bottom","single",4)
            if i==len(t.rows)-1: edge(cb,"bottom","single",8)
            cell._tc.get_or_add_tcPr().append(cb)
            for p in cell.paragraphs:
                p.paragraph_format.space_after=Pt(5)
                p.paragraph_format.space_before=Pt(5)
                for r in p.runs: font(r,10); r.bold=(i==0)
    doc.add_paragraph().paragraph_format.space_after=Pt(0)

def chinese_number(n):
    digits = "零一二三四五六七八九"
    if n < 10: return digits[n]
    if n < 20: return "十" + (digits[n % 10] if n % 10 else "")
    if n < 100: return digits[n // 10] + "十" + (digits[n % 10] if n % 10 else "")
    return str(n)


def rich_text(p, text):
    for i, part in enumerate(re.split(r"\*\*(.*?)\*\*", str(text))):
        if part:
            r=p.add_run(part); font(r)
            if i % 2: r.bold=True


def indent(p, size=11):
    p.paragraph_format.first_line_indent=Pt(size*2)
    p._p.get_or_add_pPr().find(qn("w:ind")).set(qn("w:firstLineChars"),"200")


def heading_text(text):
    return re.sub(r"^(?:[一二三四五六七八九十百]+、|[（(][一二三四五六七八九十百]+[）)])\s*", "", text)


def validated_subtitle(data):
    text = data.get("subtitle", "")
    if re.search(r"(?:研读|阅读|生成)日期", text):
        raise ValueError("Subtitle must use the paper publication date, not a reading or generation date")
    meta = data.get("publication_metadata")
    if not meta:
        if re.search(r"\d{4}(?:年\d{1,2}月|[-/]\d{1,2}[-/]\d{1,2})", text):
            raise ValueError("Dated subtitle requires verified publication_metadata; see references/report-spec.md")
        return text
    date = meta.get("publication_date")
    kind = meta.get("publication_date_kind")
    if kind == "unresolved" and not date:
        return text
    if kind not in ("formal_publication", "preprint_first_publication"):
        raise ValueError("Invalid publication_date_kind")
    if not isinstance(date, str) or not re.fullmatch(r"\d{4}(?:-\d{2}){0,2}", date):
        raise ValueError("Publication date must preserve verified year, month or day precision")
    parts = date.split("-")
    if meta.get("publication_date_precision") != {1: "year", 2: "month", 3: "day"}[len(parts)]:
        raise ValueError("Publication date precision does not match the date")
    if not meta.get("publication_date_source"):
        raise ValueError("Publication date source is required")
    display = "".join(str(int(value)) + unit for value, unit in zip(parts, ("年", "月", "日")))
    if display not in text and date not in text:
        raise ValueError("Subtitle does not contain the verified publication date")
    if kind == "preprint_first_publication" and "预印本首发" not in text:
        raise ValueError("Preprint date must be labelled 预印本首发")
    return text


def build(src, out):
    data=json.loads(src.read_text(encoding="utf-8")); doc=Document()
    subtitle = validated_subtitle(data)
    title=data["title"].replace("精读报告", "").replace("阅读报告", "").strip()
    if not title: raise ValueError("A descriptive subject title is required")
    sections=data.get("sections",data.get("pages"))
    if not sections: raise ValueError("sections or pages is required")
    sec=doc.sections[0]
    sec.page_width=Cm(21);sec.page_height=Cm(29.7)
    sec.top_margin=Cm(1.9);sec.bottom_margin=Cm(1.8)
    sec.left_margin=Cm(2);sec.right_margin=Cm(2)
    for style in doc.styles:
        if style.type in (1,2): font(style)
        if style.type == 1:
            pr=style.element.find(qn("w:pPr"))
            if pr is not None:
                for border in list(pr.findall(qn("w:pBdr"))): pr.remove(border)
    for name,sz in [("Normal",11),("Title",18),("Subtitle",10),("Heading 1",15),("Heading 2",12),("Caption",9)]:
        font(doc.styles[name],sz)
    norm=doc.styles["Normal"].paragraph_format
    norm.line_spacing=1.15;norm.space_after=Pt(7)
    doc.styles["Title"].paragraph_format.space_after=Pt(10)
    doc.styles["Subtitle"].font.italic=False
    doc.add_paragraph(title,"Title").runs[0].bold=True
    if subtitle: doc.add_paragraph(subtitle,"Subtitle")
    for b in data.get("intro",[]):
        p=doc.add_paragraph();rich_text(p,b["text"]);indent(p)
    h1=0
    for section in sections:
        h2=0
        if section.get("heading"):
            h1+=1
            p=doc.add_heading(chinese_number(h1)+"、"+heading_text(section["heading"]),1)
            if section.get("page_break_before"): p.paragraph_format.page_break_before=True
        for b in section["blocks"]:
            kind=b["type"]
            if kind=="paragraph":
                p=doc.add_paragraph();rich_text(p,b["text"]);indent(p)
            elif kind=="heading":
                h2+=1;doc.add_heading("（"+chinese_number(h2)+"）"+heading_text(b["text"]),2)
            elif kind=="table": table(doc,b)
            elif kind=="figure":
                p=Path(b["path"])
                if not p.is_absolute(): p=src.parent/p
                para=doc.add_paragraph();para.paragraph_format.keep_with_next=True
                para.add_run().add_picture(str(p),width=Cm(min(b.get("width_cm",17),17)))
                para=doc.add_paragraph(style="Caption");rich_text(para,b["caption"]);indent(para,9)
                para.paragraph_format.keep_together=True
            else: raise ValueError("Unknown block: "+kind)
    for p in doc.paragraphs:
        for r in p.runs: font(r)
    out.parent.mkdir(parents=True,exist_ok=True);doc.save(out)
    print(out)

if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("input",type=Path);ap.add_argument("output",type=Path)
    args=ap.parse_args();build(args.input,args.output)
