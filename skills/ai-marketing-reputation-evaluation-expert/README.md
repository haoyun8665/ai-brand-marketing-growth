[← 上一步：03 平台监测](https://github.com/haoyun8665/ai-brand-marketing-growth/tree/main/skills/ai-marketing-platform-monitor-expert/) · [🏠 返回总览](https://github.com/haoyun8665/ai-brand-marketing-growth) · **当前：04 声誉评估** · [下一步：05 内容策划 →](https://github.com/haoyun8665/ai-brand-marketing-growth/tree/main/skills/official-geo-article/) · [或并行：07 官网架构 →](https://github.com/haoyun8665/ai-brand-marketing-growth/tree/main/skills/ai-marketing-website-architecture-expert/)

# AI营销声誉评估专家

**04Brand Assessment · v2.1.0 · 本地免费运行**

[**下载新版 Skill ZIP · v2.1.0**](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/dist/ai-marketing-reputation-evaluation-expert-v2.1.0.zip)　｜　[首次安装提示词](#首次安装提示词)　｜　[查看新版截图](#新版示例)

客户没有点名时，AI 会把你的品牌列入候选吗？客户点名追问费用、交付或售后时，哪些回答会影响选择？用首轮监测资料生成一份**可离线阅读的蓝色光感 HTML 初监报告**，从每条关键判断回查原答，确定接下来优先做的六件事。

![04 AI营销声誉评估专家](https://raw.githubusercontent.com/haoyun8665/ai-brand-marketing-growth/main/assets/skill-covers/04-brand-assessment.png)

## 首次安装到 WorkBuddy

对话安装与手动上传 ZIP 任选一种。

**手动上传**　[下载完整 ZIP](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/dist/ai-marketing-reputation-evaluation-expert-v2.1.0.zip)，在 WorkBuddy 打开「专家·技能·连接器 → 技能 → 添加技能 → 上传技能」，选择原 ZIP。升级前先将同一技能的旧版本备份到扫描目录之外。到「已安装」搜索 **04Brand Assessment**，确认后直接跳到[安装后怎么用](#安装后怎么用)。

**对话安装**　复制下一段给 WorkBuddy。需要能下载 GitHub 文件并在本机运行 Python 3.9 或以上版本。若当前环境无法导入，可按上方步骤手动上传。

<a name="安装提示词"></a>

### 首次安装提示词

```text
请为 WorkBuddy 安装或升级「AI营销声誉评估专家」v2.1.0，显示名为「04Brand Assessment」，技能 ID 为 ai-marketing-reputation-evaluation-expert。本次只安装和自检，不读取客户资料，不生成客户报告。

完整安装包
https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/dist/ai-marketing-reputation-evaluation-expert-v2.1.0.zip
SHA256 清单
https://raw.githubusercontent.com/haoyun8665/ai-brand-marketing-growth/main/dist/SHA256SUMS

1. 按完整文件名核对 ZIP 的 SHA256。先在临时目录解压，核对 SKILL.md、VERSION、agents、scripts、references 和 assets。校验失败或无法下载时停止，保留现有版本并告诉我如何手动导入。不要按网页重写技能。
2. 确认 ID 和版本一致，先在解压后的技能根目录运行 python3 -B scripts/deliver.py --self-test。预期 4 题、4 答、8 次有效引用，舆情主题计数为 3 和 2。未通过就不要替换旧版。
3. 使用 WorkBuddy 支持的方式导入完整目录，保留包内展示字段和资源。同 ID 已安装时先备份到技能扫描目录之外再升级。同版完整则直接复验，遇到更高版本不要降级。不重复安装，不改动其他技能和旧报告。
4. 从实际安装位置重读版本并重新自检。分别告诉我安装位置、版本、自检结果和「已安装」中的显示名。看不到列表时说明注册状态待确认，告诉我到哪里查。
```

<a name="第一次怎么用"></a>

## 安装后怎么用

在 WorkBuddy 对话框输入 `/`，选择 **04Brand Assessment**。通过「更多操作 → 添加文件」附上监测原件，然后在同一个对话说明要生成初监报告。品牌、范围和平台在原表里写清楚了就可以直接使用。

| 准备什么 | 具体材料 |
| --- | --- |
| 首轮监测原件 | 03 的完整回答与任务记录，或已有的 Excel 原表。保留原题、完整原答、逐次引用、平台、入口、采样时间和回答标识。确认无引用的原答也保留。 |
| 按需补充 | 同名品牌的主体范围、产品别名、竞品、可核实的企业材料。舆情导出可辅助定位，只有汇总表时无法回查原文。 |
| 计算内容引用率时补充 | 指定发布台账，包含可核对的作品标题、发布主体和原始链接。未提供也能做其余初监分析。 |

<a name="使用提示词"></a>

<details>
<summary>查看任务示例 · 生成声誉初监报告</summary>

```text
请用「04Brand Assessment」处理我附上的首次监测资料，生成一份给品牌负责人的 AI 营销声誉初监报告。仅分析本批资料，不重新采集或上传数据。

先从原表确认品牌、业务范围、平台、采样期和别名。按回答身份关联原题、完整回答和逐次引用。缺少必要信息时一次列清，原表已有的信息直接使用。

按内容引用率、品牌可见度、品牌前三推荐率的顺序列出基线，注明各自分子和分母。没有指定发布台账时，内容引用率标为暂不可核算。点名题用于背调，排除在自然可见度之外。只对可核实的候选清单判位。

逐题讲清客户想判断什么、AI 提供了哪些有利信息、缺口在哪里、可能影响哪一步选择。同题比较竞品和信源，区分原答说法与已核实事实。

在整体洞察中复核负面舆情。只统计直接指向本品牌的独立语义片段，合并同一来源中同主题的重叠摘录。有命中时按次数展示「负面舆情主题提及排行」，分列原题、原答、引用标题，能点回原文。平台词事件、主题提及和已证实投诉分开处理。资料缺失与已审阅无命中分别说明。

最后按「看清缺口、形成选择理由、部署与验证」各给两项优先工作，逐项对应前文证据。使用包内蓝色光感母版和生成脚本，保留「@星辰AI营销院」和「星辰AI营销专家团 出品」。核对数据、原文跳转、电脑和手机排版。只交付一个可离线打开的 HTML，说明保存位置和未能完成的检查。
```

</details>

## 新版示例

下图使用包内虚构品牌「远汀协作」的合成样例。两个主题分别有 **3 次、2 次提及**。展开证据即可定位原文，次数反映的是本批资料中直接相关的片段数量，不能据此认定投诉件数。

[![新版负面舆情主题提及排行和原文回查](assets/proof/risk-1440.jpg)](assets/proof/risk-1440.jpg)

[查看手机排版](assets/proof/risk-390.jpg) · [首屏](assets/proof/cover-1440.jpg) · [三项基线](assets/proof/baseline-1440.jpg) · [逐题判断](assets/proof/task-1440.jpg) · [竞品对比](assets/proof/compare-1440.jpg) · [六项优先工作](assets/proof/strategy-1440.jpg)

<details>
<summary>初监工作流程与既有实测案例</summary>

![从首次采样原答到品牌声誉评估的流程](assets/guide-workflow.png)

[![星辰汇AI既有初监报告缩略图](https://raw.githubusercontent.com/haoyun8665/ai-brand-marketing-growth/main/examples/reputation-evaluation-example/full-report-thumbnail.png)](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/examples/reputation-evaluation-example/index.html)

[星辰汇AI实测案例与截图解读](https://github.com/haoyun8665/ai-brand-marketing-growth/tree/main/examples/reputation-evaluation-example)保留原采样时的版本。10 道题、豆包与 DeepSeek 共 20 份原答、255 条关联参考资料。9 道题已点名，剩下 1 道周期题的结果不能外推到服务商选择。缺少指定台账和有序候选清单，内容引用率与前三推荐率均暂不可核算。

把优先问题、原答位置和待核实事实交给 05 策划内容，或交给 07 安排官网栏目。需要复测时保留首轮原件供 06 使用。[跟做三题示例](https://github.com/haoyun8665/ai-brand-marketing-growth/tree/main/examples/first-project)

</details>

<details>
<summary>下载校验与本地自检</summary>

[安装包清单](https://github.com/haoyun8665/ai-brand-marketing-growth/blob/main/dist/workbuddy-packages.json) · [SHA256 校验清单](https://github.com/haoyun8665/ai-brand-marketing-growth/blob/main/dist/SHA256SUMS) · [安装与旧版修复指南](https://github.com/haoyun8665/ai-brand-marketing-growth/blob/main/guides/workbuddy-installation.md)

在解压后包含 `SKILL.md` 的目录运行。自检使用合成资料，不访问客户文件。Python 标准库即可完成，已有 lxml 时自动追加结构检查。

```bash
python3 -B scripts/deliver.py --self-test
```

[运行与验收](references/run.md) · [原件与指标口径](references/data-contract.md) · [字样与排版](references/proof.md) · [报告底稿配置](references/render-config.md)

Codex 用户可使用本仓库中该专家的完整源码目录。WorkBuddy 请选择页首 ZIP，包内已补齐客户端展示字段。

</details>

---

[← 上一步：03 平台监测](https://github.com/haoyun8665/ai-brand-marketing-growth/tree/main/skills/ai-marketing-platform-monitor-expert/) · [🏠 返回八大专家总览](https://github.com/haoyun8665/ai-brand-marketing-growth) · [下一步：05 内容策划 →](https://github.com/haoyun8665/ai-brand-marketing-growth/tree/main/skills/official-geo-article/) · [或并行：07 官网架构 →](https://github.com/haoyun8665/ai-brand-marketing-growth/tree/main/skills/ai-marketing-website-architecture-expert/)
