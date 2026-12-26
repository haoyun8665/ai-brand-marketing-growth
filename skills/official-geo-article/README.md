[← 上一步：04 声誉评估](../ai-marketing-reputation-evaluation-expert/) · [🏠 返回总览](../../README.md) · **当前：05 内容策划** · [并行：07 官网架构](../ai-marketing-website-architecture-expert/) · [下一步：06 阶段监测 →](../ai-marketing-stage-monitor-expert/)

# AI营销内容策划专家

**Skill · 05Brand Create** ｜ 本地免费运行

**首次使用**　[首次安装提示词](#首次安装提示词) · [手动上传 ZIP](#手动上传-zip)

> **一句话定位**：先围绕同一客户问题横向比较五种文章写法（避坑、价格透明、维度对比、品牌实力、机制实测），选定角度并通过 13 项反软文校验后，产出有据可查的 **七段式官方号 GEO 审阅稿**。
> **适合谁用**：需要为百家号、搜狐号、头条号或网易号准备品牌官方科普与选型稿的企业负责人、内容运营和 GEO 服务团队。

![05 AI营销内容策划专家。跨行业官方号 GEO 文章，从同题选型到有据成稿。](assets/cover.png)

![提供品牌资料、选择同题写法、核实证据并组织七段、审校与交付。](assets/guide-workflow.png)

## 首次安装到 WorkBuddy

对话安装与手动上传 ZIP 任选一种。

### 手动上传 ZIP

1. [下载新版 Skill ZIP · v1.0.3](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/dist/official-geo-article-v1.0.3.zip)
2. 在 WorkBuddy 打开「专家·技能·连接器 → 技能 → 添加技能 → 上传技能」，选择刚下载的 ZIP。
3. 打开「已安装」，搜索 **05Brand Create**。
4. 需要使用时，在对话框输入 `/`，选中 **05Brand Create**。通过「更多操作 → 添加文件」附上任务资料，再按[安装后怎么用](#安装后怎么用)操作。

### 首次安装提示词

复制下面整段到 WorkBuddy 对话框发送，将自动拉取已验证的原版稳定包（**v1.0.2**）并完成离线自检，安装后到「已安装」确认名称即可直接使用（与方式一二选一即可，无需重复安装）：

```text
帮我安装「AI营销内容策划专家」，安装后名称为「05Brand Create」。
完整安装包：https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/dist/official-geo-article-v1.0.2.zip

下载并解压完整包，保留 SKILL.md 的 UTF-8 无 BOM 格式和包内展示字段，不要照网页重写。已有旧版时，先备份到 skills 扫描目录之外，再完整替换同一技能，避免重复启用。
运行离线安装自检：python3 -B scripts/check_installation.py。
安装后重新读取实际文件并核对列表：名称为「05Brand Create」，说明为「AI营销内容策划专家：把客户问题和品牌证据，写成可发布的GEO文章。」。不能观察到实际列表时，分别说明文件检查和注册状态。
最后用大白话说明要提供什么、能拿到什么，并给一条可复制的使用示例。本次只安装与引导。
```

## 你会得到什么

- **同一个主题的五种写法。** 避坑、价格透明、维度对比、品牌实力、机制实测。每种写法都说明能回答什么、哪些证据已经具备、还缺什么原件，给出一项推荐理由。回复类型名即可选定，回复“确认”采用推荐项。
- **一篇可供审阅的 Markdown 稿。** 一个主标题与两个备选。正文按七段展开，在结尾附可定位信源和 3–5 条能独立阅读的 FAQ。文章解释读者怎样比较和核实，保留现实代价、适用范围、改选条件。
- **发布前核对结果。** 脚本快速检查 13 项反软文规则，再逐条核实原件、品牌位置、数字口径及边界。未过硬项或仍缺关键证据时，稿件保留草稿状态，并列出该补的原件。

01 产出的购买场景可以用来选题，02 的意图清单可以提供真实问法，04 的评估可以指明该补的事实。也可从你的品牌产品资料独立开始。

<a name="第一次怎么用"></a>

## 安装后怎么用

已在「已安装」中确认此 Skill 后，在对话框输入 `/` 选中 **05Brand Create**，附上所需资料，用自己的话说明任务即可。

提供品牌、产品或服务、对应资料。已有主题、目标平台、文章类型可直接写明。只给资料时，技能会找一个证据较充分的主题，展示五种写法，等你选定后成稿。

<details>
<summary>查看任务示例 · 策划并撰写官方号文章</summary>

```text
使用 AI营销内容策划专家。
品牌：【品牌名称】
产品或服务：【适用的具体产品或服务】
品牌资料：【附产品手册、服务说明、记录或授权知识库材料】
希望回答的用户问题：【有就填写】
目标平台：【百家号／搜狐号／头条号／网易号，可先不定】

请先在同一主题下展示五种写法。每种说明能回答的具体问题、已有证据和待补原件，推荐一种并说明理由。等我选定后再写七段式正文，交付一个主标题、两个备选、信源声明、FAQ 与逐项核对结果。
```

</details>

提供 01 场景卡、02 意图地图或 04 评估报告时，先核对其中相关的用户问题和证据缺口，再回到品牌及公开原件。平台投稿前以当期规则、行业准入和账号权限为准。

稿件审核并实际发布后，把正式 URL、标题、发布时间、发布主体和对应题号写进发布台账。与后续豆包原答一起附给 06。 [跟做三题示例](https://github.com/haoyun8665/ai-brand-marketing-growth/tree/main/examples/first-project)

## Skill 示例

[![会议室预约屏选型示例。整篇稿件从左至右预览。](https://raw.githubusercontent.com/haoyun8665/ai-brand-marketing-growth/main/examples/content-planning-example/full-article-thumbnail.png)](https://github.com/haoyun8665/ai-brand-marketing-growth/blob/main/examples/content-planning-example/article.md)

点击缩略图查看 [完整 Markdown 示例稿](https://github.com/haoyun8665/ai-brand-marketing-growth/blob/main/examples/content-planning-example/article.md)。另有[五种选型、两份模拟资料与校验说明](https://github.com/haoyun8665/ai-brand-marketing-growth/tree/main/examples/content-planning-example/)。示例品牌、资料与数据均为虚构，用于演示流程和成品。

<details>
<summary>手动安装、升级与自检</summary>

本页 ZIP 为 WorkBuddy 完整安装包。Codex 用户可使用仓库源码完整目录，展示字段由 `agents/openai.yaml` 提供。

用于手动管理时，将解压后的 `official-geo-article` 目录完整放入当前工具识别的 skills 目录。Codex 用户级目录通常为 `~/.codex/skills/`。安装到其他工具时，以该工具识别的目录和重新加载方式为准。

升级前备份已有目录，再完整替换同名目录。用 [SHA256SUMS](https://github.com/haoyun8665/ai-brand-marketing-growth/blob/main/dist/SHA256SUMS) 核对下载包。

在技能目录运行离线安装自检，需要 Python 3：

```bash
python3 scripts/check_installation.py
```

审稿时，由执行者根据本篇原件生成项目 JSON，再运行：

```bash
python3 scripts/check_official_geo.py article.md --profile project.json
```

[项目词表](references/project-knowledge.md)说明字段和填法。未经核对的事实、品牌位置、独立信源和行业边界仍需对照[技能验收表](SKILL.md)逐项确认。

</details>

安装显示异常或出现旧拼音名称时，按[统一安装与旧版修复说明](https://github.com/haoyun8665/ai-brand-marketing-growth/blob/main/guides/workbuddy-installation.md)处理。

---

[← 上一步：04 声誉评估](../ai-marketing-reputation-evaluation-expert/) · [🏠 返回八大专家总览](../../README.md) · [下一步：06 阶段监测 →](../ai-marketing-stage-monitor-expert/)
