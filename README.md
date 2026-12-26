# AI品牌营销增长系统（2027）

**看清 AI 怎样回答客户的问题。补上可核实的品牌证据，再用同一批问题复测。**

客户问「怎么选、哪家靠谱、怎么收费」时，品牌团队可以用这套工具保存豆包、DeepSeek、腾讯元宝和通义千问的原答与逐次引用。先从报告里找出哪些问题缺证据，再制作内容与官网，发布后回到原题看回答、引用和推荐位置的变化。

[先看一份真实报告](examples/reputation-evaluation-example/) · [跟做三题复测（模拟）](examples/first-project/) · [安装到 WorkBuddy](guides/workbuddy-installation.md)

[![星辰汇 AI 初监报告中的一条核验线索，区分产品能力和实际交付责任](examples/reputation-evaluation-example/report-responsibility.png)](examples/reputation-evaluation-example/#图二把产品能力与交付责任分开核验)

这份初监里，两个平台对产品功能的描述与对品牌交付角色的判断不同。点上图可以沿着报告回看原答，找到下一步该补的证据。

<a name="30-秒找到你的起点"></a>

## 从哪一步开始

- 手上有品牌介绍和客户原问，从 **01 → 02** 梳理购买场景，拿到可直接用于监测的题单。
- 手上已经有 AI 原答和逐次引用，直接从 **04** 做首轮诊断。已有豆包复测原答和实际发布台账，可用 **06** 做周报。
- 想先出一个成品，去 **05** 选稿件、图集或口播，去 **07** 做可部署官网，去 **08** 做移动端交互 Demo。

<a name="八个-skill-一览"></a>

## 八个工作环节

**8 个工作环节，10 个可独立安装的 Skill。** 05 是三个内容子技能的选型入口。首次使用时，点开所选 Skill，复制「首次安装提示词」到 WorkBuddy，或手动上传 ZIP。装好后，在对话框输入 `/` 选中技能，附上资料并说明任务。

| 角色 | Skill 或子技能目录 | 要准备什么 | 会交付什么 | 运行与费用 |
| --- | --- | --- | --- | --- |
| **AI营销价值场景专家** | [01Brand Value](skills/ai-marketing-value-scenario-expert/) | 品牌、业务和服务资料 | 可离线阅读的品牌价值场景卡（HTML） | 本地免费 |
| **AI营销意图洞察专家** | [02Brand Discover](skills/geo-intent-discovery/) | 购买场景、业务范围和已有客户问法 | 意图地图报告（HTML）、AI 监测题单（TXT） | 本地免费 |
| **AI营销平台监测专家** | [03Brand Checker](skills/ai-marketing-platform-monitor-expert/) | 品牌、监测题单和目标平台 | 四平台完整原答、逐次引用、任务与结算回执 | 初始化免费 · 实采按积分 |
| **AI营销声誉评估专家** | [04Brand Assessment](skills/ai-marketing-reputation-evaluation-expert/) | 首次监测的原题、完整回答和逐次引用 | 蓝光版品牌声誉初监报告（HTML）、负面舆情主题排行、六项优先工作 | 本地免费 |
| **AI营销内容策划专家** | [05Brand Create](guides/05-brand-create.md) | 内容目标、发布平台、读者问题及可用资料 | 按目标平台交付文章、抖音图集、口播或官网配套内容 | 本地免费 |
| **AI营销阶段监测专家** | [06Brand Tracker](skills/ai-marketing-stage-monitor-expert/) | 本期豆包采集原表、固定题库、最新发布台账 | 绿金 AI 营销周报（HTML）、核对 CSV 和 ZIP；可按需跨期累计 | 本地免费 |
| **AI营销官网架构专家** | [07Brand Website](skills/ai-marketing-website-architecture-expert/) | 经审核的品牌、服务、证据和联系资料 | 响应式官网 HTML、`llms.txt`、`schema.jsonld` | 本地免费 |
| **AI营销小程序架构专家** | [08Brand Miniapp](skills/ai-marketing-miniapp-architecture-expert/) | 品牌与业务资料、视觉参考、关键操作和交付要求 | 白底鲜明、基于真实品牌素材的小程序 Demo、源码与素材；按需交付微信原生工程 | 本地免费 |

技能包的安装与使用范围见[许可说明](#使用许可说明)。03 新用户先完成免扣点初始化，正式采集需确认当次积分预估。已有原答时，可以直接使用 04，或把符合口径的豆包原答和台账交给 06。

<a name="八个-skill-怎么串起来"></a>

## 从原题走到同题复测

1. **01 → 02，确定要测什么。** 先梳理客户在哪些购买决定中会比较方案（`01`），再把真实公开问法与品牌核验问题整理成可直接导入的监测题单（`02`）。
2. **03 → 04，做首次实测和基线诊断。** 保存各平台的完整原答和逐次引用（`03`），复算品牌自然可见度、是否进入前三推荐，以及点名查品牌时缺哪些关键证据（`04`）。
3. **04 → 05、07、08，按缺口选交付。** 05 负责稿件、图集、口播及官网配套内容，07 负责可部署官网和 AI 可读资料，08 用于演示预约、选型等手机操作。正式发布后，登记原题编号、作品 URL、时间和发布主体。
4. **回到 03，同题复测。** 保留原问与目标平台，逐条对照前后原答。豆包的复测原答与发布台账可交给 06 生成周报或分期累计报告。其他平台可按同一口径分批用 04 诊断，再对照原始回答和引用。

[查看各环节要传什么文件、做完怎样核对](guides/workflow.md)

---

## 专家使用流程

按任务打开对应环节，查看安装、操作路线和样件。

### 01 · AI营销价值场景专家

想知道客户为什么开始找方案、会怎样做取舍，可用这项 Skill 梳理真实购买场景，找出品牌进入候选名单的决定性条件。

![提供品牌信息，补齐关键缺项，分析购买决定，交付可溯源场景卡](skills/ai-marketing-value-scenario-expert/assets/guide-workflow.png)

[安装与用法](skills/ai-marketing-value-scenario-expert/) · [查看场景卡和完整报告示例](examples/skill-example/)

### 02 · AI营销意图洞察专家

想知道客户在搜索和 AI 里会怎么问，可把公开搜索线索与品牌资料整理成按购买决策分组的意图地图，并导出可直接用于实测的 AI 监测题单（无需额外配置外部大模型 API Key）。

![提供业务资料，采集与去噪，整理决策意图，交付意图地图和 AI 题单](skills/geo-intent-discovery/assets/guide-workflow.png)

[安装与用法](skills/geo-intent-discovery/) · [查看星辰汇实际报告和截图解读](examples/starlink-intent-discovery/)

### 03 · AI营销平台监测专家

手上有题单时，可选豆包、DeepSeek、腾讯元宝或通义千问做实测采集，完整留存每一轮的原始回答与引用来源，供初监诊断和后续同题复测使用。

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

[**下载 WorkBuddy 安装包 · v2.1.0**](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/dist/ai-marketing-reputation-evaluation-expert-v2.1.0.zip) · [首次安装提示词](skills/ai-marketing-reputation-evaluation-expert/README.md#首次安装提示词)

用首轮原答看清客户未点名时品牌能否进入候选、哪些回答推荐了竞品、点名背调时哪些说法还缺证据。新版将负面舆情按主题排行，分别列出原题、原答和引用标题中的提及，支持回查原文。附指定发布台账后还能计算内容引用率。

![读取首次原答，复算可见度、前三与引用，判断认知缺口，交付初监报告](skills/ai-marketing-reputation-evaluation-expert/assets/guide-workflow.png)

[安装与用法](skills/ai-marketing-reputation-evaluation-expert/) · [新版电脑与手机截图](skills/ai-marketing-reputation-evaluation-expert/README.md#新版示例) · [查看星辰汇真实初监报告和截图解读](examples/reputation-evaluation-example/)

### 05 · AI营销内容策划专家

先确定想在哪个 AI 里复测，再按发布形式选 Skill。豆包文章类目前面向新东方烹饪择校，豆包非文章类可做图集和口播，三平台内容类按 DeepSeek、元宝、千问的目标分别交付稿件。

[进入 05Brand Create · 查看三款子技能](guides/05-brand-create.md) · [复制文章类安装提示词](guides/05-brand-create.md#install-05-1) · [复制非文章类安装提示词](guides/05-brand-create.md#install-05-2) · [复制三平台内容安装提示词](guides/05-brand-create.md#install-05-3)

### 06 · AI营销阶段监测专家

用当期豆包原答逐条匹配最新发布台账，核对内容引用率、品牌可见度和前三推荐率。报告可回查每条作品链接和 APP／WEB 原答，也能看出哪些问题有竞品排在前面。要求跨期累计时，可追踪作品在哪些阶段反复被引用。

![准备豆包原答与发布台账，逐次匹配引用，查看阶段表现，交付阶段报告与 CSV](skills/ai-marketing-stage-monitor-expert/assets/guide-workflow.png)

[下载 WorkBuddy v1.2.1](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/dist/ai-marketing-stage-monitor-expert-v1.2.1.zip) · [首次安装提示词](skills/ai-marketing-stage-monitor-expert/README.md#首次安装提示词) · [查看两期累计示例（合成数据）](examples/stage-monitor-example/)

### 07 · AI营销官网架构专家

需要长期稳定的品牌官方信源入口时，把服务方案、案例资质、FAQ 和联系方式组织成兼顾电脑与手机体验的纯白商务风网页，并同步生成便于 AI 读取的 `llms.txt` 与 `schema.jsonld` 结构化数据。

![提供品牌资料，梳理页面重点，设计适配移动端的官网，交付网页与结构化资料](skills/ai-marketing-website-architecture-expert/assets/guide-workflow.png)

[安装与用法](skills/ai-marketing-website-architecture-expert/) · [查看虚构品牌官网样站和结构化资料](examples/website-architecture-example/)

### 08 · AI营销小程序架构专家

需要把品牌展示接到具体手机端操作时，先从品牌原件与官网选真图，再设计清爽白底、鲜明品牌色与写实的小程序体验。素材、中文排版和关键交互共同验收；按需可继续交付微信原生工程与真实后台代码。

![理解品牌行业，选对真实视觉，设计可用交互，实际检查后交付](skills/ai-marketing-miniapp-architecture-expert/assets/guide-workflow-series.png)

[安装与用法](skills/ai-marketing-miniapp-architecture-expert/) · [查看星辰AI科技公司小程序示例](examples/miniapp-architecture-example/)

---

## 使用许可说明

本项目遵循 [PolyForm Noncommercial 1.0.0 附加自有品牌内部自用许可](LICENSE)：

- **免费使用范围**：个人学习研究、以及企业员工为**自身所在公司的自有品牌**开展内部 GEO 调研、诊断、内容、官网与小程序建设，均可免费安装使用。
- **商业授权范围**：未经书面商业授权，不得将本套工具用于为第三方客户提供代运营、咨询或报告交付，也不得打包转售、用于收费培训分发或集成至收费工作台/在线服务。如需商业合作或机构授权，请通过下方方式联系。

---

## 关于作者与实战交流

本套 **AI品牌营销增长系统（2027）** 由 **蒋浩云（AI营销进化论 / AI深度落地）** 结合一线品牌实战与星辰AI营销院方法论打磨出品。

如果你在使用过程中想交流实战问题、获取后续更新案例，或洽谈企业级 GEO 落地与商业授权，欢迎扫码连接（手机端点击单张图片即可长按识别）：

| 个人微信（交流 / 咨询 / 商业授权） | 微信公众号（深度方法论与文章） | 抖音视频（案例拆解与实操演示） |
| :---: | :---: | :---: |
| <img src="assets/qr-wechat.png" alt="蒋浩云个人微信二维码" width="240" /> | <img src="assets/qr-official-account.png" alt="公众号：AI营销进化论-浩云" width="240" /> | <img src="assets/qr-douyin.png" alt="抖音：@AI深度落地-浩云" width="240" /> |

> 如果这套工具与工作流对你有启发，欢迎点亮本仓库右上角的 **⭐ Star**，方便随时找回并获取后续版本升级。
