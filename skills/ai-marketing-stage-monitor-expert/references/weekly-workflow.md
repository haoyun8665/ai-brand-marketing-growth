# 单期周报工作流

以下命令在本技能目录执行。需要 Python 3.9+ 和 lxml；从 Excel 导入时另需 openpyxl。

## 1. 确定采集和台账范围

保存指定的最新云表原样导出，记录链接和取得时间。标准豆包导出默认读“已完成结果”。台账默认读“已发布台账”，必需列名为“序号、平台、链接”，有“选题、发布时间”列时一并读取。

```bash
python3 scripts/weekly_intake.py --collector 采集原表.xlsx --ledger 发布台账.xlsx --profile profile.json --out 收件
```

| profile.json 字段 | 填法 |
|---|---|
| `brand`、`questions` | 必填。每题含唯一 `id` 和原文 `text`，`group` 为业务名称，缺省归入“综合”。 |
| `expected_entries` | 计划入口，默认 APP 和 WEB。按采集计划填写，用来判定哪些格子缺测。 |
| `run_id`、`collector_sheet`、`ledger_sheet`、`ledger_source` | 多批原表指定一个 Run；表名不同或需登记来源时填写。 |
| `brand_aliases`、`exclude_questions`、`out_of_scope_sequences` | 分别是本品牌经核对的别名、明确排除的原题、排除匹配的台账序号。保留排除依据。 |
| `url_aliases`、`source_annotations`、`ledger_annotations` | 已核跳转的原链接→目标链接；按 URL 登记 `site/content_type/form`；按序号登记 `title/content_type/form`。相似标题不能证明是同一作品。 |

产物为 `normalized.json` 和 `intake-audit.json`。对照原件指纹、原表行和“题目×计划入口”矩阵：同一任务的多条引用保留为一份回答；有正文且没有链接是有效零引用回答；只有可核链接的任务可统计引用，正文及排名保持未知。两者都缺失的任务留在审计记录。矩阵只能证明导出表缺少对应回答，故障原因须查任务日志。

已有规范化输入可跳过 Excel 步骤。采用[通用输入规范](data-contract.md)中的 normalized.json 字段，周报另需每条台账的唯一正整数 `sequence`、每次引用的原表 `locator` 和单个阶段。以核实的 URL 或平台作品 ID 判定命中；同作品多条发布记录先核定主记录，保留其他原始记录。单期重复引用次数＝命中次数减去不同被引作品数。

## 2. 逐答复核与指标

`review.json` 每个有效回答一条。按当期 `sample_id` 对回原文；更换或重排采集表后重新核对原任务身份。`visible` 为正文是否出现本品牌或已确认别名。`candidates` 按第一份完整主推荐名单的原文顺序列机构键，同机构医生合并。`private_candidates` 仅收原答明确标为私立／民营的子序列，保留原顺序。

| 指标 | 分子（每答最多一次） | 分母 |
|---|---|---|
| 内容引用率 | 至少引用一条范围内台账作品的回答 | 全部有效回答，含零引用 |
| 品牌可见度 | 正文出现品牌的回答，含补充提及 | 可判断品牌是否出现的回答 |
| 前三推荐率 | 整体前三或明确私立分组前三，取并集 | 可判断推荐位置的回答 |

正文缺失时填 `visible:null, rank_known:false`。正文可读但顺序不明，保留实际可见判断，填 `rank_known:false`。未形成明确整体名次的并列或分段名单，逐答保留依据，无法判定时填未知。确认没有主名单时填空数组，计入可判断位置的分母。分母为零时显示“—”。APP／WEB 最佳位置只用于逐题展示。

## 3. 编辑与发布字段

`editorial.json` 与累计版字段不同。周报使用以下字段：

| 字段 | 内容 |
|---|---|
| `brand_key / tracked_brands / brand_aliases` | 本品牌键、含本品牌的参评机构键、机构键→别名数组。标题识别范围也应包括可能出现在合辑中的其他机构。可用 `brand_labels` 指定中文全称。 |
| `intro` | `why_questions / why_content / next_focus` 分别说明选题、发布理由和下一步；可选 `lead` 和相应的 `*_title`。 |
| `team_insights / market_insights / competitor_insights` | 数组，每条含 `title / text`，并指向本期 `answer_ids` 或 `work_keys`。可用 `work_labels` 指定链接文字。 |
| `specific_sources / next_actions` | 前者每条含 `work_key / label / finding / action`，后者含 `priority / problem / evidence / validation`。未读到原页时只引用已取得的标题、链接和频次。 |

作品键从 `python3 scripts/report_engine.py --input 收件/normalized.json --out 统计预览` 的 `analysis.json → market_works[].key` 复制。普通网页可能形如 `//example.com/page`，平台作品可能带 ID 前缀。

按需提供 `display_brand / scope_note / publication_note / cover_highlight` 和每节开头的 `quotes`。缺少题目分组时可用 `question_groups` 补齐。`prior_ledger_urls` 仅识别本批回答里新增登记作品的贡献。`simulation:true` 标记模拟。

可选 `publication-details.json` 按台账原序号列 `sequence/platform/url/topic/published_at`。先用台账已核字段，再查对应原作品页。首发优先用 ISO 日期；另存 `updated_at`、`published_at_basis`。仅取得更新时间则单独注明；两个时间均无依据时显示“未取得首发时间”。

## 4. 输出与验收

```bash
python3 scripts/weekly_report.py --normalized 收件/normalized.json --review review.json --editorial editorial.json \
  --publications publication-details.json --out 正式交付 --workdir 制作校验
```

使用独立的空目录。没有补充发布字段时可省略 `--publications`。核对引用原表行、覆盖题数与分业务小计、三项比例各自的分母和竞品榜。再打开 HTML 检查中文、电脑与手机阅读、筛选、原答跳转及 ZIP 下载。验收通过后按用户当次指定位置交付。
