# AI品牌营销增长系统（2027）

**让品牌进入 AI 的答案 —— 以真实问答衡量可见度，用可信证据赢得引用与推荐。**

[![WorkBuddy](https://img.shields.io/badge/WorkBuddy-开箱即用-4839C5)](guides/workbuddy-installation.md)
[![Compatible Agents](https://img.shields.io/badge/Codex_%7C_Claude_Code-标准_SKILL.md-1E293B)](guides/workbuddy-installation.md)
[![Skills](https://img.shields.io/badge/专家技能包-8_个独立模块-0D9488)](#八个-skill-一览)
[![Walkthrough](https://img.shields.io/badge/新手实操-三题同题闭环示例-2563EB)](examples/first-project/)
[![License](https://img.shields.io/badge/许可-个人与自有品牌免费-64748B)](LICENSE)

当客户在豆包、DeepSeek、腾讯元宝、通义千问里问「**怎么选、哪家靠谱、怎么收费**」时，AI 正在替客户做第一轮筛选。

这是一套给品牌团队使用的 **AI 搜索营销（GEO）实战技能包**，包含 **8 个可单独安装、也可串联协同的 Skill**：不猜黑盒算法、不虚构搜索热度、不堆砌自嗨软文——先用真实客户原题实测 AI 怎样回答、推荐谁、引用什么；再根据初监发现补齐品牌证据、官方号内容、AI 可读官网与移动端交互小程序；内容上线后用**同一批核心问题复测**，逐条核对原答和引用变化。

![AI品牌营销增长系统：代表交付成果与完整闭环预览](assets/hero-showcase.png)

## 30 秒找到你的起点

- **企业负责人 / 品牌市场总监（先看做成什么样）**：直接浏览真实交付样件 👉 [01 价值场景卡](examples/skill-example/) · [02 星辰汇真实意图报告](examples/starlink-intent-discovery/) · [04 星辰汇真实初监报告](examples/reputation-evaluation-example/) · [05 高收录豆包文章类 skill](skills/official-geo-article/) · [06 阶段累计引用报告](examples/stage-monitor-example/) · [07 响应式官网样站](examples/website-architecture-example/) · [08 小程序交互示例](examples/miniapp-architecture-example/)
- **品牌内容 / 增长运营（零基础马上动手）**：首次使用先看 [WorkBuddy 安装与升级](guides/workbuddy-installation.md)（[下载 WorkBuddy 客户端](https://www.workbuddy.cn/)），再跟着 [三题同题练习（澄栖协作）](examples/first-project/) 跑通从定题、初监、写稿到复测的完整闭环。
- **GEO 服务团队 / 技术集成（数据契约与多端运行）**：完整包含离线校验脚本与结构化交付模板，支持 WorkBuddy 导入及 Codex 等标准 `SKILL.md` 目录加载 👉 [完整工作流程与工作台验收契约](guides/workflow.md)

---

## 八个 Skill 一览

**首次使用** · 点下表的 **Skill** 进入详情页，复制「**首次安装提示词**」到 WorkBuddy，或手动上传 ZIP，两种方式任选一种。在「已安装」中确认后，到对话框输入 `/` 选中该 Skill，附上资料并说明你要做什么。

| 角色 | Skill（点击进入安装页） | 要准备什么 | 会交付什么 | 运行与费用 |
| --- | --- | --- | --- | --- |
| **AI营销价值场景专家** | [01Brand Value](skills/ai-marketing-value-scenario-expert/) | 品牌、业务和服务资料 | 可离线阅读的品牌价值场景卡（HTML） | 本地免费 |
| **AI营销意图洞察专家** | [02Brand Discover](skills/geo-intent-discovery/) | 购买场景、业务范围和已有客户问法 | 意图地图报告（HTML）、AI 监测题单（TXT） | 本地免费 |
| **AI营销平台监测专家** | [03Brand Checker](skills/ai-marketing-platform-monitor-expert/) | 品牌、监测题单和目标平台 | 四平台完整原答、逐次引用、任务与结算回执 | 初始化免费 · 实采按积分 |
| **AI营销声誉评估专家** | [04Brand Assessment](skills/ai-marketing-reputation-evaluation-expert/) | 首次监测的原题、完整回答和逐次引用 | 蓝光版品牌声誉初监报告（HTML）、负面舆情主题排行、六项优先工作 | 本地免费 |
| **高收录豆包文章类 skill** | [05 · 双视角文章](skills/official-geo-article/) | 读者问题、目标校区及可用资料 | 官方或第三方视角，六类文章、FAQ 与编辑核验记录 | 本地免费 |
| **AI营销阶段监测专家** | [06Brand Tracker](skills/ai-marketing-stage-monitor-expert/) | 本期豆包采集原表、固定题库、最新发布台账 | 绿金 AI 营销周报（HTML）、核对 CSV 和 ZIP；可按需跨期累计 | 本地免费 |
| **AI营销官网架构专家** | [07Brand Website](skills/ai-marketing-website-architecture-expert/) | 经审核的品牌、服务、证据和联系资料 | 响应式官网 HTML、`llms.txt`、`schema.jsonld` | 本地免费 |
| **AI营销小程序架构专家** | [08Brand Miniapp](skills/ai-marketing-miniapp-architecture-expert/) | 品牌与业务资料、视觉参考、关键操作和交付要求 | 白底鲜明、基于真实品牌素材的小程序 Demo、源码与素材；按需交付微信原生工程 | 本地免费 |

> **关于运行与采集的透明说明**：`01`、`02`、`04`、`05`、`06`、`07`、`08` 共 7 个 Skill 均在本地免费运行；`03Brand Checker` 连接豆包、DeepSeek、腾讯元宝、通义千问执行自动化实测采集（初始化免扣点，正式开跑前展示预计消耗并需你确认）。如果你手上已有整理好的 AI 回答记录，也可以跳过 `03` 直接免费用 `04` 和 `06` 生成诊断与复测报告。

---

## 八个 Skill 怎么串起来

1. **01 → 02，确定要测什么。** 先梳理客户在哪些购买决定中会比较方案（`01`），再把真实公开问法与品牌核验问题整理成可直接导入的监测题单（`02`）。
2. **03 → 04，做首次实测和基线诊断。** 保存各平台的完整原答和逐次引用（`03`），复算品牌自然可见度、是否进入前三推荐，以及点名查品牌时缺哪些关键证据（`04`）。
3. **04 → 05、07（及按需 08），针对缺口补齐内容、官网与操作承接。** 用 `05` 围绕优先问题制作官方或自媒体视角的文章，用 `07` 搭建客户易读、AI 易抓取的响应式官网与 `llms.txt`（需手机端预约、选型或下单承接时，可并行用 `08` 制作小程序 Demo）。内容与官网审阅发布后，将正式 URL、发布时间和发布主体记入台账。
4. **03 同题复测 → 06，核对发布后的真实引用。** 冻结核心题单做复测，将分期豆包原答（引用链接完整可溯源）与发布台账逐条匹配（`06`），看清哪篇作品在持续被引用、哪些问题仍缺材料，再交回 `05` 和 `07` 进入下一轮迭代。新问题可以另建题组。

**按手头资料灵活切入**：已有题单，可从 **03** 开始 · 已有首次监测原答，可直接用 **04** · 已有分期豆包原答和发布台账，可直接用 **06** · 带着经核实的品牌、服务和联系资料可单独用 **07** 制作官网 · 需要预约、选型、商品选择等手机操作体验时，可单独用 **08** 制作小程序 Demo（它与官网可并行，不把小程序演示当作可公开检索的官网资料）。

---

## 专家使用流程

每张图概览一项 Skill 从输入到交付的四步。点击图下链接即可进入对应专家的首次安装入口与成品示例。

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

### 05 · 高收录豆包文章类 skill

[下载 WorkBuddy 安装包 · v2.0.1](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/dist/official-geo-article-v2.0.1.zip) · [复制安装提示词](skills/official-geo-article/README.md#首次安装提示词) · [复制写稿工作流](skills/official-geo-article/README.md#写稿工作流提示词)

本版适配新东方烹饪教育。编辑先选发布视角，再选文章类型，成稿附来源与编辑核验记录。

```mermaid
flowchart LR
    A["输入校区、读者问题"] --> B["选择发布视角"]
    B --> C["官方号 · 六类稿型"]
    B --> D["第三方自媒体 · 六类稿型"]
    C --> E["核对原件与数据"]
    D --> E
    E --> F["交付文章与编辑核验记录"]
```

<details>
<summary>直接复制 · 首次安装到 WorkBuddy</summary>

```text
请在 WorkBuddy 安装或升级「高收录豆包文章类 skill」v2.0.1。
安装包：https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/dist/official-geo-article-v2.0.1.zip

请使用完整 ZIP 导入，保留包内的展示名称和目录结构。如果已安装标识为 official-geo-article 的旧版，先将旧版备份到技能扫描目录外，再更新同一入口。
完成后核对实际安装目录的 VERSION、SKILL.md 和展示字段；如果能查看「已安装」列表，也请检查是否已启用。现在只做安装，等我给选题再写稿。
```

</details>

<details>
<summary>直接复制 · 安装后开始写稿</summary>

```text
请使用「高收录豆包文章类 skill」，给南京新东方烹饪写一篇回答家长“怎么选烹饪学校”的文章。

先让我选谁发：A 学校官方号，B 第三方自媒体号。等我回复后，只列该视角的六种文章类型，等我选好再开始写。
写稿时先核实学校、校区和当期材料；如果我附了资料或选中了知识库，一并核对并注明出处。普通文章按深度稿规范交付；如果我选品牌介绍类，就按品牌介绍模板执行。
交付可直接排版的 Markdown 正文、备选标题和单独的编辑核验记录。
```

</details>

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
