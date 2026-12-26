[返回八大专家总览](../../README.md) · [05 内容策划](../../guides/05-brand-create.md) · [07 官网架构](../ai-marketing-website-architecture-expert/)

# AI营销阶段监测专家

**06Brand Tracker · v1.2.1 · 本地免费**

[下载 WorkBuddy 完整安装包 v1.2.1](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/dist/ai-marketing-stage-monitor-expert-v1.2.1.zip) · [首次安装提示词](#首次安装提示词)

给出固定题库、当期豆包采集表和最新发布台账，即可生成一份绿金 AI 营销周报。品牌团队可以看到本期发布了多少内容、哪些作品被反复引用、哪些问题已把品牌排进前三，还能点开对应原答和来源。最终交付 HTML、核对 CSV 和报告 ZIP。

![06 AI营销阶段监测专家](../../assets/skill-covers/06-brand-tracker.png)

<a id="workbuddy-install"></a>

## 首次安装到 WorkBuddy

对话安装与手动上传 ZIP 任选一种。手动安装时，下载上方的 ZIP，在 WorkBuddy 的「专家·技能·连接器 → 技能 → 添加技能 → 上传技能」导入。

### 首次安装提示词

首次安装时，把下面一段复制到 WorkBuddy 对话框发送。

```text
请从这个 GitHub 地址下载并安装或升级「AI营销阶段监测专家」v1.2.1：
https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/dist/ai-marketing-stage-monitor-expert-v1.2.1.zip

使用 WorkBuddy 的技能导入功能，保留完整目录和包内展示字段。如果已安装同一技能，请先将旧版备份到技能扫描目录之外，再更新为新版。若当前环境只能手动导入，请给我完整 ZIP 的位置和上传入口。

完成后请读取实际安装目录中的 VERSION 和 SKILL.md，核对版本为 1.2.1，展示名为 06Brand Tracker；如果可以查看「已安装」列表，也请核对是否已启用。分别说明已验证的结果。此次只安装，等我提供本期材料再生成周报。
```

<a id="workbuddy-weekly"></a>

## 安装后怎么用

在对话框输入 `/` 选择 **06Brand Tracker**，附上本次文件。若采集表已含完整原题，可以直接指明用哪组原题。

<details>
<summary>查看任务示例 · 生成本期周报</summary>

```text
请使用 06Brand Tracker 为【品牌名称】生成截至【监测日期】的本期 AI 营销周报。使用我附上的豆包采集原表、固定题库和最新发布台账，按绿金周报模板交付。

先核对每道题计划采集的入口、实际有效回答和缺测项，再逐条匹配台账链接。写清累计登记发布数、被引作品数、本期引用次数及其中的重复引用。分别给出内容引用率、品牌可见度、前三推荐率的分子和分母。

逐题展示 APP／WEB 较好的整体名次，注明入口并链接原答；原答明确列出私立分组时单独标注。将本品牌放入竞品榜，按推荐率从高到低排列。选出有原答和具体信源支撑的领先案例，说明下一轮优先补什么、怎么验证。

交付可离线打开的 HTML、核对 CSV 和报告 ZIP，最后检查中文标题、原答跳转和下载文件。本次统计只用指定批次。
```

</details>

若仅替换台账，可直接说「沿用上次的采集原表、题库和排名复核，按这份新台账重算引用并更新发布明细」。需要跨期累计时，明确指定各期原件和截止日。

## 如何读三项比例

| 指标 | 怎样计算 |
|---|---|
| 内容引用率 | 至少采用一条范围内台账作品的回答数 ÷ 全部有效回答数。每答最多计一次，零引用回答计入分母。 |
| 品牌可见度 | 正文出现品牌或已核实别名的回答数 ÷ 可判断正文的回答数。 |
| 前三推荐率 | 进入整体前三或原答明确私立分组前三的回答数 ÷ 可判断位置的回答数。同一回答最多计一次。 |

例如，一份回答三次引用同一篇台账作品，贡献 **1 份命中回答、1 个被引作品、3 次引用**，其中 **2 次是重复引用**。如需算团队在大盘里的引用份额，分母用本期全部有效链接引用次数。

## 运行与核验

使用 Python 3.9 或更高版本。周报使用 `lxml`，读取 Excel 原表时还使用 `openpyxl`。周报生成时自动校验报告、CSV 和 ZIP；可在技能目录运行 `python3 -B scripts/weekly_report.py --help` 检查周报入口，运行 `python3 -B scripts/self_test.py` 检查累计模式。下载包的 SHA256 见[校验清单](https://github.com/haoyun8665/ai-brand-marketing-growth/blob/main/dist/SHA256SUMS)。

[周报输入与操作](references/weekly-workflow.md) · [绿金版式](references/weekly-layout.md) · [多阶段累计口径](references/data-contract.md) · [WorkBuddy 安装与升级](https://github.com/haoyun8665/ai-brand-marketing-growth/blob/main/guides/workbuddy-installation.md)

## 已发布的两期累计示例

[![历史版两期累计报告预览](../../examples/stage-monitor-example/full-report-thumbnail.png)](https://github.com/haoyun8665/ai-brand-marketing-growth/tree/main/examples/stage-monitor-example)

该示例用“星辰汇智能科技”演示两期合成问答及台账的累计核算，保留当时的绿金版式。v1.2.1 默认生成单期绿金周报，明确指定跨期累计时使用深蓝蓝紫版式。[查看示例和底稿](https://github.com/haoyun8665/ai-brand-marketing-growth/tree/main/examples/stage-monitor-example)
