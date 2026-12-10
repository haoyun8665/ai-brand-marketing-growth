# AI品牌营销增长系统（2027）

**一套给品牌团队使用的 AI 搜索营销（GEO）技能包，包含 8 个可单独安装的 Skill。**

客户向 AI 问「怎么选」时，先用原题实测平台怎样回答、推荐谁、引用什么。根据初监发现补齐品牌事实、官方内容和官网页面。内容发布后，用同一批核心问题复测，按原答和引用核对变化。

点下表的 Skill 链接，详情页顶部可直接下载新版 ZIP，也可复制对应原版安装包的「安装 Skill 提示词」。安装后去 WorkBuddy 的「已安装」确认名称，再到对话框输入 `/` 选用。

[WorkBuddy 安装与升级](guides/workbuddy-installation.md) · [跟做三题同题示例](examples/first-project/) · [完整工作流程和验收](guides/workflow.md)

## 八个 Skill 一览

| 角色 | Skill | 要准备什么 | 会交付什么 |
| --- | --- | --- | --- |
| AI营销价值场景专家 | [01Brand Value](skills/ai-marketing-value-scenario-expert/) | 品牌、业务和服务资料 | 品牌价值场景卡 |
| AI营销意图洞察专家 | [02Brand Discover](skills/geo-intent-discovery/) | 购买场景、业务范围和已有客户问法 | 意图地图、AI 监测题单 |
| AI营销平台监测专家 | [03Brand Checker](skills/ai-marketing-platform-monitor-expert/) | 品牌、监测题单和目标平台 | 平台原答、逐次引用、任务与结算回执 |
| AI营销声誉评估专家 | [04Brand Assessment](skills/ai-marketing-reputation-evaluation-expert/) | 首次监测的原题、完整回答和逐次引用 | 品牌声誉初监报告、六项后续工作 |
| AI营销内容策划专家 | [05Brand Create](skills/official-geo-article/) | 优先回答的客户问题和经核实的品牌证据 | 内容选型、官方号审阅稿、标题、信源和 FAQ |
| AI营销阶段监测专家 | [06Brand Tracker](skills/ai-marketing-stage-monitor-expert/) | 分阶段的豆包原答、原题和实际发布台账 | 阶段监测报告、引用与作品 CSV、下一轮内容动作 |
| AI营销官网架构专家 | [07Brand Website](skills/ai-marketing-website-architecture-expert/) | 经审核的品牌、服务、证据和联系资料 | 可预览、可部署的官网文件、`llms.txt`、`schema.jsonld` |
| AI营销小程序架构专讲 | [08Brand Miniapp](skills/ai-marketing-miniapp-architecture-expert/) | 品牌与业务资料、视觉参考、关键操作和交付要求 | 可交互的小程序 Demo、源码与素材；按需交付微信原生工程 |

## 八个 Skill 怎么串起来

1. **01 → 02，确定要测什么。** 先找到客户会在哪些购买场景比较方案，再把客户的问法整理成监测题单。
2. **03 → 04，做首次实测和诊断。** 保存各平台的完整原答和引用，核对品牌是否被看见、是否进入前三推荐，以及点名查品牌时缺哪些资料。
3. **04 → 05、07，补上内容和官网资料。** 用 05 回答一个优先的客户问题，用 07 补齐官网可查的服务、资质、案例和 FAQ。两项可以并行。审阅并发布后，把链接、时间和发布主体记入台账。
4. **03 同题复测 → 06，核对发布后的引用。** 保留固定核心题，将后续豆包原答与发布台账逐条匹配，据此决定哪些作品要维护、哪些问题要补证据，再交给 **05** 和 **07** 做下一轮更新。新问题可以另建题组。

已有题单，可从 **03** 开始。已有首次监测原答，可直接用 **04**。手上已有分期豆包原答和发布台账，可直接用 **06**。也可以带着经核实的品牌、服务和联系资料单独用 **07** 制作官网。需要预约、选型、商品选择等手机操作体验时，单独用 **08** 制作小程序 Demo；它与官网可并行，不把小程序演示当作可公开检索的官网资料。

## 专家使用流程

每张图概览一项 Skill 从输入到交付的四步。图下的链接可以打开安装说明、示例报告、稿件或样站。

### 01 · AI营销价值场景专家

想知道客户为什么开始找、会怎样比较方案，可以用这项 Skill 梳理购买场景和取舍，找出品牌有机会进入候选的条件。

![提供品牌信息，补齐关键缺项，分析购买决定，交付可溯源场景卡](skills/ai-marketing-value-scenario-expert/assets/guide-workflow.png)

[安装与用法](skills/ai-marketing-value-scenario-expert/) · [查看场景卡和完整报告示例](examples/skill-example/)

### 02 · AI营销意图洞察专家

想知道客户会怎样在搜索和 AI 里提问，可以把公开问法和品牌资料整理成按购买意图分组的问题，再生成可直接导入的监测题单。

![提供业务资料，采集与去噪，整理决策意图，交付意图地图和 AI 题单](skills/geo-intent-discovery/assets/guide-workflow.png)

[安装与用法](skills/geo-intent-discovery/) · [查看星辰汇实际报告和截图解读](examples/starlink-intent-discovery/)

### 03 · AI营销平台监测专家

手上有题单时，可选豆包、DeepSeek、腾讯元宝或通义千问做实测。保留每一轮的完整回答和引用，供初监诊断和同题复测使用。

![配置采集环境，设置检测范围，预估积分后检测，保存回答与引用](assets/platform-monitor-workflow.png)

[安装与用法](skills/ai-marketing-platform-monitor-expert/) · [采集与积分说明](guides/ai-marketing-platform-monitor.md) · [BrandChecker 独立桌面端及官方原版入口](https://brandcheck.starlinkgeo.cn/site/download.html)

<details>
<summary>初始化、积分与旧版识别</summary>

选中 **03Brand Checker** 后，可直接发送下方提示词。

```text
帮我初始化 AI营销平台监测专家，先配置账号和采集浏览器。
```

初始化免扣点。正式采集前会展示题目、目标平台、账户余额和预计最高积分消耗，确认后开始。完成后提供实际扣点回执，费用以当次报价和账号权益为准。 [官方原版 Skill ZIP](https://brandcheck.starlinkgeo.cn/site/skills/brandchecker.zip)

如果技能列表仍显示旧名称「BrandChecker 品牌检测」，按[旧版修复说明](guides/workbuddy-installation.md)用本系列完整包覆盖更新。

</details>

### 04 · AI营销声誉评估专家

第一次采集完成后，用初监报告看品牌在哪些需求里被看见、有没有进前三推荐，以及客户点名查品牌时哪些说法还缺证据。附发布台账后，内容引用率按命中自家内容的回答份数除以有效回答总数计算。

![读取首次原答，复算可见度、前三与引用，判断认知缺口，交付初监报告](skills/ai-marketing-reputation-evaluation-expert/assets/guide-workflow.png)

[安装与用法](skills/ai-marketing-reputation-evaluation-expert/) · [查看星辰汇真实初监报告和截图解读](examples/reputation-evaluation-example/)

### 05 · AI营销内容策划专家

确定了一个值得优先回答的客户问题后，用现有证据比较五种写法。选定角度后，产出供品牌审阅的官方号 GEO 稿件。

![提供品牌资料，同题选定写法，核实证据写七段，审校后交付稿件](skills/official-geo-article/assets/guide-workflow.png)

[安装与用法](skills/official-geo-article/) · [查看五种选型和完整示例稿](examples/content-planning-example/)

### 06 · AI营销阶段监测专家

内容上线后，用同题的豆包原答与发布台账核对哪篇作品在哪道题、哪个阶段被引用，也能看到哪些问题还缺资料。团队引用份额按命中台账的引用次数除以全部引用次数计算。有同口径前测时，可以继续核对前后变化。

![准备豆包原答与发布台账，逐次匹配引用，查看阶段表现，交付阶段报告与 CSV](skills/ai-marketing-stage-monitor-expert/assets/guide-workflow.png)

[安装与用法](skills/ai-marketing-stage-monitor-expert/) · [查看阶段报告和 CSV 底稿示例（合成数据）](examples/stage-monitor-example/)

### 07 · AI营销官网架构专家

需要一个长期可查的品牌官方入口时，把服务、案例、证据和联系入口组织成适合电脑和手机阅读的网页，并提供 AI 可读取的品牌说明与结构化数据。

![提供品牌资料，梳理页面重点，设计适配移动端的官网，交付网页与结构化资料](skills/ai-marketing-website-architecture-expert/assets/guide-workflow.png)

[安装与用法](skills/ai-marketing-website-architecture-expert/) · [查看虚构品牌官网样站和结构化资料](examples/website-architecture-example/)

### 08 · AI营销小程序架构专讲

需要把品牌展示接到具体操作时，从品牌资料、视觉参考和用户任务出发，设计有辨识度的小程序体验。审美、素材元素与关键交互共同验收，按需继续交付微信原生工程与真实后台代码。

![读懂品牌任务，确定视觉元素，跑通关键交互，交付并实际检查](skills/ai-marketing-miniapp-architecture-expert/assets/guide-workflow.png)

[安装与用法](skills/ai-marketing-miniapp-architecture-expert/) · [查看民宿与花店交互示例（虚构品牌）](examples/miniapp-architecture-example/)
