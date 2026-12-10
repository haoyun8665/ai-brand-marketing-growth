# AI品牌营销增长

用于AI品牌营销与GEO工作的技能集合。

| 序号 | Skill | 用途 | 版本 |
| --- | --- | --- | --- |
| 01 | [AI营销价值场景专家](skills/ai-marketing-value-scenario-expert/) | 识别客户购买任务，解释品牌入围理由、商业价值与选择取舍，生成可溯源场景卡HTML | 3.5.1 |

## 01 · AI营销价值场景专家

先通过对话确认本次品牌、业务和服务范围，再结合原始资料与必要的公开研究分析：谁在什么情况下为什么愿意付费，品牌凭什么满足关键选择标准，以及什么情况下应该改选。适用于GEO场景分析和AI品牌营销中的高价值购买决策梳理。

沿用已验证的v3.5.1方法、模板和检查脚本，显示名称与技能标识已统一更新。成品通常为4–6张场景卡和一个可离线打开的HTML；数量以证据支持为准。安装完成只做自检和用法引导，不自动分析示例客户。

### 安装

- 完整技能目录：[skills/ai-marketing-value-scenario-expert/](skills/ai-marketing-value-scenario-expert/)
- 独立安装包：[ai-marketing-value-scenario-expert-v3.5.1.zip](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/dist/ai-marketing-value-scenario-expert-v3.5.1.zip)
- 校验和：[SHA256SUMS](dist/SHA256SUMS)

将解压得到的 `ai-marketing-value-scenario-expert` 完整目录放入当前Agent识别的skills目录。Codex用户级目录通常为 `~/.codex/skills/`；其他工具按各自要求安装并重新加载。检查脚本只需Python 3标准库，资料读取和联网由宿主提供。升级前先备份旧目录并完整替换；如果以前安装的是 `1-chang-jing-dong-cha-zhuan-jia-skill`，新名称是同一技能的迁移版，应备份后停用旧目录，避免重复启用。

可直接复制下面的安装提示词：

```text
帮我安装「AI营销价值场景专家」：
https://github.com/haoyun8665/ai-brand-marketing-growth/tree/main/skills/ai-marketing-value-scenario-expert

请先阅读仓库README，完整安装 skills/ai-marketing-value-scenario-expert/，保留模板、参考资料和脚本。已有同名旧版时先备份再完整替换；若已安装旧名称 1-chang-jing-dong-cha-zhuan-jia-skill，请备份并停用它，避免重复启用。按README验证可用；无法完成的检查如实说明。

安装完成后，用大白话告诉我怎么用、需要提供什么信息、跑完能拿到什么成品，并给我可直接复制改字的示例。安装阶段不要生成场景卡，也不要把教程或示例当成我的品牌。

我开始使用时，先复用已有信息，只询问影响分析的必要缺项；品牌、业务和服务范围明确后再生成。每卡讲清购买任务、商业价值、为什么考虑这个品牌、替代方案和不适合条件。关键判断附可追溯来源，区分事实、自述与推断。精简时保留影响选择的事实与约束，不凑场景数量，不用评分或无关数据制造精度。
```

### 开始使用

准备开始时提供品牌名称、主要产品或服务、服务范围即可；官网/附件、重点问题和竞品均可选，已提供的信息无需重复。只给品牌名时会问必要缺项；明确要求“按公开信息直接分析”时，会先核验主体和业务再继续。

```text
使用AI营销价值场景专家。
品牌：【品牌名称】；业务：【产品或服务】；服务范围：【城市/全国/跨境】。
官网或资料：【网址或附件，可不填】；重点问题：【可不填】。
先复用已有信息，只问影响场景选择的缺项。信息足够就直接生成可溯源HTML，讲清客户为什么在此刻付费、为什么考虑这个品牌、什么条件下应该改选。
```

### 质量要求与验证

每卡说明为什么是这个场景、购买任务与触发、品牌承接事实怎样满足选择标准、替代与退出条件，以及AI可协助的信息任务和下一步。同行共有能力仅能支持入围，不能直接证明品牌更好。精简旧分析须对照原件保留决定性事实与约束；摘要遗漏不等于原文不存在。没有咨询、订单和监测数据时，不声称实测需求量、AI影响、成交或收益。

安装自检：

```bash
python3 skills/ai-marketing-value-scenario-expert/scripts/check_installation.py
```

预期最后一行：`PASS: installation checks completed; no customer report created`。自检不联网，仅使用临时合成数据并清理，不交付测试HTML。

正式报告结构校验：

```bash
python3 skills/ai-marketing-value-scenario-expert/scripts/validate_report.py /absolute/path/report.html --brand "本次品牌名称"
```

以上命令以仓库根目录为运行位置；安装后也可在技能目录内运行 `python3 scripts/check_installation.py`。结构检查不证明事实与商业判断正确，须另按方法文档回到原始来源复核。

技能包保留9个必要文件：入口、版本、UI配置、3份参考、HTML模板和2个检查脚本。没有预设客户成品，未新增或替换原技能的授权声明。
