[返回项目总览](../README.md)

# 05Brand Create · AI营销内容策划专家

先看内容准备投向哪个平台，再选要生产的内容形式。已上线的子技能可以单独安装。

| 子技能 | 适用任务 | 状态 |
| --- | --- | --- |
| 05-1 · 高收录文章类（豆包）skill | 面向豆包相关问题，把品牌和校区证据写成文章。 | [使用说明](../skills/official-geo-article/) · [安装提示词](#install-05-1) |
| 05-2 · 高收录非文章类（豆包）skill | 抖音高清图集、口播与配套官网内容。 | [使用说明](../skills/doubao-nonarticle-studio/) · [安装提示词](#install-05-2) |
| 05-3 · 高收录内容类（Deepseek、元宝、千问）skill | 知乎回答与专栏、公众号深度稿、行业资讯与选型稿。 | [使用说明](../skills/geo-three-platform-content/) · [安装提示词](#install-05-3) |

## 05-1 · 高收录文章类（豆包）skill

**适合谁用**　为新东方烹饪教育品牌、地方校区或合作自媒体准备择校文章的编辑。

**怎么开始**　给出校区与家长问题，例如“南京烹饪学校怎么选”。先选官方号或第三方自媒体视角，再选文章类型。班次资料、授权知识库或收费说明可以随任务附上。

**交付什么**　一篇可排版的 Markdown 稿，包括标题、正文、表格和问答；另附备选标题、证据出处与待核项。品牌介绍类采用专门的七段模板。

![模拟对话：给出南京选题，选择第三方视角，再选择实训观察](../skills/official-geo-article/assets/workflow-demo.png)

<a id="install-05-1"></a>

### 首次安装提示词

复制下面整段到 WorkBuddy 新任务。也可以[直接下载完整 ZIP · v2.0.2](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/dist/official-geo-article-v2.0.2.zip)手动上传。

```text
请在 WorkBuddy 中安装或升级「高收录文章类（豆包）skill」v2.0.2。
完整安装包：https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/dist/official-geo-article-v2.0.2.zip

请下载完整 ZIP，通过 WorkBuddy 的技能导入入口安装，保留包内目录和展示名称。若已安装同一标识 official-geo-article，先将旧版备份到技能扫描目录之外，再更新。如果当前环境只能手动导入，请给我 ZIP 的位置，并指出「专家·技能·连接器 → 技能 → 添加技能 → 上传技能」入口。

安装后读取实际目录中的 VERSION 和 SKILL.md，核对版本为 2.0.2，展示名为「高收录文章类（豆包）skill」。若能查看已安装列表，也检查是否启用。请分别告诉我实际核验到的结果。这次只安装，等我给选题再写稿。
```

### 安装后试写

```text
请使用「高收录文章类（豆包）skill」，给南京新东方烹饪写一篇回答家长“怎么选烹饪学校”的文章。

先让我选谁发：A 学校官方号，B 第三方自媒体号。等我回复后，只列该视角的六种文章类型，等我选好再开始写。
写稿时先核实学校、校区和当期材料；如果我附了资料或选中了知识库，一并核对并注明出处。普通文章按深度稿规范交付；如果我选品牌介绍类，就按品牌介绍模板执行。
交付可直接排版的 Markdown 正文、备选标题和单独的编辑核验记录。
```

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

### 安装后试用

```text
请使用「高收录非文章类（豆包）skill」，给郑州新东方烹饪学校做一套家长看校用的抖音图集。第一张列出金典总厨六阶段训练，后两张讲到校看什么、怎样核实学生分工。请核对校区资料，直接交付高清图片和作品文案。
```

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

### 安装后试用

```text
请使用「高收录内容类（Deepseek、元宝、千问）skill」，以“家长看校时怎样判断郑州新东方烹饪学校的宴席实训适不适合孩子”为题，分别做一篇知乎回答、一篇微信公众号攻略和一篇行业资讯选型稿。核对同一套校区资料，各写一个独立角度，交付正文和发布计划。
```
