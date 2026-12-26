# 锁定母版与生成接口

默认由 `scripts/deliver.py` 校验输入、调用 `scripts/render_report.py` 并应用自适应换行。调用方式见[运行与验收](run.md)。完整输入见[生成配置](render-config.md)。母版从用户批准版提取完整首屏、CSS、动态光环、署名与交互，已清除客户数据。不要把旧报告全文当模板替换品牌后交付。

## 固定结构

导航 → 蓝色首屏 → 三项基线 → main中的12个分析章节 → 自动生成的原题索引与完整证据。章节稳定ID按report-contract排列；目录由实际章节生成，不能硬填本例题数。

核心三卡是内容引用率、品牌可见度、品牌前三推荐率。每个值有data-result、data-status、分子分母；可见度有data-cohort="unbranded"。多产品在同一维度卡内以product-metric逐行展示，不能合算企业比例。不可核算是—，不是0。

首屏插槽分_TEXT和_HTML：文本统一HTML转义；HTML仅由本次已审查分析生成。品牌名、范围与日期均来自配置。右上署名与页脚出品固定。不要重置或重拼锁定样式。

## 分析块

- 主要章节section.panel、label为眉题、conclusion为主标题。standard章节的body_html只填本次观点与证据。
- questions章节采用stage-readout；每个决策任务先呈现大字结论、正反判断和依据，再放默认关闭的stage-question-fold。每题question-gap默认关闭，用gap-原题ID定位，一题恰好一处。
- competitors章节由结构化rows生成，按可见度降序、并列稳定；自有品牌根据products.id高亮。禁止用last-child假定本品牌永远在最后。正文推荐理由、内容条数、引用与重复同表。
- next采用三组strategy-phase、六项strategy-action；action-value表达希望改变什么，action-body接问题与做法，action-outcome说明可交付结果。
- overall-review用少数客户价值洞察。可参考client-insights片段，但主题与行数按原件决定。舆情复核配置存在时，本节自动渲染负面主题排行和原文定位。

原题索引、原答与引用由questions/answers自动生成，不能手工复制旧表。原始正文用pre.body-text转义内嵌；引用URL保留原值和逐次出现，非法或待核链接只作文本保留，不生成不安全锚点。各回答的来源表不随主文分类删掉。

单品牌比例数字按字符长度自适应窄屏，避免100.00%等长值裁切；多产品行沿用锁定样式。evidence_scope_collapsed默认true，只折叠统计、原件及资料说明，不删回答或引用，链接仍可自动展开父级。

## 交互和验证

固定保留question-search/question-count、answer-search/answer-count、selected-questions、question-register-detail，以及全部展开/收起按钮。锚点展开全部details父级，原答定位解除过滤；打印展开阶段/问题/索引并还原。动效有暂停、离屏/隐藏暂停与减少动态偏好。

`verify_fixed_metrics.py`可直接检验多产品与各自原题过滤底稿，不需投影。`verify_report_contract.py`检查CSS/JS不漂移、原答逐字一致、逐次URL及次序一致、原题无漏重、竞品排序和身份高亮。上述不替代源Excel复算、行业事实核验和实际浏览器检查。
