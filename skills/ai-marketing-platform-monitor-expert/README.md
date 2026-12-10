# AI营销平台监测专家

**安装后显示：Step 03 - AI营销平台监测专家**  
AI营销平台监测专家：采集四个AI平台的回答与引用，正式检测按积分结算。

把客户的问题交给豆包、DeepSeek、腾讯元宝和通义千问，保存各平台的完整回答与引用。正式检测按积分规则结算。

![使用流程](assets/guide-workflow.png)

## WorkBuddy：复制安装

```text
帮我安装「AI营销平台监测专家」，安装后名称为「Step 03 - AI营销平台监测专家」。
完整安装包：https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/dist/brandchecker-v0.1.13-series.1.zip

下载并解压完整包，保留 SKILL.md 的 UTF-8 无 BOM 格式和包内展示字段，不要照网页重写。已有旧版时，先备份到 skills 扫描目录之外，再完整替换同一技能，避免重复启用。
只核对完整文件、元数据与启动器语法，不初始化账号或发起采集。
安装后重新读取实际文件并核对列表：名称为「Step 03 - AI营销平台监测专家」，说明为「AI营销平台监测专家：采集四个AI平台的回答与引用，正式检测按积分结算。」。不能观察到实际列表时，分别说明文件检查和注册状态。
最后用大白话说明要提供什么、能拿到什么，并给一条可复制的使用示例。本次只安装与引导。
```

## 安装后这样开始

```text
帮我初始化 AI营销平台监测专家，先配置账号和采集浏览器。
```

初始化免扣点。采集前由官方采集器核对账号、浏览器、题目、平台与当次积分报价。安装验收只检查文件和元数据，不发起采集。

[官网下载页](https://brandcheck.starlinkgeo.cn/site/download.html) · [平台与积分说明](../../guides/ai-marketing-platform-monitor.md)

本包根据官方完整 Skill 改装安装展示字段；启动器、版本信任文件和采集契约保留原样。底层产品标识 `brandchecker` 保留，已有账号和浏览器配置可继续使用。官方源版本记录在 `agents/workbuddy.json`，本系列包版本独立标记。

<details><summary>手动安装与验收</summary>

下载 [完整安装包](../../dist/brandchecker-v0.1.13-series.1.zip)，将完整 `brandchecker` 目录导入 WorkBuddy。已有安装先备份到技能扫描目录之外，再替换。核对 [SHA256SUMS](../../dist/SHA256SUMS)。

安装后的标题和说明以本页顶部为准。Node.js 启动器可用 `node --check scripts/launcher.cjs` 做离线语法检查。正式账号初始化、采集器下载或采集等待对应任务指令。

</details>

安装显示异常或出现旧拼音名称时，按[统一安装与旧版修复说明](../../guides/workbuddy-installation.md)处理。
