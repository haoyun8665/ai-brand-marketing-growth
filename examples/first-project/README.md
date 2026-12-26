[← 返回八大专家总览](../../README.md) · [先安装需要的 Skill](../../guides/workbuddy-installation.md) · [完整工作流说明](../../guides/workflow.md)

# 三题同题练习 · 会议室预约屏

用同一批问题，练一遍从查原答到核对引用的流程。这里备好了**三道固定题、两轮模拟豆包原答、一篇历史选型稿和一条模拟发布台账**，可直接打开报告复算。需要试装现行的内容技能时，可以接着做下面的第二个练习。

**教学模拟。** 「澄栖协作」是虚构品牌，题单、原答、发布记录和 URL 均为模拟素材。复算可使用随附文件。

澄栖协作演示两种预约屏部署方式。独立排期在独立后台维护会议室。企业日历联动读取资源日历的忙闲，员工仍在原日历预约、改期和取消。购买方是负责会议室部署的行政与 IT，关注入口、日历权限和故障恢复。

可以先直接打开两份报告核对数字。想在 WorkBuddy 跟做时，在对话框输入 `/`，只选当前环节所需的 Skill，再附上表中的材料。[安装入口](../../guides/workbuddy-installation.md)

## 逐步跟做

| 步骤 | 把什么交给它 | 做完看什么 |
| --- | --- | --- |
| **02Brand Discover · 定题** | 提供上面的品牌和业务描述，把会议室预约屏、日历权限、授权恢复作为要核对的方向。 | 使用这份固定练习题单，每道题保持原文。 [三题题单 TXT](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/examples/first-project/monitor-prompts.txt) |
| **03Brand Checker · 取得首轮原答** | 正式项目会把 TXT 附给 03，选定平台后先确认报价。本练习从随附的模拟采样继续。 | 首轮是豆包 WEB 的三份原答，保留题号、回答编号和逐次引用。 [首轮原答](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/examples/first-project/baseline-answers.md) |
| **04Brand Assessment · 找缺口** | 附首轮原答，备注「澄栖协作、会议室预约屏、首轮模拟」。本次首轮资料没有指定发布台账。 | 初监将两道未点名题与一道点名核验题分别统计。找到 Q01 的选型问题及需要核实的部署证据。 [初监报告 HTML](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/examples/first-project/baseline-report.html) |
| **内容准备 · 阅读历史稿件** | 使用初监里的 Q01，加上现成的两份模拟部署与验收材料，先选写法再看稿。 [模拟材料与选型](../content-planning-example/) | 核对现成的[对比型稿件](../content-planning-example/article.md)。本练习把这篇稿件记作模拟发布，用一条记录承接到 06。 [模拟发布台账 CSV](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/examples/first-project/publication-ledger.csv) |
| **06Brand Tracker · 同题复测** | 附首轮原答、同题的[复测原答](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/examples/first-project/followup-answers.md)和[模拟发布台账](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/examples/first-project/publication-ledger.csv)。 | 在报告里找到 F-Q01，核对是哪篇模拟文章被引、出现几次、覆盖了哪道原题。 [下载阶段报告与底稿 ZIP](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/examples/first-project/followup-report.zip) · [台账命中底稿 CSV](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/examples/first-project/citation-rows.csv) |

解压阶段报告包，打开其中的 `report.html`。报告和底稿在同一目录，可以直接使用报告里的下载按钮。

如果选择 07 做官网，可以用相同品牌资料补两种部署方式的比较、日历权限和验收说明。实际部署后，把正式页面 URL、发布时间、发布主体和对应题号也记进台账。 [07 官网文件用法](../../skills/ai-marketing-website-architecture-expert/)

## 自己对一次结果

- **首轮初监**有三份回答、四次引用。两道未点名题里品牌出现一次。唯一有完整候选排序的回答将品牌列在前三。内容引用率因首轮没有指定台账而暂不可核算。
- **复测**有三份回答、五次引用。F-Q01 是唯一一份命中台账的回答，其中两条引用都指向同一篇模拟选型稿。因此，按有效回答算的**内容引用率是 1/3**，按链接次数算的**本期引用份额是 2/5**。阶段累计报告汇总两轮，台账作品的累计引用份额是 **2/9**。
- 两轮题号固定为 **Q01–Q03**。发布台账只纳入一篇 Q01 选型稿。查找每条引用时，从题号定位原答，再用 URL 核对台账。

## 用现行 05 试做一件内容

1. **备材料。** 打开[三题题单](monitor-prompts.txt)，取 Q01 原文。把[模拟部署说明和模拟验收记录](../content-planning-example/)一并交给所选 Skill。说明材料只用于学习，并指定只用这两份资料。
2. **选一种成品。** 想做抖音图集，用 [05-2](../../guides/05-brand-create.md#install-05-2)，让三张图分别讲预约入口、日历权限和验收动作。想做知乎回答，用 [05-3](../../guides/05-brand-create.md#install-05-3)，明确「本次只做一篇知乎回答，目标复测平台是 DeepSeek」。05-1 当前是新东方烹饪择校专用，可另按[校区示例](../../guides/05-brand-create.md#install-05-1)试文章。
3. **核对成品。** 检查它有没有回答 Q01，是否解释了哪类公司适合独立排期、哪类适合联动，以及出现漏授权该怎样验收。稿件引用模拟数字时，能回到模拟记录里的房间范围、次数和时点。在练习记录中把本次成品标为「模拟稿、待发布、未复测」。
4. **把准备好的内容接回原题。** 在真实项目中，正式发布后再用实际 URL 登台账，选回原平台、发送原问并保存原答。想先练怎样核对，可以用上方已有的模拟复测原答与台账做对照。

<details>
<summary>离线重算两份报告</summary>

从本目录运行下方命令。初监报告的校验器需要 Python 环境提供 `lxml`。所用输入文件为[首轮配置](report-config.json)、[分期数据](normalized.json)和[阶段解读](editorial.json)。

```bash
demo_output=$(mktemp -d)
assessment_scripts=../../skills/ai-marketing-reputation-evaluation-expert/scripts
tracker_scripts=../../skills/ai-marketing-stage-monitor-expert/scripts

python3 "$assessment_scripts/render_report.py" --input report-config.json --output "$demo_output/baseline-report.html"
python3 "$assessment_scripts/verify_fixed_metrics.py" --html "$demo_output/baseline-report.html" --analysis report-config.json
python3 "$assessment_scripts/verify_report_contract.py" --html "$demo_output/baseline-report.html" --config report-config.json

python3 "$tracker_scripts/report_engine.py" --input normalized.json --out "$demo_output/analysis"
python3 "$tracker_scripts/render_report.py" --analysis "$demo_output/analysis/analysis.json" --editorial editorial.json --out "$demo_output/followup"
python3 "$tracker_scripts/verify_report.py" --report-dir "$demo_output/followup" --analysis "$demo_output/analysis/analysis.json"
```

初监 HTML 在 `baseline-report.html`。阶段 HTML 和底稿见 `followup/`，可从回答编号和 URL 回查本目录的模拟原件。

</details>
