[← 上一步：05 内容策划](../official-geo-article/) · [🏠 返回总览](../../README.md) · **当前：06 阶段监测** · [官网补证：07 官网架构 →](../ai-marketing-website-architecture-expert/)

# AI营销阶段监测专家

**Skill · 06Brand Tracker** ｜ 本地免费运行

> **一句话定位**：内容发布上线后，将分期同题的**豆包原答**（引用链接完整可溯源）与实际发布台账逐条核对，输出 **绿金版 HTML 阶段累计监测报告** 与 **可复查 CSV 底稿**。
> **适合谁用**：企业负责人、品牌营销负责人与 GEO 服务团队（适合做阶段复盘汇报、识别高复用常青内容及规划下一轮补证动作）。

![06 AI营销阶段监测专家头图，展示阶段监测报告](../../assets/skill-covers/06-brand-tracker.png)

![准备豆包原答与发布台账，逐次匹配引用，查看阶段表现，交付阶段报告与 CSV](assets/guide-workflow.png)

## 安装到 WorkBuddy（两种方式任选其一）

### 方式一：下载新版 ZIP 直接上传（推荐新手 · 30 秒搞定）

1. [下载新版 Skill ZIP · v1.2.0](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/dist/ai-marketing-stage-monitor-expert-v1.2.0.zip)
2. 在 WorkBuddy 打开「专家·技能·连接器 → 技能 → 添加技能 → 上传技能」，选择刚下载的 ZIP。
3. 打开「已安装」，搜索 **06Brand Tracker**。
4. 需要使用时，在对话框输入 `/`，选中 **06Brand Tracker**。通过「更多操作 → 添加文件」附上任务资料，再按「[第一次怎么用](#第一次怎么用)」操作。

### 方式二：复制提示词自动安装（免手动传包）

复制下面整段到 WorkBuddy 对话框。提示词和直接下载都指向 **v1.2.0**。下载和导入完成后可在本地运行安装自检。

```text
帮我安装「AI营销阶段监测专家」，安装后名称为「06Brand Tracker」。
完整安装包：https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/dist/ai-marketing-stage-monitor-expert-v1.2.0.zip

使用当前环境的常规下载与导入功能，保留安装包内的完整目录、UTF-8 无 BOM 格式和展示字段。已有旧版时，先备份到 skills 扫描目录之外，再完整替换同一技能，避免重复启用。
运行离线安装自检：python3 -B scripts/self_test.py。
安装后重新读取实际文件并核对列表：名称为「06Brand Tracker」，说明为「AI营销阶段监测专家：核对内容台账与AI引用，评估阶段成果和下一步动作。」。不能观察到实际列表时，分别说明文件检查和注册状态。
最后用大白话说明要提供什么、能拿到什么，并给一条可复制的使用示例。本次只安装与引导。
```

## 你会得到什么

一份可离线打开的 **绿金版 HTML 阶段累计监测报告**，以及可复核的引用、作品和问题覆盖 CSV 底稿。你可以用它回答：

- 豆包一共引用了多少次指定台账里的内容，覆盖了多少题、多少次回答。
- 哪些文章、视频或图文持续被用到，哪些作品在多个阶段再次出现。
- 台账内外分别有哪些常见信源，客户在哪些问题上仍缺少可核对的选择依据。
- 下一轮要维护哪篇作品、补哪类材料、用哪些原题来复测。

报告保留原题、回答编号和来源位置。团队引用份额按次数计算，分子是台账命中的引用次数，分母是全部引用次数。若要与初监比较回答覆盖比例，请用命中台账的回答份数除以同口径的有效回答份数。团队台账按 URL 或作品 ID 匹配。真实重复引用计入累计引用，作品记录按阶段计算。对比前先核对题库、平台、入口和回答分母。独立前测或同批旧内容组须附原件依据并单列。

## 第一次怎么用

准备品牌、阶段与截止日、原题清单、豆包原答和逐条引用、指定发布台账。若原题与回答已在同一个导出文件里，可直接提供原文件。已有同题前测或前期原答与引用明细时一并给出，便于续算。

```text
使用 AI营销阶段监测专家。
品牌：【品牌名称】
阶段与截止日：【第二阶段，截至 YYYY-MM-DD】
原题与监测导出：【文件或路径】
指定发布台账：【文件或路径】
前期原答或同题前测：【有就附上】
重点问题：【哪些作品持续被引用，哪些题仍缺证据】

请核对豆包原答、逐次引用与台账 URL，说清台账中的作品被引用了多少次，以及全部来源中还有哪些值得关注、下一轮内容动作与同题复测建议。交付绿金版 HTML 及可复查的 CSV 底稿。
```

第 03 个专家的多平台导出可作为输入。宿主先按[数据契约](references/data-contract.md)整理原件，保留原题、回答 ID、平台与原件定位，统计脚本只纳入豆包回答。发布台账记录实际 URL、发布主体和本次纳入范围。统计、排版和核对全程离线。采用已确认的口腔单次监测口径时，使用相应的口腔监测 Skill。缺正文或同口径前测时，相应结论保留未知。报告中的引用变化对应本批样本。

交回 05 或 07 时，请带上原题、能回查的原答编号、被引用的作品和仍缺的证据。要比较前后变化，先核对两轮的题组、平台、入口和分母。 [跟做三题示例](https://github.com/haoyun8665/ai-brand-marketing-growth/tree/main/examples/first-project)

## Skill 示例

[![阶段监测报告预览，展示累计成果和阶段趋势](../../examples/stage-monitor-example/full-report-thumbnail.png)](../../examples/stage-monitor-example/full-report-thumbnail.png)

点击缩略图查看整篇绿金版。下载完整报告包可同时打开 HTML 和对应 CSV。

[下载完整 HTML](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/examples/stage-monitor-example/index.html) · [下载 HTML 和 CSV 底稿](https://github.com/haoyun8665/ai-brand-marketing-growth/blob/main/examples/stage-monitor-example/report-package.zip) · [查看示例数据及复现说明](https://github.com/haoyun8665/ai-brand-marketing-growth/tree/main/examples/stage-monitor-example)

示例使用“星辰汇智能科技”的名称，问答、引用和数字均为合成记录，展示从两期原答和作品台账到累计报告的过程。

<details>
<summary>手动安装、升级与自检</summary>

本页 ZIP 为 WorkBuddy 完整安装包。Codex 用户可使用仓库源码完整目录，展示字段由 `agents/openai.yaml` 提供。

下载 [完整技能包 v1.2.0](https://github.com/haoyun8665/ai-brand-marketing-growth/blob/main/dist/ai-marketing-stage-monitor-expert-v1.2.0.zip)，将解压后的 `ai-marketing-stage-monitor-expert` 完整目录放进宿主识别的 skills 目录。Codex 用户级目录通常为 `~/.codex/skills/`。其他工具按当前环境安装并重新加载。运行脚本需要 Python 3.9+，原始 Excel 和其他导出由宿主读取。[SHA256SUMS](https://github.com/haoyun8665/ai-brand-marketing-growth/blob/main/dist/SHA256SUMS) 可用于校验下载包。

在技能目录运行：

```bash
python3 scripts/self_test.py
```

自检离线运行，使用合成数据验证统计和生成流程。升级时，先备份到 skills 扫描目录之外，再完整替换同名目录。

</details>

安装显示异常或出现旧拼音名称时，按[统一安装与旧版修复说明](https://github.com/haoyun8665/ai-brand-marketing-growth/blob/main/guides/workbuddy-installation.md)处理。

---

[← 上一步：05 内容策划](../official-geo-article/) · [🏠 返回八大专家总览](../../README.md) · [官网信源建设：07 官网架构 →](../ai-marketing-website-architecture-expert/)
