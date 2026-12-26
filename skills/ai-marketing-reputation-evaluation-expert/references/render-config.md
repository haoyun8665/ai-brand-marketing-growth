# 生成配置：report.json

生成器负责保留锁定版式与原始证据，不自动做品牌识别、推荐判位或行业事实审定。先按data-contract从Excel形成真实分析底稿，再准备以下JSON。不可把演示配置作为商务数据。

## 顶层字段

| 字段 | 类型与用途 |
|---|---|
| brand_display | 用户确认的报告名称，不用于改写原答 |
| products | `[{"id":"稳定英文ID","label":"显示名称"}]`；单品牌也用一项 |
| sample_date / platform_label | 原件的真实采样日期/范围、真实平台中文名 |
| hero | premise、finding、accent、summary、objective_eyebrow、objectives（2—4个字符串）、objective_note；可另给objective_scope |
| metric_scope / metric_definition | 三项基线的范围说明；多产品题组与分母必须可理解 |
| metrics | citation、visibility、top3三个键，见下文 |
| questions | 全部真实原题、客户任务和逐题分析 |
| answers | 全部合格原答，原始正文及逐次引用，不相似去重 |
| sections | 下列12节及各自的已审查分析内容 |
| reputation_reviews | 按目标产品或品牌分别提供的舆情复核，见下文 |
| source | filename、sha256；来源详情可在evidence_scope_html给出 |
| metric_audits | 按产品ID分开的原题过滤底稿，支持直接多产品校验 |
| evidence_scope_html / evidence_note | 本批完整口径/原件核对说明；必要的原答错误边界；不默认塞跨行业免责声明 |
| evidence_scope_collapsed | 默认true，将原件指纹、统计与资料说明放入后部折叠区；完整原答与逐次URL保留原有可检索入口 |

## 指标值

每个指标的配置形如`{"values":[...],"scope":"必要范围说明","note":"分母或未知原因"}`。

单个value：

```json
{"brand_id":"brand-a","label":"品牌A","status":"available","numerator":1,"denominator":4}
```

百分比由脚本计算，不能手填显示值。数字必须来自本批底稿。不可核算使用`status:"unavailable"`、`numerator:null`、`denominator:实际已知数或null`、`reason:"原因"`。无台账时内容引用率可以用一个共享未知值；若各产品确有独立可核范围则逐行给值。仍只有三张维度卡。

多产品可见度与前三推荐按products顺序给values，每行有稳定brand_id和名称。横比默认共同泛需求题组，不能把一个产品点名题纳入另一个产品自然可见度后直接比较。

## 原题与原答

questions每项：id（如Q01）、text（原文）、scope（如泛需求/点名核验）、stage_name（客户决策任务）、analysis（purpose、positive、negative、impact四段文字）。每道题在 questions 章节的某个任务中出现恰好一次。impact 只说明这份回答可能影响客户的哪项选择，改进动作统一放入 next。

answers每项：id（如A01）、qid、raw（完整原文）、channel、time；可给identity_note、ranking_note。citations为这份回答的引用对象列表，每项url（原值）、title（原采集题名）、source_row、site_name（核查后的中文说明）、content_type、category。索引式采集JSON须先将引用关联到对应回答，不能把索引号当成URL。

同一链接在同答或多答真实出现多次就保留多项。无引用回答保留空列表。无效/待核链接保留文本但不计有效HTTP(S)总数。源行与完整身份留底稿，来源归并key与原始URL分字段。

本版必须给出 citations 列表，无引用时使用空数组。可给excerpt，它必须是raw中的真实连续片段；不提供时截取开头作回查摘录。完整原文始终在后部保留。

## 12个分析章节

顺序固定为ai-shift、question-purpose、priority-findings、why-platform、natural-visibility、questions、competitors、market、market-articles、market-nonarticles、overall-review、next。每节都给id、label（小眉题）、conclusion（主结论）。原题索引与完整证据自动后置，不另写重复章节。

- **standard**（默认kind）：body_html为本次编写的观点、表格、图或证据。原始材料插入时必须HTML转义；不能插脚本、事件属性或外部运行依赖。可用 assets 里的分析片段保持视觉。本版正文允许段落、标题、内部或 HTTP(S) 链接、表格、列表、折叠和母版类名。使用成对的完整标签，图表和样式由母版与专用组件生成，不另加 style、脚本或媒体。完整标签范围见 scripts/deliver.py 的 Fragment。
- **questions**：kind为questions，另给stages数组。每任务有id、name、task、scope、conclusion、accent（可空）、positive/negative（各claim、evidence）、boundary、qids。id为客户任务，不是执行阶段；题数自动计算。
- **competitors**：kind为competitors，rows每行id、name、visibility/top3（各numerator、denominator或null）、reason、works/citations/repeats（数字或null）。最多五个非本品牌对象，脚本自动按可见度降序并稳定处理并列。本品牌由products.id识别高亮。scope_note讲清题组、标题识别、重复与跨品牌重叠；可附body_html写一个有依据的总体发现。
- **next**：kind为strategy，另给intro、masthead、logic、loop和phases（恰好三组）。每组name、goal、actions（两项）；每项title、value、body、outcome。所有工作扣合前文问题，保持计划语气。

## 多产品可见度底稿

metric_audits为产品ID到对象的映射；每对象含brand/brand_aliases（本批原题排除用的确认词，可为共同范围的品牌词并集）、visibility_audit列表。每行sample_id、question、eligible（未点名且符合范围）、visible（true 或 false）。缺正文的记录只在采样矩阵标记为 null，不进入 answers 或 visibility_audit。

审核器核对原题过滤与可见度分子分母。前三推荐和台账引用仍须按原始候选/URL匹配底稿复核；只有数学关系通过不能声称这两项业务判位也已独立验证。

仅在维护旧版底稿时直接使用原版检查器。旧单品牌底稿`brand/brand_aliases/visibility_audit`仍可直接使用。对多品牌HTML只传一个旧底稿时需`--brand 稳定产品ID`；常规交付应传完整metric_audits，避免遗漏另一产品。

本版统一使用 [运行与验收](run.md) 中的入口并用浏览器验收。每个主体都需 metric_audits、reputation_reviews。本批有效回答仅保留可核正文，缺答留在采样矩阵中，勿以空字符串充当原答。


## 负面舆情复核

本版为每个产品在 reputation_reviews 数组登记一项。资料不足使用 unavailable 并说明。只有旧版渲染器兼容路径允许省略。渲染器在 overall-review 内从同一批标注生成横向条形图、来源分项表和原文定位。排序及计数由脚本完成。

示例值只用于说明接口。

~~~json
{
  "brand_id": "brand-a",
  "status": "reviewed",
  "scope": "本轮点名背调题及对应引用",
  "answer_ids": ["A01", "A02"],
  "events": [
    {
      "theme": "收费与合同",
      "answer_id": "A01",
      "field": "answer",
      "excerpt": "附加费用有争议",
      "stance": "allegation"
    }
  ],
  "action": "按签约主体核对收费明细和合同条款"
}
~~~

- brand_id 取 products 内稳定 ID。每个主体各一项，缺资料时填写 unavailable。answer_ids 是已读的原答 ID，即使其中没有计入片段也应列入审阅范围。
- status 取 reviewed、partial、unavailable。后两种必须补 scope_note 说明缺失。unavailable 使用空 answer_ids 和 events。
- events 中只登记判定与该品牌直接相关的片段。field 取 question、answer、citation_title。excerpt 必须是对应字段逐字原文。引用标题的 citation_index 取该回答 citations 的 1 起始序号。stance 取 query（具体疑问）、allegation（原话或引用指控）、documented（另有事实原件登记）。
- export_sentiment 可选，必须来自同一已确认范围的实际舆情导出，形如 {"positive":6,"neutral":3,"negative":1}。它单独展示词事件计数。
- action 可选，用一句话指出优先核对的业务原件。详细执行方案落在既有六项工作。
