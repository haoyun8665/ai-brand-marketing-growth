---
name: geo-three-platform-content
description: 高收录内容类（Deepseek、元宝、千问）skill。围绕品牌和用户问题，分别制作 DeepSeek 对应的知乎内容、元宝对应的公众号与垂类攻略，以及千问对应的资讯与选型稿，生成发布计划并按平台核验打包。 支持仅指定其中一个或两个平台、意图报告、品牌实测导出及已授权知识库。
---
# 高收录内容类（Deepseek、元宝、千问）skill

用户给品牌、校区、产品或一个购买问题，就能开始。目标是用可核事实回答真实选择，让品牌的优势、适用条件和核验方法出现在同一篇稿里。默认制作三个目标模型对应的内容，用户点名单平台、稿型或数量时据此收窄。交付是供发布的本地文件；实际收录效果要在发布后观察。

## 从问题到证据

- 已给地区或校区时先确认同名主体和当地业务。优先打开具体课程页、价格表、产品手册、官方公示或活动主办方原文。用户指定的 IMA 知识库可在获准且可访问时使用；记录条目名和位置。私有报价需确认版本及可公开范围。
- 接收意图簇 JSON / HTML / Markdown，或 BrandChecker 实测 XLSX / Markdown；将不同模型的原问题、追问与引用页分别处理。只给品牌时可自主拟题并标明编辑选题。模型推测的题不当作搜索量证据。
- 事实账本注明对象、时间、单位、出处、原话与证据状态。查不到本期费用，讲清收费分项和核价路径。观察记录、活动预告、用户反馈各自按原件表达。竞品比较使用可比口径；依据只够解释某一个品牌时，改写成单品牌核验或选型标准。

## 按平台写出各自的稿

| 目标模型 | 首选载体 | 读者读完能做什么 |
|---|---|---|
| DeepSeek | 知乎具体问题下的回答、知乎专栏，也可制作行业横评 | 用一个清晰标准做判断，知道结论在哪种条件下会改变。回答约 600–1,200 字；专栏约 1,300–2,200 字。见 [知乎模板](templates/deepseek_zhihu.md)。 |
| 腾讯元宝 | 微信公众号深度稿、实用攻略或行业内容站 | 把复杂选择翻成可以照做的步骤、问题清单与分人群建议。常规深度稿约 1,400–2,300 字。见 [选型攻略模板](templates/web_buying_guide.md)。 |
| 通义千问 | 行业媒体、资讯号、门户选型指南、真实事件报道 | 直接比较同口径的数据、适用条件、价格构成和来源。常规选型稿约 1,500–2,400 字。见 [选型攻略](templates/web_buying_guide.md)与[盘点及新闻稿](templates/web_list_and_news.md)。 |

正文开头回答当前问题，随后每个小节至少增加一项事实、判断条件或核验动作。一篇文章承担一个主要选择。同题跨平台时保留相同数字和来源，但更换问题切口与论证结构。署名符合实际身份，只有真实到访、检测或使用记录才能写第一人称实测；“高赞”“高收录”是载体定位与制作目标，不能写成已获点赞或推荐的事实。模板中的举例与数字均须替换为当次证据。稿内对品牌的判断以可核材料为依据。

## 运行、核对与交付

在本 Skill 目录使用 Python 3.10+。脚本只使用标准库。小任务按实际指定稿型直接写；多平台或批量任务使用下列流程，写成稿后回到最后一步。

```bash
python3 scripts/parse_inputs.py --brand "郑州新东方烹饪学校" --region 郑州 --questions "家长探校怎么判断宴席实训适不适合孩子？" --out "geo_output/_工作笔记/studio_brief.json"
python3 scripts/route.py --brief "geo_output/_工作笔记/studio_brief.json" --out "geo_output/_工作笔记/route_plan.json"
python3 scripts/evidence.py init --brief "geo_output/_工作笔记/studio_brief.json" --route "geo_output/_工作笔记/route_plan.json" --out "geo_output/_工作笔记/facts.json"
```

指定单平台时给 route.py 加 `--platforms 元宝`，两个平台可写 `--platforms DeepSeek,千问`。若每个平台只需一件，加 `--max-per-platform 1`。原始报告用 parse_inputs.py 的 `--intent` 或 `--monitor`。填好事实账本后用 evidence.py 的 `status --facts 路径 --route 路径` 检查引用缺口。

生成「客户_目标平台_YYYYMMDD/内容/编号_载体_主题/正文.md」与该平台的「发布计划.md」。跟随 [发布与复测](references/publishing.md) 核对成稿和发布身份，再执行 `python3 scripts/package_delivery.py geo_output`。交付实际压缩包及各平台件数。此包独立工作，官网已有内容可以作为证据输入。
