# AI营销阶段监测专家

**从 AI 的真实回答里，找出哪些内容被反复引用，哪些问题还缺证据。**

AI品牌营销增长系列第 **06** 个专家。面向企业负责人、品牌营销人员和 GEO 服务团队。在内容发布后，用第 03 个专家或其他采集工具导出的豆包原答逐条核对指定发布台账。已有第 04 个专家的同题初监原件时，可作为范围一致的历史参照。适合做阶段汇报、定位内容缺口和规划下一轮同题复测。

![从监测原答到阶段评估的使用流程](assets/guide-workflow.png)

## 你会得到什么

一份可离线打开的 **绿金版 HTML 阶段累计监测报告**，以及可复核的引用、作品和问题覆盖 CSV 底稿。你可以用它回答：

- 豆包一共引用了多少次指定台账里的内容，覆盖了多少题、多少次回答。
- 哪些文章、视频或图文持续被用到，哪些作品在多个阶段再次出现。
- 台账内外分别有哪些常见信源，客户在哪些问题上仍缺少可核对的选择依据。
- 下一轮要维护哪篇作品、补哪类材料、用哪些原题来复测。

报告保留原题、回答编号和来源位置。团队台账按 URL 或作品 ID 匹配。真实重复引用计入累计引用，作品记录按阶段计算。有同口径前测时才判断前后变化。

## WorkBuddy 安装提示词

在 WorkBuddy 中发送：

```text
帮我安装「AI营销阶段监测专家」。
https://github.com/haoyun8665/ai-brand-marketing-growth/tree/main/skills/ai-marketing-stage-monitor-expert

请阅读技能页说明，按当前 WorkBuddy 环境安装完整技能包并运行随包自检。若无法安装或检查，请说明具体原因。已有旧版阶段监测 Skill 时，先识别两个版本并保留备份，再按我指定的版本启用。

安装完成后，用大白话告诉我需要提供哪些文件、能拿到什么成品，并给我一段可复制的使用示例。本次先完成安装与自检。
```

## 安装后这样开始

准备品牌、阶段与截止日、原题清单、豆包原答和逐条引用、指定发布台账。若原题与回答已在同一个导出文件里，可直接提供原文件。已有同题前测或前期原答与引用明细时一并给出，便于续算。

```text
使用 AI营销阶段监测专家。
品牌：【品牌名称】
阶段与截止日：【第二阶段，截至 YYYY-MM-DD】
原题与监测导出：【文件或路径】
指定发布台账：【文件或路径】
前期原答或同题前测：【有就附上】
重点问题：【哪些作品持续被引用，哪些题仍缺证据】

请核对豆包原答、逐次引用与台账 URL，给出团队和大盘洞察、下一轮内容动作与同题复测建议。交付绿金版 HTML 及可复查的 CSV 底稿。
```

第 03 个专家的多平台导出可作为输入。本版本的统计口径为豆包。正式报告沿用本次题库和台账范围。缺记录时保留未知，AI 引用也不直接证明营销归因或成交。

## Skill 示例

[![AI营销阶段监测专家整篇报告缩略图](https://raw.githubusercontent.com/haoyun8665/ai-brand-marketing-growth/main/examples/stage-monitor-example/full-report-thumbnail.png)](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/examples/stage-monitor-example/index.html)

点击缩略图下载完整 HTML，或到 [示例目录](../../examples/stage-monitor-example/) 下载带 CSV 的完整报告包。示例使用虚构品牌及合成记录，展示从两期原答、作品台账到累计报告的过程。

<details>
<summary>手动安装、升级与自检</summary>

下载 [完整技能包 v1.0.0](../../dist/ai-marketing-stage-monitor-expert-v1.0.0.zip)，将解压后的 `ai-marketing-stage-monitor-expert` 完整目录放进宿主识别的 skills 目录。Codex 用户级目录通常为 `~/.codex/skills/`。其他工具按当前环境安装并重新加载。运行脚本需要 Python 3.9+，原始 Excel 和其他导出由宿主读取。[SHA256SUMS](../../dist/SHA256SUMS) 可用于校验下载包。

在技能目录运行：

```bash
python3 scripts/self_test.py
```

自检离线运行，使用合成数据验证统计和生成流程。升级时，先备份再完整替换同名目录。

</details>
