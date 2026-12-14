# Research Paper Reading

用于追踪科研文献和精读论文的 Codex Skill。支持按研究方向、作者和机构筛选论文，保存原文与中文 Word 报告，维护个人阅读索引，并从中断位置继续研读。

## 安装

在已安装 Git 和 Codex 的电脑上，将仓库克隆到个人技能目录。若目标目录已有同名技能，请先检查已有版本和本地修改。

```sh
git clone https://github.com/JSLiam94/research-paper-reading.git "${CODEX_HOME:-$HOME/.codex}/skills/research-paper-reading"
```

也可下载仓库 ZIP，解压后把包含 `SKILL.md` 的目录改名为 `research-paper-reading`，放入 `~/.codex/skills/`。

## 开始使用

在 Codex 新会话中发送以下内容。

> 使用 $research-paper-reading，开始首次配置，请用询问框逐项询问我。配置完成后立即开始今天的论文研读。

每位使用者独立设置保存目录、每天阅读篇数、研究方向、优先级和北京时间的阅读时刻。如需每天自动执行，请明确提出设置定时任务，并核对首次运行时间。

## 资料与隐私

建议将论文和阅读记录保存在仓库外。仓库提供空白关注库和配置模板。请勿提交个人配置、作者联系资料、阅读记录或第三方论文全文。

[团队使用指南](references/team-use.md) · [报告规范](references/report-spec.md) · [任务恢复与交付核验](references/run-recovery.md)

## 许可证

本项目的原创代码、模板和文档采用 [MIT 许可证](LICENSE)，允许使用、修改、分发和商用。分发时请保留版权声明和许可声明。第三方论文、图片、数据集及依赖项的使用须遵循各自的许可条款。
