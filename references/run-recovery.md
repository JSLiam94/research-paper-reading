# 每日任务接续与交付核验

## 触发任务与上下文恢复

定时触发执行本次自动化保存的研读任务。旧聊天中的安装、打包、询问配置等已完成请求只作背景。会话压缩后，先回读当天 daily-runs.json 指向的 reading-job.json，确认当前目标、论文清单和下一步；不要把聊天中最后一条历史用户消息自动当作新请求。触发记录不清楚时，读取宿主当前轮次的触发类型和近期任务记录再判断。用户在任务运行中发来的新指令仍按其实际含义处理。

每次领取任务保存 owner_thread_id、owner_turn_id、automation_id、run_id、checkpoint_path。不能用“聊天 active”判定另一名研读工作者还在运行：当前检查轮次本身也会使聊天 active。查的是保存的 owner_turn_id 是否仍在执行。

## 检查点与恢复

每日目录建立后立即保存“资料/reading-job.json”：date、target_count、papers、stage、next_action、index_path、registry_updated。每篇记录 id、PDF 路径、阅读笔记路径、报告路径、图像清单、阅读状态。每完成一篇或改变阶段时原子更新检查点与 daily-runs.json 的 heartbeat_at。长时间阅读全文时也及时保存已经核实的笔记，避免只存在会话摘要中。

小时补试检查的是“当天是否完成交付”，覆盖未启动、启动失败、已启动后中断、错误结束、记录过期和产物缺失。已有 started_at 或 in_progress 不构成跳过理由。原 owner 轮次已结束且交付未完成时，沿用当天 run_id、目录与已有文件接续；不重新选十篇，不新开重复目录。原 owner 确仍在运行则不启动第二个工作者。宿主状态不明时先核实，单靠心跳时间不能证明进程死亡。

## 交付核验

使用当前 Python 执行：

```text
python scripts/check_daily_delivery.py --root <研读根目录> --date <北京时间日期> --owner-state <active|exited|unknown> --current-turn <当前轮次ID>
```

脚本只读文件，owner-state 由宿主实际记录提供。脚本检查目标篇数、唯一论文 ID、PDF 与 Word 的配对路径和 SHA-256、文件格式、渲染页、原图与人工视觉检查记录、索引和注册表更新标记。脚本验证证据是否齐全，不代替全文阅读或视觉验收。

reading-job.json 每篇交付时补齐：pdf_sha256、report_sha256、agent_status=report_ready；qa.word_reviewed=true、qa.rendered_pages（相对根目录的渲染页路径）；figures 每项 path、sha256、source_checked、word_checked。有图论文不能用空 figures 通过；确无原图的论文说明 no_original_figures_reason。图片经原 PDF、PNG 和 Word 对照后再填写检查结果。index_path 指向实际阅读索引；阅读记录更新完成才设 registry_updated=true。

脚本返回 delivery_verified=true 后才写 completed，随后取消当天剩余补试并核验次日任务。若返回未完成，继续 next_action；一次聊天正常结束不等于研读成功，不能用技能打包完成替代交付。实际阻塞时保存具体断点和下一步，保留当天补试，向用户说明缺少的产物。最终答复前再运行一次核验。

共享包不含任何成员的检查点、阅读笔记或运行记录。
