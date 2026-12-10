# AI营销官网架构专家

**Skill · 07Brand Website**

AI营销官网架构专家：把品牌资料做成可预览、可部署的官网文件和 AI 可读资料。

## 安装到 WorkBuddy

1. [下载新版 Skill ZIP · v3.5.4](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/dist/ai-marketing-website-architecture-expert-v3.5.4.zip)
2. 在 WorkBuddy 打开「专家·技能·连接器 → 技能 → 添加技能 → 上传技能」，选择刚下载的 ZIP。
3. 打开「已安装」，搜索 **07Brand Website**。
4. 需要使用时，在对话框输入 `/`，选中 **07Brand Website**。通过「更多操作 → 添加文件」附上任务资料，再按「[第一次怎么用](#第一次怎么用)」操作。

## 安装 Skill 提示词

复制下面整段到 WorkBuddy 对话框发送，安装的是原版 **v3.5.3**。安装后到「已安装」确认名称。页首的下载链接提供新版 ZIP，可按上面的步骤上传。

~~~text
帮我安装「AI营销官网架构专家」，安装后名称为「07Brand Website」。
完整安装包：https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/dist/ai-marketing-website-architecture-expert-v3.5.3.zip

下载并解压完整包，保留 SKILL.md 的 UTF-8 无 BOM 格式和包内展示字段，不要照网页重写。已有旧版时，先备份到 skills 扫描目录之外，再完整替换同一技能，避免重复启用。
运行离线安装自检：python3 -B scripts/check_install.py。
安装后重新读取实际文件并核对列表：名称为「07Brand Website」，说明为「AI营销官网架构专家：把品牌资料做成响应式官网，交付网页与AI可读资料。」。不能观察到实际列表时，分别说明文件检查和注册状态。
最后用大白话说明要提供什么、能拿到什么，并给一条可复制的使用示例。本次只安装与引导。
~~~

**把品牌资料变成一套让客户看得懂、能比较、能联系的官网。**

面向企业负责人、品牌营销人员和GEO服务团队。根据公司介绍、产品或服务资料、实拍图及联系方式，整理来访者需要回答的问题。让服务方式、适合人群、费用口径和可信证据在页面上各有位置。

适合新建品牌官网、改版已有页面，或把分散在PPT和价目表里的内容做成可发给客户的服务展示页。默认采用纯白底、清爽商务风。

![从品牌资料到官网的使用流程](assets/guide-workflow.png)

## 你会得到什么

一套可在浏览器直接预览、可按企业流程部署的 **HTML 官网文件**，兼顾电脑和手机。按实际资料交付：

- 品牌首屏与主要行动，让访客快速知道你做什么、适合谁、如何咨询。
- 可比较的服务方案，列清方式、包含项、适用条件和已有价格口径。
- 团队、资质、案例、现场图片与FAQ等证据区，按资料和客户决策需要取舍。
- 网页及配套素材，以及便于机器读取的llms.txt和Schema.org结构化数据。

## 第一次怎么用

提供品牌名、主营业务、官网用途和真实联系入口。已有官网、公司介绍、价目、团队资料和实拍图可以一并发来。做旧站改版时，加一句希望保留哪些内容。

~~~text
使用AI营销官网架构专家，根据我发的资料制作官网。
品牌：【品牌名称】
主要业务：【产品或服务】
现有资料：【公司介绍、课程表、产品手册、旧官网或实拍图】
主要访客：【例如正在比较方案的企业采购负责人】
希望访客采取的行动：【例如咨询报价、预约到店或查看服务】

请用纯白底、清爽商务风。先复用现有资料，只问影响制作的关键缺项。让访客从首屏看懂业务和下一步，把可比较的服务方案和已有证据放在容易找到的位置。请给我可以直接打开的HTML，并实测电脑和手机布局。
~~~

关键事实以客户资料为准。费用写清适用条件，资质对应实际主体，联系入口使用已确认的电话或网址。客户要求公开调研时，才扩大到相应公开来源。

实际部署后，把可访问的正式页面 URL、发布时间、发布主体和对应题号登记到发布台账。后续同题复测时，把台账和豆包原答附给 06。 [跟做三题示例](https://github.com/haoyun8665/ai-brand-marketing-growth/tree/main/examples/first-project)

## Skill 示例

[![AI营销官网架构专家：整页官网缩略图](https://raw.githubusercontent.com/haoyun8665/ai-brand-marketing-growth/main/examples/website-architecture-example/full-website-thumbnail.png)](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/examples/website-architecture-example/index.html)

点击缩略图下载完整HTML，浏览器打开即可查看。示例用虚构品牌「序白空间」展示纯白商务风、三种服务比较、空间图与FAQ。场景图为AI生成的设计示意。


<details>
<summary>手动安装、升级与自检</summary>

本页 ZIP 为 WorkBuddy 完整安装包。Codex 用户可使用仓库源码完整目录，展示字段由 `agents/openai.yaml` 提供。

Codex可解压后把完整的 ai-marketing-website-architecture-expert 目录放入 ~/.codex/skills/。

需要替换旧名称 brand-ai-website-expert 时，先备份旧目录，再按当前工具的方式启用新版，避免同一工具中重复注册。可用[SHA256SUMS](https://github.com/haoyun8665/ai-brand-marketing-growth/blob/main/dist/SHA256SUMS)核对安装包。

在技能目录运行安装自检：

~~~bash
python3 -B scripts/check_install.py
~~~

检查包含入口、依赖文件与生成器语法。宿主是否识别，以实际安装状态为准。自检结束后，等用户交给你客户资料和制作指令。

</details>

安装显示异常或出现旧拼音名称时，按[统一安装与旧版修复说明](https://github.com/haoyun8665/ai-brand-marketing-growth/blob/main/guides/workbuddy-installation.md)处理。
