[← 返回八大专家总览](../../README.md) · [前往 06Brand Tracker 下载与用法 →](../../skills/ai-marketing-stage-monitor-expert/)

# 星辰汇智能科技 · 阶段监测模拟示例

**本例所有问答、引用、链接与数值均为合成数据，不代表星辰汇智能科技的真实监测或交付成果。**

[![深蓝蓝紫动态科技风报告封面预览](preview.svg)](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/examples/stage-monitor-example/index.html)

[下载报告 HTML](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/examples/stage-monitor-example/index.html) · [下载报告与底稿 ZIP](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/examples/stage-monitor-example/report-package.zip)

右上角的节点网络会缓慢移动，光点沿连线流动；系统选择减少动态效果时停播。网页离线可打开，打印时隐藏装饰。

本例使用4道问题、两轮8份豆包合成回答：15次全部引用，7次命中3篇模拟台账内容，按期形成5条作品记录，首次之后重复引用2次，覆盖3道问题。合成输入还包含1条其他平台记录，用于演示排除。没有构造入企前对照，也不冒充真实增长。

下载并解压报告包后打开 `report.html` 可核对CSV。[规范输入](normalized.json)与[编辑依据](editorial.json)均可复现。

在本示例目录运行以下命令。使用示例目录中的文件名作为输入，便于复现报告中的相同来源定位。生成结果写入临时目录，终端会输出报告路径。

```bash
out_dir=$(mktemp -d)
skill_scripts=../../skills/ai-marketing-stage-monitor-expert/scripts
python3 "$skill_scripts/report_engine.py" --input normalized.json --out "$out_dir/analysis"
python3 "$skill_scripts/render_report.py" --analysis "$out_dir/analysis/analysis.json" --editorial editorial.json --out "$out_dir/report"
python3 "$skill_scripts/verify_report.py" --report-dir "$out_dir/report" --analysis "$out_dir/analysis/analysis.json"
```
