[← 上一步：01 价值场景](../ai-marketing-value-scenario-expert/) · [🏠 返回总览](../../README.md) · **当前：02 意图洞察** · [下一步：03 平台监测 →](../ai-marketing-platform-monitor-expert/)

# AI营销意图洞察专家

**Skill · 02Brand Discover** ｜ 本地免费运行（无需额外配置外部模型 API Key）

**首次使用**　[首次安装提示词](#首次安装提示词) · [手动上传 ZIP](#手动上传-zip)

> **一句话定位**：将公开搜索下拉线索、品牌资料与客户常见疑问整理为结构化的 **HTML 用户意图地图** 与 **可直接导入实测的 AI 监测题单**。
> **适合谁用**：企业负责人、品牌增长运营与 GEO 服务团队（又称“银洞察”，内部标识 `geo-intent-discovery`；严格区分公开搜索线索与生成核验探针，不虚构搜索量）。

![02 AI营销意图洞察专家头图，展示意图地图与题单](../../assets/skill-covers/02-brand-discover.png)

![AI营销意图洞察专家使用流程](assets/guide-workflow.png)

图中四步说明：提供资料，采集并保留来源，按客户决定归类，交付意图地图与监测题单。

## 首次安装到 WorkBuddy

对话安装与手动上传 ZIP 任选一种。

### 手动上传 ZIP

1. [下载新版 Skill ZIP · v1.0.5](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/dist/geo-intent-discovery-v1.0.5.zip)
2. 在 WorkBuddy 打开「专家·技能·连接器 → 技能 → 添加技能 → 上传技能」，选择刚下载的 ZIP。
3. 打开「已安装」，搜索 **02Brand Discover**。
4. 需要使用时，在对话框输入 `/`，选中 **02Brand Discover**。通过「更多操作 → 添加文件」附上任务资料，再按[安装后怎么用](#安装后怎么用)操作。

许可涵盖自有品牌内部使用。第三方商业交付或收费集成须按版权方条款另取授权。 [查看 02 许可](LICENSE)

### 首次安装提示词

复制下面整段到 WorkBuddy 对话框发送，将自动拉取已验证的原版稳定包（**v1.0.4**）并完成离线自检，安装后到「已安装」确认名称即可直接使用（与方式一二选一即可，无需重复安装）：

```text
帮我安装「AI营销意图洞察专家」，安装后名称为「02Brand Discover」。
完整安装包：https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/dist/geo-intent-discovery-v1.0.4.zip

下载并解压完整包，保留 SKILL.md 的 UTF-8 无 BOM 格式和包内展示字段，不要照网页重写。已有旧版时，先备份到 skills 扫描目录之外，再完整替换同一技能，避免重复启用。
运行离线安装自检：python3 -B scripts/check_installation.py。
安装后重新读取实际文件并核对列表：名称为「02Brand Discover」，说明为「AI营销意图洞察专家：整理客户会怎么问，输出意图地图和AI监测题单。」。不能观察到实际列表时，分别说明文件检查和注册状态。
最后用大白话说明要提供什么、能拿到什么，并给一条可复制的使用示例。本次只安装与引导。
```

## 你会得到什么

- **可离线打开的HTML意图报告**：五大类意图及具体问题，支持分类、品类筛选、搜索、复制监测问和下载清单。
- **AI搜索监测题单**：每行一道代表问题，用于后续测试豆包、DeepSeek、腾讯元宝和通义千问。
- **意图清单与解法手册**：每簇说明客户的决策任务、AI回答核对标准、需要的事实与内容方向。
- **结构化JSON数据包**：供后续内容制作或监测流程衔接。

五大类分别是：品类需求、品牌验证、竞品对比、交付使用与售后、行业认知与科普。它们是整理问题的角度，客户不必依次经历五个阶段。

<a name="第一次怎么用"></a>

## 安装后怎么用

已在「已安装」中确认此 Skill 后，在对话框输入 `/` 选中 **02Brand Discover**，附上所需资料，用自己的话说明任务即可。

必填两项是**品牌名、主营产品或服务的通用叫法**。官网或品牌资料、服务城市、常见竞品、客服与销售原问有就附上。全国线上业务不因总部所在地而只分析一个城市。

<details>
<summary>查看任务示例 · 整理意图地图和监测题单</summary>

```text
使用AI营销意图洞察专家。
品牌：【品牌名称，最好带公司全称】
主营业务：【买家常用的产品或服务叫法】
服务范围：【具体城市／全国线上／跨境】
官网或资料：【网址、文档或品牌介绍，有就发】
常见竞品：【可不填】
客户常问：【保留原问，每行一条；可不填】

请先确认主体与业务范围，再整理客户正在做哪些决定、分别怎样提问、需要什么事实才能回答，以及相应的监测题和内容方向。分开标注公开搜索线索、一方问题和你新增的核验题；缺少的品牌事实列为待补，不编造。输出HTML报告和可直接用于AI监测的题单。
```

</details>

也可以这样开场：

- 全国品牌：“分析【品牌】的【产品】用户意图，面向全国。结合官网【网址】，重点看选型、价格和品牌核验，先告诉我最值得补齐的事实。”
- 企业服务：“我们是【公司】，做【业务】，客户通常会比较【替代方案】。结合所附销售原问，整理采购方的决策意图、证据缺口和AI监测题。”
- 本地门店：“分析【城市】【品牌】的【服务】。区分当地同名主体，结合官网和咨询问题，整理选店、费用、体验及售后意图。”

把生成的 监测题单_可直接导入模型.txt 附给 03，也可每行粘贴一道题。请 03 保留原题和顺序，便于后续同题复测。 [跟做三题示例](https://github.com/haoyun8665/ai-brand-marketing-growth/tree/main/examples/first-project)

## Skill示例：星辰汇AI实际跑一遍

使用星辰汇智能科技（南京）有限公司的官网与公司手册服务结构，聚焦GEO优化服务、GEO培训，实际运行了采集、语义归类和渲染。没有导入客户聊天，也没有执行AI平台检测。

这次得到 **35个意图簇、274条公开采集线索、15条生成核验题、36条推荐监测问**。品牌核验题和零采集问题的同行对比基线分别标注，不当成搜索需求。

[![星辰汇AI实际报告总览，点击下载完整HTML](https://raw.githubusercontent.com/haoyun8665/ai-brand-marketing-growth/main/examples/starlink-intent-discovery/report-overview.png)](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/examples/starlink-intent-discovery/index.html)

**这张图怎么看：** 顶部先分清采集线索与生成题；中间五类卡片切换问题视角；右上“复制监测问（36）”用于下一环节实测。P0–P2是相对信号强度，热度不是搜索量。“品牌词线索较少”也不等于AI不认识公司。

![服务价格与完整预算簇的实际截图](https://raw.githubusercontent.com/haoyun8665/ai-brand-marketing-growth/main/examples/starlink-intent-discovery/report-price-detail.png)

**一个簇怎样变成行动：** “收费明细”等问法背后是计算完整预算。截图里的解法依次说明用户任务、AI回答核对标准、内容方向与所需事实：先取得现行分项报价，分清工具积分、服务费和渠道费，再做可复算的费用说明。“缺失”只表示本次输入尚未取得原件，不是断言企业没有材料。

[查看完整示例、生成核验题截图与逐图解读](https://github.com/haoyun8665/ai-brand-marketing-growth/tree/main/examples/starlink-intent-discovery) · [下载完整HTML](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/examples/starlink-intent-discovery/index.html) · [查看监测题单](https://github.com/haoyun8665/ai-brand-marketing-growth/blob/main/examples/starlink-intent-discovery/monitor-prompts.txt)

## 与第一个Skill怎样衔接

[AI营销价值场景专家](https://github.com/haoyun8665/ai-brand-marketing-growth/tree/main/skills/ai-marketing-value-scenario-expert)帮助你解释“客户在什么情况下付费、品牌凭什么进入比较”。本技能进一步整理“这些决定会怎样被提问、拿什么问题监测AI、回答还缺什么证据”。两项可以独立使用；已有场景分析时，把其中的购买任务、适用条件和客户疑问作为本次背景资料。

拿到意图报告后：先用代表问题测试AI现状，保留原问、日期、答案与信源；补齐品牌事实和关键承诺依据，再按决策簇制作内容，通常在2–4周后用同题复测并解释变化。

## 如何理解数据与结果

- 公开下拉是受种子词与引擎规则影响的搜索线索，不能等同于搜索量或逐个客户的实际提问。企业整理表也应与可用的原始记录区分。
- 基于资料新增的核验题是测试探针，必须单独标注，不计热度。P0–P2表示本次采集信号的相对强度，不能代替商业价值或履约风险排序。
- 官网与品牌资料是当事方表述；找到资料不等于已独立核实。现行价格、合同、资质和履约记录仍需核对。
- 本技能交付意图地图和监测题单。AI回答实测、内容发布以及咨询成交影响需要在后续环节验证。

<details>
<summary>手动安装、升级与自检</summary>

本页 ZIP 为 WorkBuddy 完整安装包。Codex 用户可使用仓库源码完整目录，展示字段由 `agents/openai.yaml` 提供。

用于手动管理时，将解压后的 `geo-intent-discovery` 完整目录放入当前Agent识别的skills目录。Codex用户级目录通常为 `~/.codex/skills/`；其他工具按自身环境安装并重新加载。

已有同一技能时，请按升级说明备份并完整替换。运行需要Python 3.9+。Skill内的采集、分析辅助与渲染脚本使用标准库，无需另装pip依赖。[SHA256SUMS](https://github.com/haoyun8665/ai-brand-marketing-growth/blob/main/dist/SHA256SUMS)用于核对下载包。

在技能目录运行安装自检：

```bash
python3 scripts/check_installation.py
```

自检只用临时合成数据，不联网，验证输入采集、全量信号分配、生成题不计热度、来源与四份文件渲染；结束后清理临时文件，不生成客户报告。它证明执行链路能运行，不证明意图判断、品牌事实或营销效果正确。

正式运行前可检查环境及下拉接口连通性：

```bash
python3 scripts/run_pipeline.py --check-env --check-network
```

网络不可用时可导入已有问题或回放公开搜索缓存；具体路径见 [SKILL.md](SKILL.md) 和离线采集说明。正式交付应完成Agent语义聚类，规则聚类仅作预览。

</details>

许可沿用 [LICENSE](LICENSE)：个人学习和企业对自有品牌的内部使用享有免费许可；第三方商业交付与转售须另行获得版权方授权。

安装显示异常或出现旧拼音名称时，按[统一安装与旧版修复说明](https://github.com/haoyun8665/ai-brand-marketing-growth/blob/main/guides/workbuddy-installation.md)处理。

---

[← 上一步：01 价值场景](../ai-marketing-value-scenario-expert/) · [🏠 返回八大专家总览](../../README.md) · [下一步：03 平台监测 →](../ai-marketing-platform-monitor-expert/)
