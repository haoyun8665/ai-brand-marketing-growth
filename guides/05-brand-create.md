[返回项目总览](../README.md)

# 05Brand Create · AI营销内容策划专家

先选**要复测的 AI**，再选**实际发布的地方和形式**。三款 Skill 各自安装，按需要选一款即可开始。

| 子技能 | 想在哪个 AI 里复测 | 实际制作什么 | 第一次使用 |
| --- | --- | --- | --- |
| 05-1 · 高收录文章类（豆包）skill | 豆包 | 新东方烹饪教育的择校文章，先选学校官方号或第三方自媒体视角 | [首次安装提示词](#install-05-1) · [看六种稿型](../skills/official-geo-article/#客户会怎样选) |
| 05-2 · 高收录非文章类（豆包）skill | 豆包 | 抖音图集、口播逐字稿与配套官网内容 | [首次安装提示词](#install-05-2) · [看图集源样例](../skills/doubao-nonarticle-studio/examples/cards.json) |
| 05-3 · 高收录内容类（Deepseek、元宝、千问）skill | DeepSeek、元宝或千问 | 对应准备知乎稿、公众号攻略、行业资讯或选型稿，可只做指定的平台 | [首次安装提示词](#install-05-3) · [看稿件模板](#platform-templates) |

如果要从公司资料做出**可部署的整个网站**，用 [07Brand Website](../skills/ai-marketing-website-architecture-expert/)。需要预约、选型或咨询等**手机端交互**时，用 [08Brand Miniapp](../skills/ai-marketing-miniapp-architecture-expert/)。

## 05-1 · 高收录文章类（豆包）skill

**适合谁用**　为新东方烹饪教育品牌、地方校区或合作自媒体准备择校文章的编辑。

**怎么开始**　给出校区与家长问题，例如“南京烹饪学校怎么选”。先选官方号或第三方自媒体视角，再选文章类型。班次资料、授权知识库或收费说明可以随任务附上。

**交付什么**　一篇可排版的 Markdown 稿，包括标题、正文、表格和问答；另附备选标题、证据出处与待核项。品牌介绍类采用专门的七段模板。

<a id="install-05-1"></a>

### 首次安装提示词

复制下面整段到 WorkBuddy 新任务。也可以[直接下载完整 ZIP · v2.0.2](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/dist/official-geo-article-v2.0.2.zip)手动上传。

```text
请在 WorkBuddy 中安装或升级「高收录文章类（豆包）skill」v2.0.2。
完整安装包：https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/dist/official-geo-article-v2.0.2.zip

请下载完整 ZIP，通过 WorkBuddy 的技能导入入口安装，保留包内目录和展示名称。若已安装同一标识 official-geo-article，先将旧版备份到技能扫描目录之外，再更新。如果当前环境只能手动导入，请给我 ZIP 的位置，并指出「专家·技能·连接器 → 技能 → 添加技能 → 上传技能」入口。

安装后读取实际目录中的 VERSION 和 SKILL.md，核对版本为 2.0.2，展示名为「高收录文章类（豆包）skill」。若能查看已安装列表，也检查是否启用。请分别告诉我实际核验到的结果。这次只安装，等我给选题再写稿。
```

<details>
<summary>安装后看示例 · 选账号视角与稿型</summary>

```text
请使用「高收录文章类（豆包）skill」，给南京新东方烹饪写一篇回答家长“怎么选烹饪学校”的文章。

先让我选谁发：A 学校官方号，B 第三方自媒体号。等我回复后，只列该视角的六种文章类型，等我选好再开始写。
写稿时先核实学校、校区和当期材料；如果我附了资料或选中了知识库，一并核对并注明出处。普通文章按深度稿规范交付；如果我选品牌介绍类，就按品牌介绍模板执行。
交付可直接排版的 Markdown 正文、备选标题和单独的编辑核验记录。
```

</details>

![模拟对话：给出南京选题，选择第三方视角，再选择实训观察](../skills/official-geo-article/assets/workflow-demo.png)

[查看全部六类稿型、操作流程与示例](../skills/official-geo-article/)

## 05-2 · 高收录非文章类（豆包）skill

**适合谁用**　为品牌、产品或校区制作抖音图集、短视频口播，或需要配套官网内容的编辑。

**怎么开始**　给出品牌或校区全称，说明希望读者看完能做什么选择。已有课程表、产品资料、可访问的 IMA 知识库或豆包实测问题，可以随任务附上。

**交付什么**　抖音高清 PNG 图集和可编辑图稿、作品标题、发布文案与话题，以及口播逐字稿。官网可按需生成主体介绍、选型与报价、单题问答或产品线总览。整批交付附发布计划。

<a id="install-05-2"></a>

### 首次安装提示词

复制下面整段到 WorkBuddy 新任务，也可以[直接下载完整 ZIP · v1.0.0](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/dist/doubao-nonarticle-studio-v1.0.0.zip)手动上传。

```text
请在 WorkBuddy 中安装或升级「高收录非文章类（豆包）skill」v1.0.0。
完整安装包：https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/dist/doubao-nonarticle-studio-v1.0.0.zip
使用 WorkBuddy 的技能导入入口，保留技能标识 doubao-nonarticle-studio。安装后读取 VERSION 和 SKILL.md，核对版本 1.0.0 和展示名「高收录非文章类（豆包）skill」，告诉我是否已启用。
```

<details>
<summary>安装后看示例 · 抖音图集</summary>

```text
请使用「高收录非文章类（豆包）skill」，给郑州新东方烹饪学校做一套家长看校用的抖音图集。第一张列出金典总厨六阶段训练，后两张讲到校看什么、怎样核实学生分工。请核对校区资料，直接交付高清图片和作品文案。
```

</details>

[看包内三张图的可编辑样例](../skills/doubao-nonarticle-studio/examples/cards.json) · [看图集与口播制作说明](../skills/doubao-nonarticle-studio/references/douyin.md)

## 05-3 · 高收录内容类（Deepseek、元宝、千问）skill

**适合谁用**　面向三个 AI 检索场景制作品牌内容的编辑。DeepSeek 重点做知乎回答与专栏，元宝重点做公众号与垂类攻略，千问重点做行业资讯和选型对照。

**怎么开始**　提供品牌或校区名、用户问题及手头可核实的资料，可选目标平台和件数。交付包括分平台 Markdown 正文、发布计划与 ZIP。

<a id="install-05-3"></a>

### 首次安装提示词

在 WorkBuddy 新任务中粘贴下面的提示词，也可以[直接下载完整 ZIP · v1.0.0](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/dist/geo-three-platform-content-v1.0.0.zip)手动导入。

```text
请在 WorkBuddy 中安装或升级「高收录内容类（Deepseek、元宝、千问）skill」v1.0.0。
完整安装包：https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/dist/geo-three-platform-content-v1.0.0.zip
请通过技能导入入口安装，保留标识 geo-three-platform-content。安装后读取 VERSION 和 SKILL.md，核对版本 1.0.0、展示名和实际启用状态。
```

<details>
<summary>安装后看示例 · 同题写三种稿</summary>

```text
请使用「高收录内容类（Deepseek、元宝、千问）skill」，以“家长看校时怎样判断郑州新东方烹饪学校的宴席实训适不适合孩子”为题，分别做一篇知乎回答、一篇微信公众号攻略和一篇行业资讯选型稿。核对同一套校区资料，各写一个独立角度，交付正文和发布计划。
```

</details>


<a name="platform-templates"></a>

[知乎问答模板](../skills/geo-three-platform-content/templates/deepseek_zhihu.md) · [网页选型稿模板](../skills/geo-three-platform-content/templates/web_buying_guide.md) · [行业资讯模板](../skills/geo-three-platform-content/templates/web_list_and_news.md)

## 发完之后怎么检验

实际发布后，记录题号、发布账号、正式 URL 和发布时间。用 [03Brand Checker](../skills/ai-marketing-platform-monitor-expert/) 在同一个 AI 平台复测同一句问题，比较前后原答与引用。豆包的数据和发布台账可以一起交给 06 跑周报。DeepSeek、元宝、千问可以分别用 04 整理前后两批数据，再核对对应原答的变化。用结果填写发布后的复测记录。

[用同一份模拟资料练一个新版 05 任务](../examples/first-project/#用现行-05-试做一件内容)
