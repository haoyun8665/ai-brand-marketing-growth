# AI品牌营销增长

**客户向 AI 问“怎么选”时，你的品牌凭什么进入候选名单？**

从客户的购买决策出发，用原题实测 AI 怎样回答、为什么推荐、引用了谁。用初监发现决定先补哪些事实、文章和官网页面。发布后用同一批核心问题复测，团队可以按原答和引用逐条复查变化，决定下一轮投入。

| 中文名称 | 系列名称 | 做什么 | 交付什么 |
| --- | --- | --- | --- |
| [AI营销价值场景专家](skills/ai-marketing-value-scenario-expert/) | [01Brand Value](skills/ai-marketing-value-scenario-expert/) | 从品牌和业务资料拆解购买场景、客户取舍与品牌入围理由。 | 品牌价值场景卡 |
| [AI营销意图洞察专家](skills/geo-intent-discovery/) | [02Brand Discover](skills/geo-intent-discovery/) | 把购买场景拆成客户会搜、会问、会比较的问题。 | 意图地图、AI 监测题单 |
| [AI营销平台监测专家](skills/ai-marketing-platform-monitor-expert/) | [03Brand Checker](skills/ai-marketing-platform-monitor-expert/) | 按选定平台逐题采样，支持豆包、DeepSeek、腾讯元宝和通义千问。正式采集先看报价。 | 平台原答、逐次引用、任务与结算回执 |
| [AI营销声誉评估专家](skills/ai-marketing-reputation-evaluation-expert/) | [04Brand Assessment](skills/ai-marketing-reputation-evaluation-expert/) | 用首次实测核对品牌可见度、推荐、用户背调和竞品信源，找出认知缺口。 | 品牌声誉初监报告、优化重点 |
| [AI营销内容策划专家](skills/official-geo-article/) | [05Brand Create](skills/official-geo-article/) | 从重点问题和品牌证据出发，选择文章角度，写出供品牌审阅的官方号 GEO 稿件。 | 内容选型、成稿、信源说明与 FAQ |
| [AI营销阶段监测专家](skills/ai-marketing-stage-monitor-expert/) | [06Brand Tracker](skills/ai-marketing-stage-monitor-expert/) | 将后续豆包监测原答和发布台账逐条核对，追踪哪些作品被引用、哪些问题还要补。 | 阶段监测报告、引用底稿、下一轮内容动作 |
| [AI营销官网架构专家](skills/ai-marketing-website-architecture-expert/) | [07Brand Website](skills/ai-marketing-website-architecture-expert/) | 将已核实的品牌事实、客户问题和证据组织成响应式官网，并提供 AI 可读取的结构化资料。 | 网页、`llms.txt` 与 `schema.jsonld` |

点击系列名称可查看对应 Skill、完整安装包和使用示例。使用本系列配置或安装包，技能列表以系列名称识别，每项保留中文用途说明。 [WorkBuddy 安装与升级](guides/workbuddy-installation.md)

## 七个 Skill 怎么串起来

**找购买场景 → 定监测题单 → 留 AI 原答 → 诊断缺口 → 补内容和官网 → 用原题复测**

1. **01 → 02 → 03** 用品牌资料找出客户的购买任务，把它们转成监测题单。确认原题、平台与报价后采样，保留每份原答和逐次引用。
2. **03 → 04** 用原答建立初监基线，判断品牌在哪些泛需求下被看见或推荐、被点名时有哪些背调问题、哪些竞品信源反复出现。把发现落到具体原题和证据缺口。
3. **04 → 05、07** 根据缺口选实施路径。需要把某个决策问题讲透，就用 **05** 出官方号稿件。需要补服务、资质、案例或 FAQ 等长期可查的官方资料，就用 **07** 做官网页面。可以并行。审阅并实际发布后，将 URL、时间和发布主体登记到台账。
4. **03 同题复测 → 06 → 下一轮 05、07** 用固定核心题采集后续豆包原答，再与发布台账逐条匹配。用阶段报告决定哪些内容值得维护、哪些问题需要补证据。需要新增问题时另存题组，保留原题组做对照。

**已有题单**可从 03 采样，**已有合格原答**可从 04 诊断，**已有分期豆包原答和发布台账**可直接做 06。已有经确认的品牌、服务与联系资料，也可直接制作官网。

[查看逐步输入、交付、验收及 Harness 接入说明](guides/workflow.md)

## 专家使用流程

### 01 · AI营销价值场景专家

![AI营销价值场景专家使用流程](skills/ai-marketing-value-scenario-expert/assets/guide-workflow.png)

从品牌与业务资料出发，补齐必要信息，分析客户的购买决定，交付可溯源场景卡。

### 02 · AI营销意图洞察专家

![AI营销意图洞察专家使用流程](skills/geo-intent-discovery/assets/guide-workflow.png)

收集并清理问法，按客户的决定整理意图，再交付监测题单、内容方向和事实缺口。[查看星辰汇真实示例与截图解读](examples/starlink-intent-discovery/)

### 03 · AI营销平台监测专家

![AI营销平台监测专家使用流程](assets/platform-monitor-workflow.png)

先完成账号与采集浏览器配置，再导入题单与平台；预估积分后采集，保存原始回答、引用和结算回执。初始化免扣点，正式检测按当前规则结算。

### 04 · AI营销声誉评估专家

![AI营销声誉评估专家使用流程](skills/ai-marketing-reputation-evaluation-expert/assets/guide-workflow.png)

从首次监测原题、原答与逐次引用出发，核对品牌自然可见度、前三推荐、点名背调和竞品信源，交付蓝色初监报告与六项后续工作。[查看星辰汇真实初监与三张截图解读](examples/reputation-evaluation-example/)

### 05 · AI营销内容策划专家

![AI营销内容策划专家使用流程](skills/official-geo-article/assets/guide-workflow.png)

提供品牌和产品资料，围绕同一主题在五种写法中选型。核实证据后完成七段式稿件、三个标题、信源声明和 FAQ，按 13 项清单审稿。[查看选型与整篇示例](examples/content-planning-example/)

### 06 · AI营销阶段监测专家

![AI营销阶段监测专家使用流程](skills/ai-marketing-stage-monitor-expert/assets/stage-workflow.svg)

用各阶段的豆包原答和实际发布台账核对逐次引用，交付蓝紫动态阶段报告、可复查的 CSV 底稿和下一轮内容动作。

### 07 · AI营销官网架构专家

![AI营销官网架构专家使用流程](skills/ai-marketing-website-architecture-expert/assets/guide-workflow.png)

把已核实的品牌资料和客户关心的问题组织成官网栏目，同时生成 AI 可读取的品牌说明和结构化数据。

打开各技能页，即可查看介绍、成品说明，以及可直接复制到 **WorkBuddy** 的安装和使用提示词。

## Skill示例

- [AI营销价值场景专家：查看整篇缩略图与完整报告](examples/skill-example/)
- [AI营销意图洞察专家：星辰汇实际报告、截图与逐图解读](examples/starlink-intent-discovery/)
- [AI营销声誉评估专家：星辰汇真实初监、完整报告与三图解读](examples/reputation-evaluation-example/)
- [AI营销内容策划专家：同题五种选型、整篇缩略图与 Markdown 稿件](examples/content-planning-example/)
- [AI营销阶段监测专家：蓝紫动态阶段报告与 CSV 底稿（模拟数据）](examples/stage-monitor-example/)
- [AI营销官网架构专家：虚构品牌官网样站与结构化资料](examples/website-architecture-example/)

## 03 · AI营销平台监测专家

**把客户的问题交给AI实测，看平台现在怎样回答、引用哪些来源。**

[下载AI营销平台监测专家](https://brandcheck.starlinkgeo.cn/site/download.html) · [查看完整使用与积分说明](guides/ai-marketing-platform-monitor.md)

WorkBuddy 用户请使用[本系列安装包与提示词](skills/ai-marketing-platform-monitor-expert/)，在技能列表中选择 **03Brand Checker**。上方官网下载页继续提供桌面程序与原版入口。

安装并选中该技能后发送：

```text
帮我初始化 AI营销平台监测专家，先配置账号和采集浏览器。
```

初始化免扣点。正式采集按当前账号的积分规则结算；开跑前展示题目、目标平台、账户余额和预计最高积分消耗，确认后开始，完成后提供实际扣点回执。具体费用以当次报价和账号权益为准。[官方Skill说明](https://brandcheck.starlinkgeo.cn/site/skills/brandchecker.zip)

<details>
<summary>WorkBuddy现有安装的识别说明</summary>

如果已有安装仍显示旧名称“BrandChecker 品牌检测”，按[旧版修复说明](guides/workbuddy-installation.md)更新即可。本系列中文名称为“AI营销平台监测专家”，系列名称为“03Brand Checker”。要修正已有旧标题，请用[本系列完整包](skills/ai-marketing-platform-monitor-expert/)覆盖更新；此处旧名仅用于识别现有安装。

</details>
