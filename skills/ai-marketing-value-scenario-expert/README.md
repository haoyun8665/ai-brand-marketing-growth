# AI营销价值场景专家

**找准客户愿意付费的场景，讲清品牌值得被考虑的理由。**

面向企业负责人、品牌营销人员和GEO服务团队。结合品牌资料与必要的公开研究，把产品能力放进具体的购买决定，帮助你明确：向谁、在什么时刻、用什么依据说明品牌价值。

适合在做AI搜索品牌优化（GEO）、梳理品牌卖点或与客户讨论营销方向时使用，为后续选题和内容表达提供依据。

![从品牌资料到场景卡的使用流程](assets/guide-workflow.png)

## 你会得到什么

一份可离线打开、可给客户或团队查看的 **HTML场景卡报告**，通常含4–6张卡，数量以证据支持为准。每张讲清：

- 谁因什么事情开始找方案，为了什么结果付费。
- 品牌的哪项产品与证据能满足关键选择条件。
- 有哪些替代方案，什么情况下不适合选你。
- AI可以帮助比较什么，客户下一步怎样核实、询价或购买。

## WorkBuddy：复制安装

在WorkBuddy中发送：

```text
帮我安装「AI营销价值场景专家」：
https://github.com/haoyun8665/ai-brand-marketing-growth/tree/main/skills/ai-marketing-value-scenario-expert

请阅读仓库及技能页README，按WorkBuddy当前环境完整安装并运行安装自检；无法完成的检查如实说明。已有旧版时先备份，再完整替换，避免重复启用。

安装完成后，用大白话告诉我怎么用、需要提供什么信息、能拿到什么成品，并给我可直接复制改字的示例。安装阶段只做引导，不生成客户报告；我开始分析时，再复用已有信息，只问必要缺项。
```

## 安装后：这样开始

只需品牌、业务、服务范围。官网、资料、重点问题和竞品有就补充；没有资料，也可以明确说“按公开信息直接分析”。

```text
使用AI营销价值场景专家。
品牌：【品牌名称】
主要业务：【产品或服务】
服务范围：【城市、全国或跨境】
官网或资料：【可不填】

请先整理已有信息，只问影响判断的缺项。讲清客户为什么在此刻付费、品牌凭什么进入比较，以及什么条件下应改选，输出可溯源HTML。
```

信息不够会先问清，足够就直接分析。关键事实附来源，推断会标明；精简时保留影响选择的条件。没有比较证据不硬说品牌更好，也不承诺搜索量或成交结果。

<details>
<summary>查看成品：星辰汇（智能）科技的5张场景卡</summary>

下图展示G01“已有营销团队，采购能持续复用的GEO带教”。完整报告还区分联合执行与代运营、AI接待、企业协同全案和课程学习。

![星辰汇（智能）科技G01场景卡成品](https://raw.githubusercontent.com/haoyun8665/ai-brand-marketing-growth/main/examples/starlink-scenario-cards/g01-preview.png)

[下载完整HTML报告](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/examples/starlink-scenario-cards/index.html) · [查看示例说明](https://github.com/haoyun8665/ai-brand-marketing-growth/tree/main/examples/starlink-scenario-cards)

这是基于品牌资料的分析示例，不是成交效果证明，也不是安装后的默认客户。开始使用时请提供自己的品牌，示例事实不作为本次分析输入。

</details>

<details>
<summary>手动安装、升级与自检</summary>

下载[完整技能包 v3.5.4](../../dist/ai-marketing-value-scenario-expert-v3.5.4.zip)，将解压后的 `ai-marketing-value-scenario-expert` 完整目录放入当前Agent识别的skills目录。Codex用户级目录通常为 `~/.codex/skills/`；其他工具按自身环境安装并重新加载。需要Python 3运行检查，资料读取和联网能力由宿主提供。

升级先备份，再完整替换同名目录。若已安装旧名称 `1-chang-jing-dong-cha-zhuan-jia-skill`，先备份并停用旧目录，避免重复启用。[SHA256SUMS](../../dist/SHA256SUMS)用于核对下载包。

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
