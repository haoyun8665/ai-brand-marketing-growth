[← 返回八大专家总览](../../README.md) · [前往 04Brand Assessment 下载与用法 →](../../skills/ai-marketing-reputation-evaluation-expert/)

# 星辰汇AI · 真实初监案例

**AI营销声誉评估专家 · 第04项**

这份报告使用星辰汇自己的监测原件：10道相同问题，豆包和DeepSeek各10份完整回答，合计255条关联参考资料。它展示第一次诊断怎样从客户的问题，走到品牌核验、竞品理由、信源问题和六项后续工作。

[![整篇报告缩略图，三列从左到右连续阅读](full-report-thumbnail.png)](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/examples/reputation-evaluation-example/index.html)

点击缩略图[下载完整HTML](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/examples/reputation-evaluation-example/index.html)，用浏览器打开。报告可离线阅读，包含全部20份原答与255条原始参考链接，支持搜索、原答定位、展开收起和打印。

## 图一：先看判断，再看指标的实际范围

![报告首屏、核心判断与三项基线](report-overview.png)

两平台都能讲出“行业聚焦＋GEO与私域承接”的定位，但在案例、产品责任和验收条件上仍要求进一步证明。

图里的**品牌可见度100%只来自豆包Q07的1/1份回答**。本批9道题已点名品牌，只有Q07是周期泛问，且回答带有前文回指线索；它不能说明服务商选型的自然发现覆盖率。DeepSeek的同题1/1单独列在报告中。没有指定发布台账，内容引用率显示“—”；没有可核实序位的推荐名单，前三推荐率也显示“—”。

## 图二：把产品能力与交付责任分开核验

![Rightbot问题的逐题诊断和两平台原答摘录](report-responsibility.png)

豆包识别了接待、初筛、知识库与转人工的价值；DeepSeek追问Rightbot的产品方与星辰汇的交付角色。报告将其作为客户核验问题，说明需要哪些产品与合作材料，没有把模型说法直接写成已核实事实。

客户能从这一页看到：工具能做什么、星辰汇负责什么、为什么这项边界会影响合作；每项判断都能点回原答。

## 图三：参考资料有链接，不等于主体与证据都正确

![同名异主体参考资料的核对与处理](report-identity.png)

豆包的客户反馈与智能体两题，关联资料中出现10条题名指向洗浴/汤泉或电信星辰的记录。报告保留原始链接，但不拿它们证明南京GEO服务商的口碑或产品表现，也不宣称这些记录已经造成某句负面回答。

## 这份案例对应哪一步

- **第03项平台监测**提供原题、原答、平台与参考资料。
- **第04项声誉评估**解释本轮品牌现状、选择理由与证据缺口。本页就是这一项的真实成品。
- **第06项阶段监测**需要发布台账与后续采样，才能核对内容命中与阶段变化。本例不承担发布后成果证明。

## 复现与资料边界

[下载生成配置](report-config.json)后，使用第04项完整技能包里的脚本生成。配置保留了本批原题、完整原答、逐次URL、分析和原件指纹；不含本机绝对路径、账号配置或内部知识库材料。

```bash
python3 scripts/render_report.py --input report-config.json --output report.html
python3 scripts/verify_fixed_metrics.py --html report.html --analysis report-config.json
python3 scripts/verify_report_contract.py --html report.html --config report-config.json
```

当前核心三卡按豆包主基线核算，DeepSeek作为同题对照；两个平台不混成20/20。文件只披露整体导出时间，因此报告明确使用文件导出日，没有补造单条采样时刻或会话ID。

原答对企业客户、产品、价格和竞争对象的描述均按“模型原答”保留。它们不自动成为企业事实或业绩证明。报告补核的来源及取得情况可在后部展开查看。

[返回技能介绍、安装与用法](../../skills/ai-marketing-reputation-evaluation-expert/)
