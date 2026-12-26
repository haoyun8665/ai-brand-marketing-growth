[← 返回八大专家总览](../../README.md) · **当前：01 价值场景** · [下一步：02 意图洞察 →](../geo-intent-discovery/)

# AI营销价值场景专家

**Skill · 01Brand Value** ｜ 本地免费运行

**首次使用**　[首次安装提示词](#首次安装提示词) · [手动上传 ZIP](#手动上传-zip)

> **一句话定位**：找准客户愿意付费的真实购买场景，讲清品牌值得进入候选名单的决定性理由，交付可离线阅读的 **HTML 品牌价值场景卡**。
> **适合谁用**：企业负责人、品牌市场负责人、内容操盘手及 GEO 服务团队（适合在启动 AI 搜索优化前先锚定「卖给谁、在什么时刻切入、凭什么证据赢」）。

![01 AI营销价值场景专家头图，展示品牌价值场景卡](../../assets/skill-covers/01-brand-value.png)

![从品牌资料到场景卡的使用流程](assets/guide-workflow.png)

## 首次安装到 WorkBuddy

对话安装与手动上传 ZIP 任选一种。

### 手动上传 ZIP

1. [下载新版 Skill ZIP · v3.5.8](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/dist/ai-marketing-value-scenario-expert-v3.5.8.zip)
2. 在 WorkBuddy 打开「专家·技能·连接器 → 技能 → 添加技能 → 上传技能」，选择刚下载的 ZIP。
3. 打开「已安装」，搜索 **01Brand Value**。
4. 需要使用时，在对话框输入 `/`，选中 **01Brand Value**。通过「更多操作 → 添加文件」附上任务资料，再按[安装后怎么用](#安装后怎么用)操作。

### 首次安装提示词

复制下面整段到 WorkBuddy 对话框发送，将自动拉取已验证的原版稳定包（**v3.5.7**）并完成离线自检，安装后到「已安装」确认名称即可直接使用（与方式一二选一即可，无需重复安装）：

```text
帮我安装「AI营销价值场景专家」，安装后名称为「01Brand Value」。
完整安装包：https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/dist/ai-marketing-value-scenario-expert-v3.5.7.zip

下载并解压完整包，保留 SKILL.md 的 UTF-8 无 BOM 格式和包内展示字段，不要照网页重写。已有旧版时，先备份到 skills 扫描目录之外，再完整替换同一技能，避免重复启用。
运行离线安装自检：python3 -B scripts/check_installation.py。
安装后重新读取实际文件并核对列表：名称为「01Brand Value」，说明为「AI营销价值场景专家：找准客户为什么买，输出品牌价值场景卡。」。不能观察到实际列表时，分别说明文件检查和注册状态。
最后用大白话说明要提供什么、能拿到什么，并给一条可复制的使用示例。本次只安装与引导。
```

## 你会得到什么

一份可离线打开、可给客户或团队查看的 **HTML场景卡报告**，通常含4–6张卡，数量以证据支持为准。每张讲清：

- 谁因什么事情开始找方案，为了什么结果付费。
- 品牌的哪项产品与证据能满足关键选择条件。
- 有哪些替代方案，什么情况下不适合选你。
- AI可以帮助比较什么，客户下一步怎样核实、询价或购买。

<a name="第一次怎么用"></a>

## 安装后怎么用

已在「已安装」中确认此 Skill 后，在对话框输入 `/` 选中 **01Brand Value**，附上所需资料，用自己的话说明任务即可。

只需品牌、业务、服务范围。官网、资料、重点问题和竞品有就补充；没有资料，也可以明确说“按公开信息直接分析”。

<details>
<summary>查看任务示例 · 梳理品牌价值场景</summary>

```text
使用AI营销价值场景专家。
品牌：【品牌名称】
主要业务：【产品或服务】
服务范围：【城市、全国或跨境】
官网或资料：【可不填】

请先整理已有信息，只问影响判断的缺项。讲清客户为什么在此刻付费、品牌凭什么进入比较，以及什么条件下应改选，输出可溯源HTML。
```

</details>

信息不够会先问清，足够就直接分析。关键事实附来源，推断会标明；精简时保留影响选择的条件。没有比较证据不硬说品牌更好，也不承诺搜索量或成交结果。

下一步可以把本次场景卡、已确认的业务范围和客户原问附给 02。请让 02 从购买任务和适用条件提炼问题，并保留能回查的依据。 [跟做三题示例](https://github.com/haoyun8665/ai-brand-marketing-growth/tree/main/examples/first-project)

## Skill 示例

[![AI营销价值场景专家：整篇报告缩略图](https://raw.githubusercontent.com/haoyun8665/ai-brand-marketing-growth/main/examples/skill-example/full-report-thumbnail.png)](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/examples/skill-example/index.html)

点击缩略图下载完整HTML报告，浏览器打开即可阅读。示例仅展示成品，实际分析以你提供的品牌为准。


<details>
<summary>手动安装、升级与自检</summary>

本页 ZIP 为 WorkBuddy 完整安装包。Codex 用户可使用仓库源码完整目录，展示字段由 `agents/openai.yaml` 提供。

用于手动管理时，将解压后的 `ai-marketing-value-scenario-expert` 完整目录放入当前Agent识别的skills目录。Codex用户级目录通常为 `~/.codex/skills/`；其他工具按自身环境安装并重新加载。需要Python 3运行检查，资料读取和联网能力由宿主提供。

升级先备份，再完整替换同名目录。若已安装旧名称 `1-chang-jing-dong-cha-zhuan-jia-skill`，先备份并停用旧目录，避免重复启用。[SHA256SUMS](https://github.com/haoyun8665/ai-brand-marketing-growth/blob/main/dist/SHA256SUMS)用于核对下载包。

在技能目录运行安装自检：

```bash
python3 scripts/check_installation.py
```

自检不联网，仅使用临时合成数据并清理，不生成客户报告。正式报告可检查结构与引用：

```bash
python3 scripts/validate_report.py /absolute/path/report.html --brand "本次品牌名称"
```

结构检查不证明商业判断正确，关键主张仍需核对原始来源。

</details>

安装显示异常或出现旧拼音名称时，按[统一安装与旧版修复说明](https://github.com/haoyun8665/ai-brand-marketing-growth/blob/main/guides/workbuddy-installation.md)处理。

---

[← 返回八大专家总览](../../README.md) · [下一步：02 AI营销意图洞察专家 →](../geo-intent-discovery/)
