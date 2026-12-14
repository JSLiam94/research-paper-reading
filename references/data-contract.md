# 本地数据约定

先取得使用者提供的绝对根目录；同一会话已指定的路径或明确选用的已配置库可沿用。没有指定时先询问路径并等待回复，不默认当前工作目录。共享 skill 中不硬编码任何个人路径。

```text
用户指定的根目录/
  资料/                       # 跨日期的配置与关注库
    config.json
    watchlist.json
    watchlist.xlsx
    papers.jsonl
    search-log.jsonl
    daily-index.json
    pending-reading.json
  YYYY-MM-DD-主题-关键idea/
    01-内容概括-[会议-年份]作者-机构-文章题名.pdf
    01-内容概括-[会议-年份]作者-机构-文章题名.docx
    02-内容概括-[会议-年份]作者-机构-另一篇题名.pdf
    02-内容概括-[会议-年份]作者-机构-另一篇题名.docx
    资料/
      阅读核查与证据边界.txt
      reading-index.md
      论文简称-metadata.json
      论文简称-report.json
      论文简称-figures.json
      论文简称-fig2.png
```

每日目录第一层只放最终 PDF、Word 和一个“资料”文件夹，不建 paper-slug 或 daily 中间层。每日辅助资料尽量平铺，用论文简称消歧；确需保留历史版本和渲染验收时，在“资料/历史版本”和“资料/排版检查”内保存。临时中间件也不得散落每日第一层。日索引放“资料”，daily-index.json 的值相对用户根目录直接指向每日文件夹；当天续跑复用已建目录，重命名时更新全部索引与引用。

pending-reading.json 保存未处理的关注更新，每项含 canonical_id／source_url、发现日期、priority、pending_reason、下一步；首用为空，不能用每日默认数量抹掉队列。每次每日检索先读队列，完成后以论文索引和报告路径为凭移出。日索引中的含空格文件链接用尖括号包住目标或URL编码，确保可点击。

## 文件命名

严格采用 `01-内容概括-[期刊或会议-年份]代表作者-机构-文章名称.pdf` 的结构，Word 使用完全相同的文件名主体和 `.docx` 扩展名。文件中不保留上述占位说明；由实际发表信息、代表作者、署名机构和原文标题生成。无正式发表证据用实际预印本平台名或“预印本”，年份取该版本实际年份。

### 每日编号与排序

先完成当天选文和排序，再为 PDF、Word 成对编号。编号每天从 `01` 开始连续递增；超过 99 篇时整天统一采用三位或足够位数，保证按文件名字典序即可得到阅读顺序。`内容概括` 通常为 4—10 个汉字，概括任务、机制或核心 idea，例如“细粒度报告评估”“诊断事实监督”“跨机构模型适配”；使用具体内容，不写“重要论文”“新研究”等空泛词。

排序采用以下顺序：
1. **期刊／会议层级优先**：按用户领域中公认的综合顶刊、领域顶刊／顶会、其他高质量期刊会议等层级判断；综合顶刊与领域顶刊顶会如何分组依该领域实际情况。不同领域不直接按影响因子比较，已核实接收的论文可按其会议／期刊归组。保留正式发表或接收证据，预印本单列在正式期刊会议组之后，不按拟投稿目标提升层级。
2. **同层级按内容相关程度**：依据用户确认的研究对象、问题、任务、数据和方法判断，直接相关优先于邻近迁移主题；机构或作者名气不替代内容相关性。
3. 同层级、同相关程度时，较新版本优先，再按规范题名稳定排序。

将 `daily_order`、`short_topic`、`venue_tier`、`relevance_reason`、`sort_reason` 与 `sort_policy` 保存到论文元数据和每日“资料/reading-order.json”，日索引按同一顺序展示。层级是本次研读排序分组，记录实际依据，不假称存在统一官方总排名。用户指定顺序时优先采用。

补齐论文或调整排序时，重新计算当天序号，成对重命名 PDF 与 Word，同时更新 papers.jsonl、每日索引、图像来源、报告元数据、运行记录等所有本地路径引用。保留重命名前后的映射在“资料”；校验文件内容哈希不变、无重名覆盖、无重复或缺号以及一篇一对文件。短内容标签只用于文件名和索引，不替换论文原题或 Word 的主题标题。

“最有影响力”不能只从作者排序推断。优先用户明确关注且与主题相关的领衔／通讯作者，说明 selection_reason；有可靠代表作、团队角色证据时据此选择。多名无法合理区分者可并列，记录 display_author_selection，不声称存在客观唯一排名。机构对应所选作者在该篇论文中的署名，可用已核实的机构简称；多机构保留完整映射在元数据。

将 `: ： / \\ ? * \" < > |`、控制符及换行换成 `-`；去掉末尾空格和点，兼容 Windows 保留名。完整标题保存在 metadata。通常保留完整题名；超过单组件约240 UTF-8字节时保留编号和内容概括，缩短后方标题并附稳定哈希；PDF 和 Word 按较长的 `.docx` 扩展名共同计算主体长度，保证主体一致，同名异文也附哈希，绝不覆盖。scripts/archive_names.py 提供同一命名规则。保留原文件名和 SHA-256，重命名不修改 PDF 内容。

根目录/资料/config.json：schema_version、project_root（用户指定根目录）、storage_dir（根目录/资料）、timezone（固定为Asia/Shanghai，北京时间UTC+08:00）、daily_fulltext_target、candidate_limit、lookback_days、last_successful_search_at、automation（status、kind、primary_task_id、retry_task_id、expected_reading_time、search_start_time、timezone、lead_minutes=30、retry_interval_minutes=60、schedule_next_day_during_reading、cancel_remaining_retries_after_success、next_scheduled_for；未配置时status为not_configured、时间和任务标识为null）。

watchlist.json 为唯一权威库，watchlist.xlsx 为日常查看导出，不再以 CSV 作为当前查看文件。顶层含 schema_version、revision、updated_at、institutions、authors、changes。首次迁移成功后将旧 CSV 放入当日“资料/历史版本”，保留原数据。

XLSX 主表“作者与已读文章”只保留六列：相关程度、英文名、中文名、机构、用户已读篇数、用户已读文章。每位作者的全部用户已读文章放在同一个单元格，以“1. 完整题名”逐篇换行、自动换行显示，并调整行高保证全文可见；按论文唯一标识去重，保留所有标题。邮箱、主页、机构英文名、完成研读篇数、研究关联及来源放“作者资料”工作表。主表冻结标题与姓名列、启用筛选；列宽和行高随完整内容调整，长题名逐篇换行，保持正常可读字号，删除面向读者的状态解释、技术 ID 和旁侧说明区。空缺姓名、邮箱和来源留空。

表格主体黑白，作者姓名采用温馨柔和的绿色配色：重点相关用深绿 #355F47 底白字，高度相关用鼠尾草绿 #55775E 底白字，相关用浅绿 #E7F0E4 底深绿 #294B35 字；同时保留文字等级。研究关联依据用户确认领域、直接相关论文和作者角色，保存在作者资料及 JSON 中。中文名通过机构、论文或公开职业邮箱匹配身份；机构译名来源保存在 JSON。相关性排序与 watch_status 分开维护。

用户已读文章与篇数从 papers.jsonl 中当前或历史版本的 user_read=true 记录生成，按作者 ID 和 canonical_id／aliases 去重，每篇只计一次。用户通过询问框确认已读后，先原子保存其原始回答、日期及对应论文的阅读状态，回读核实，再刷新列表。完成研读篇数单独统计曾达到 fulltext_read 或 report_ready 的不同论文，放在作者资料表。生成报告与用户阅读分开记录；统计解释和核查提醒写入独立 TXT。更新关注库、完成研读、确认已读或合并论文 ID 后，重新导出 XLSX。可用 scripts/build_watchlist.mjs，参数依次为 watchlist.json、papers.jsonl、输出 xlsx、可选预览目录；通过宿主依赖工具定位 Node 与 @oai/artifact-tool，在临时目录解析依赖。导出后预览每个工作表和全部变更区域，核对完整文章列表、篇数公式、筛选及冻结窗格，确认姓名、机构、长题名与数字均可读，无截断、遮挡、乱码和公式错误。主表只保留六列；邮箱、来源和研读统计放作者资料表，不把维护日志塞入主表。

所有生成文件中的防御性说明统一归入每日“资料/阅读核查与证据边界.txt”，按论文或作者分组。JSON 中用 audit_note_ref／limitations_ref 记录该 TXT 路径，保留必要的结构化事实状态和来源。正文中的任务定义、适用实验条件、负结果及科学论证继续保留。

机构：id、name、aliases、official_urls、research_topics、watch_status、source、verified_at。
作者：id、name、aliases、institution_ids、affiliations（name、context、source、as_of）、roles、emails（address、source、verified_at）、urls、watch_status、added_reason、last_checked_at、identity_notes。

机构及作者补充 name_zh、name_zh_source、name_zh_status；作者另含 name_zh_checked_at、relevance_level、relevance_reason、relevance_as_of。论文补充 author_ids 和 authors_source（来源 PDF、页码、核实日期）；缺少作者映射先核对论文首页，不以邮箱或姓名相似度自动归并。

watch_status：focus（用户点名）、related（指定论文合作者）、suggested（待加入）、inactive。跟踪 focus 和 related，优先 focus。邮箱未公开用空数组；同名不自动合并。论文与当前机构分开；邮箱变更保留历史出处。中文名无来源就保留英文。

更新前读最新 revision，保存前核对，变更 revision+1；临时文件和目标放同目录原子替换。冲突重新合并，禁止覆盖未知更新。

papers.jsonl 每条：canonical_id、title、authors、publication_status、first_public_date、version、version_date、source_urls、pdf_sha256、pdf_path、report_path、agent_status、user_read、user_read_at、recommended_at、agent_read_at、figure_manifest、tags、limitations。ID 优先 doi:DOI，其次 arxiv:不含版本号，最后 local:SHA256；后续发现正式 ID 保留旧别名。

agent_status：discovered / abstract_screened / fulltext_pending / fulltext_read / report_ready。user_read：true / false / null，未知用 null；生成报告不设 true。metadata 保留原文件名、页数、上传与线上版本核查；来源页码使用 PDF 从 1 开始页序。

每条论文另含 aliases、current_version、versions。versions 是数组，每项保存 version、version_date、pdf_path、pdf_sha256、report_path、agent_status、user_read、agent_read_at、change_type、parent_version、diff_report_path、changes_summary。顶层状态仅反映 current_version；旧版已读不得自动迁移到新版本。v2 等更新将旧版存入该日“资料/历史版本/论文简称-v1/”，最新 PDF 和 Word 仍直接放在每日目录；新论文计数为0，版本更新计数为1。没有实质变化也保留核查记录。

作者增加 email_status：verified_public / not_found_after_check / unverified；附 email_checked_sources、email_checked_at。仅论文未列邮箱不足以断言网上未公开，标记 unverified 或“论文未披露，其他来源未核实”。

检索日志增加 run_status：success / partial_failure / failed / offline_not_run。只有全部计划来源成功时推进全局 last_successful_search_at；部分成功则在 source_checkpoints 保存各源进度，下轮重查失败源并保留7天重叠。离线演练不改变实际查询检查点。

报告脚本 JSON：title（主题标题）、subtitle、sections；每节含 heading、blocks，可设 page_break_before。为兼容旧记录也读取 pages。block 类型 paragraph（text，支持 **重点**）、heading（text，作为二级标题）、table（headers、rows）、figure（path、caption、width_cm）。figure.caption 为带讲解的完整图注，不只是图名。相对图片路径以 JSON 所在目录为基准。内容先精读核验，脚本仅排版。PDF 和 DOCX 共用规范文件名主体，仅扩展名不同，不加报告后缀。

subtitle 中的日期为文章发表日期，按 report-spec.md 核实；不使用 agent_read_date 或系统当前日期。论文记录与报告源 JSON 的 publication_metadata 保存 publication_date（YYYY-MM-DD、YYYY-MM 或 YYYY）、publication_date_kind（formal_publication／preprint_first_publication／unresolved）、publication_date_precision（day／month／year）及 publication_date_source（官方来源 URL）。unresolved 的日期和精度为空，subtitle 省略日期。agent_read_date／agent_read_at 继续单独保存真实研读时间。

每日调度记录 daily-runs.json：按北京时间（Asia/Shanghai）的日期保存 run_id、status、started_at、heartbeat_at、completed_at、产物路径、失败原因、next_scheduled_for、schedule_verified_at、retry_cancelled_at、retry_cancel_verified。成功交付后取消当天剩余补试，回读真实调度后才标记取消已核实。期望阅读时刻与保存目录按用户配置；所有日期及时间计算统一使用北京时间（Asia/Shanghai），时间戳保存+08:00偏移。

## 首次使用偏好字段

团队包中的 assets/config.template.json 保存未回答的配置结构，assets/watchlist.seed.json 保存空作者与机构数组。只有当前成员回答保存目录后才在其根目录“资料”建立个人文件；填写已确认目录，并将对应 question_id 的原始回答和保存状态一同记录。模板不代表任何已完成问答，个人字段、实际调度时区与任务标识随该成员的回答和实际工具结果填写。

config.json 中增加：
- daily_fulltext_target：用户选择的每日完整研读篇数，正整数；初次未回答为null。daily_fulltext_target_recommended为10，仅用于推荐；daily_fulltext_target_confirmed记录是否得到用户明确回答。旧版缺失确认标识时，不把历史默认值当作已确认。
- research_interests：confirmed_topics（用户确认的领域、研究对象、数据类型或任务）、priority_order（由高到低）、suggested_topics（来自相关记忆或当前对话的候选，每项含topic、brief_reason、source_type、adopted）。未采纳候选不限制检索。
- preferences_updated_at：北京时间ISO时间；preference_sources记录数量及领域来自用户哪个明确选择，避免将推荐或历史推断混为用户决定。

数量与领域在用户作答后原子保存；已有库只合并变更字段。记忆检索仅保存必要的研究主题摘要，不将原始记忆、无关私人信息或绝对个人记忆路径打包分享。用户可以之后修改数量与领域，当前明确要求优先于历史配置。

## 配置问答进度

config.json的onboarding包含status（in_progress / awaiting_answer / complete）、current_question_id、updated_at、questions。questions逐项保存question_id、status（not_asked / awaiting_answer / answered / saved）、raw_answer、saved_fields、saved_at。最多一个问题处于awaiting_answer；答案原子写入目标字段后回读一致才记saved并推进下一问题。旧版默认值不能充当raw_answer。用户主动给出多项答案可逐项保存，不必重复询问。

保存目录、每日数量、关注领域与优先级、期望阅读时间全部确认并保存后，onboarding才为complete。等待期间记录待答位置；后续回复先恢复该位置。没有用户指定保存目录时暂留当前会话，取得目录后立即落盘，不自行选目录。

重新确认全部配置时：旧onboarding归档到onboarding_history；新onboarding包含session_id、reconfirm_all=true、question_channel=question_box、status与current_question_id。五个问题ID依次为project_root、daily_fulltext_target、research_interests、research_interest_priority、expected_reading_time。保留现有有效偏好，问题中可记录previous_value供建议；用户确认后逐项替换，不把previous_value作为新一轮答案。

调度验证字段：automation.scheduler_timezone（由实际调度证据确认）、scheduler_timezone_verified_at、next_run_actual_beijing、next_run_nominal_beijing、retry_next_run_actual_beijing、retry_next_run_nominal_beijing、schedule_verification_source。实际与名义触发时间来自宿主调度元数据或界面，而非从期望时间复制；原始epoch需核对秒/毫秒单位。timezone仍为用户时间Asia/Shanghai。保留时区纠错记录，不将曾经仅检查规则的结果视为真实调度验证。

首次排程确认增加question_id=schedule_time_confirmation，位于五项基础配置和真实任务创建核验之后。automation.schedule_time_confirmation含status（awaiting_answer / correction_needed / confirmed）、presented_schedule、raw_answer、confirmed_at。automation.time_conversion_rule含user_timezone、scheduler_timezone、conversion_method、date_rollover、primary_example、retry_example、verification_source、verified_at。用户回答前不能标confirmed；确认后回读字段并同步写根目录/资料/定时任务与时区说明.txt。该TXT为个人部署说明，不打包进团队skill。
