[← 上一步：02 意图洞察](../geo-intent-discovery/) · [🏠 返回总览](../../README.md) · **当前：03 平台监测** · [下一步：04 声誉评估 →](../ai-marketing-reputation-evaluation-expert/)

# AI营销平台监测专家

**Skill · 03Brand Checker** ｜ 初始化免扣点 · 正式跨平台采集按积分结算

**首次使用**　[首次安装提示词](#首次安装提示词) · [手动上传 ZIP](#手动上传-zip)

> **一句话定位**：把客户的真实问题交给 **豆包、DeepSeek、腾讯元宝、通义千问** 四大平台实测，完整保存原始回答与逐次引用记录，供初监诊断与后续同题复测使用。
> **运行准备**：需 Node.js 18+、Chrome 或 Edge 浏览器及星辰汇统一账号；正式开跑前透明展示预计积分消耗，确认后才执行。

![03 AI营销平台监测专家头图，展示平台原答与引用](../../assets/skill-covers/03-brand-checker.png)

![使用流程](assets/guide-workflow.png)

## 首次安装到 WorkBuddy

对话安装与手动上传 ZIP 任选一种。

### 手动上传 ZIP

1. [下载新版 Skill ZIP · v0.1.13-series.3](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/dist/brandchecker-v0.1.13-series.3.zip)
2. 在 WorkBuddy 打开「专家·技能·连接器 → 技能 → 添加技能 → 上传技能」，选择刚下载的 ZIP。
3. 打开「已安装」，搜索 **03Brand Checker**。
4. 需要使用时，在对话框输入 `/`，选中 **03Brand Checker**。通过「更多操作 → 添加文件」附上任务资料，再按[安装后怎么用](#安装后怎么用)操作。

首次使用还需配置星辰汇账号与采集浏览器。具体步骤见[安装后怎么用](#安装后怎么用)。

### 首次安装提示词

复制下面整段到 WorkBuddy 对话框发送，将自动拉取已验证的原版稳定包（**v0.1.13-series.2**）并完成语法核对，安装后到「已安装」确认名称即可（与方式一二选一即可，无需重复安装）：

```text
帮我安装「AI营销平台监测专家」，安装后名称为「03Brand Checker」。
完整安装包：https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/dist/brandchecker-v0.1.13-series.2.zip

下载并解压完整包，保留 SKILL.md 的 UTF-8 无 BOM 格式和包内展示字段，不要照网页重写。已有旧版时，先备份到 skills 扫描目录之外，再完整替换同一技能，避免重复启用。
只核对完整文件、元数据与启动器语法，不初始化账号或发起采集。
安装后重新读取实际文件并核对列表：名称为「03Brand Checker」，说明为「AI营销平台监测专家：采集四个AI平台的回答与引用，正式检测按积分结算。」。不能观察到实际列表时，分别说明文件检查和注册状态。
最后用大白话说明要提供什么、能拿到什么，并给一条可复制的使用示例。本次只安装与引导。
```

<a name="第一次怎么用"></a>

## 安装后怎么用

已在「已安装」中确认此 Skill 后，在对话框输入 `/` 选中 **03Brand Checker**，先完成账号和采集浏览器初始化，再发题单。

准备 Node.js 18 或以上、Chrome 或 Edge、星辰汇统一账号。按提示完成采集浏览器配置，必要时在采集窗口登录目标平台。

初始化免扣检测积分。正式采集前核对题目、平台、报价和结果保存范围，确认后再开始。

<details>
<summary>查看初始化示例</summary>

```text
帮我初始化 AI营销平台监测专家，先配置账号和采集浏览器。
```

</details>

把 02 的 TXT 题单作为附件，写清这次测哪些平台。首轮保留完整原答、每次引用和任务回执，附给 04。计划做阶段复盘时，也请保留同题豆包的后续原答，和实际发布台账一起交给 06。跨平台 Excel 至少需要两个平台，单测豆包时保留 Markdown 和任务快照即可。 [跟做三题示例](https://github.com/haoyun8665/ai-brand-marketing-growth/tree/main/examples/first-project)

[BrandChecker 独立桌面端及官方原版入口](https://brandcheck.starlinkgeo.cn/site/download.html) · [平台与积分说明](https://github.com/haoyun8665/ai-brand-marketing-growth/blob/main/guides/ai-marketing-platform-monitor.md)

本仓库安装包使用官方采集器与账号规则。已有账号和浏览器配置可继续使用。包内记录了官方源版本和本仓库安装包版本。

<details><summary>手动安装与验收</summary>

已有安装可参考统一升级说明，先备份到技能扫描目录之外，再导入新 ZIP。用 [SHA256SUMS](https://github.com/haoyun8665/ai-brand-marketing-growth/blob/main/dist/SHA256SUMS) 核对包文件。

安装后的标题和说明以本页顶部为准。Node.js 启动器可用 `node --check scripts/launcher.cjs` 做离线语法检查。正式账号初始化、采集器下载或采集等待对应任务指令。

</details>

安装显示异常或出现旧拼音名称时，按[统一安装与旧版修复说明](https://github.com/haoyun8665/ai-brand-marketing-growth/blob/main/guides/workbuddy-installation.md)处理。

---

[← 上一步：02 意图洞察](../geo-intent-discovery/) · [🏠 返回八大专家总览](../../README.md) · [下一步：04 声誉评估 →](../ai-marketing-reputation-evaluation-expert/)
