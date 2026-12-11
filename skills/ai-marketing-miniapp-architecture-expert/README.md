[← 上一步：07 官网架构](../ai-marketing-website-architecture-expert/) · [🏠 返回八大专家总览](../../README.md) · **当前：08 小程序架构**

# AI营销小程序架构专家

**Skill · 08Brand Miniapp** ｜ 本地免费运行

> **一句话定位**：把品牌资料、视觉参考与核心用户任务做成**有审美辨识度、可顺手点击交互的小程序 Demo**（含离线自包含 HTML 与源码素材），并支持按需继续交付微信原生 `WXML / WXSS / JS` 工程与真实后台代码。
> **适合谁用**：需要将企业展示延伸到服务预约、选型试算、商品选购、项目咨询等手机端交互体验的企业负责人、品牌团队与服务团队。

![从品牌资料到小程序 Demo 的四步流程](assets/guide-workflow.png)

## 安装到 WorkBuddy（两种方式任选其一）

### 方式一：下载 ZIP 直接上传（推荐新手 · 30 秒搞定）

1. [下载 Skill ZIP · v1.0.1](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/dist/ai-marketing-miniapp-architecture-expert-v1.0.1.zip)
2. 在 WorkBuddy 打开「专家·技能·连接器 → 技能 → 添加技能 → 上传技能」，选择刚下载的 ZIP。
3. 打开「已安装」，搜索 **08Brand Miniapp**。
4. 需要使用时，在对话框输入 `/`，选中 **08Brand Miniapp**。通过「更多操作 → 添加文件」附上品牌资料和视觉参考，再按「[第一次怎么用](#第一次怎么用)」操作。

### 方式二：复制提示词自动安装（免手动传包）

复制下面整段到 WorkBuddy 对话框发送，将自动拉取完整 **v1.0.1** 安装包并完成离线自检，安装后到「已安装」确认名称即可直接使用（与方式一二选一即可，无需重复安装）：

~~~text
帮我安装「AI营销小程序架构专家」，安装后名称为「08Brand Miniapp」。
完整安装包：https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/dist/ai-marketing-miniapp-architecture-expert-v1.0.1.zip

下载并解压完整包，保留 SKILL.md 的 UTF-8 无 BOM 格式和包内展示字段，不要照网页重写。已有旧版时，先备份到 skills 扫描目录之外，再完整替换同一技能，避免重复启用。
运行离线安装自检：python3 -B scripts/check_install.py。
安装后重新读取实际文件并核对列表：名称为「08Brand Miniapp」，说明为「AI营销小程序架构专家：把品牌资料做成有辨识度、可交互的小程序 Demo，按需交付微信原生工程。」。不能观察到实际列表时，分别说明文件检查和注册状态。
最后用大白话说明要提供什么、能拿到什么，并给一条可复制的使用示例。本次只安装与引导，不制作 Demo、不启动服务器、不部署后台。
~~~

审美是核心。图片、中文字体、色彩、图标、组件和动效需形成一致的语言，核对页与结果页也要保持品质。用户指定保真还原时按参考执行；只借鉴气质时再重新组织。不同品牌有各自的视觉方向，不预设所有行业都套同一种首页和配色。

## 你会得到什么

按本次目标选择交付形态：

- **先看交互**：手机优先的可点击浏览器 Demo、可维护源码与素材；可行时提供自包含离线 HTML，避免只有临时 localhost 地址。
- **导入微信开发者工具**：按需提供真正的 WXML / WXSS / JS 原生工程、集中配置和部署说明。浏览器 Demo 与原生工程分别验收。
- **真实需求收集或预约后台**：仅在用户要求时增加服务端、身份与权限校验；环境未绑定时明确待部署部分，模拟成功不会写成真实送达。
- **实际检查记录**：手机和桌面渲染、素材加载、中文断行、关键交互、返回保留与输入校验。脚本通过不等于审美通过。

微信后台不能直接上传 HTML 或随意挂一个 ZIP；实际上传需符合微信开发工具与账号流程。尚未提供 AppID 或云环境时先完成可审阅代码，不编造 ID，也不索取不必要的 AppSecret。

## 第一次怎么用

提供品牌、行业、目标用户、最重要的操作和现有资料。正式 Logo、实拍图、产品或服务说明、已有页面与喜欢的参考可以一并附上；参考请说明希望保真还原，还是只借鉴气质。

~~~text
使用AI营销小程序架构专家，根据我发的资料制作小程序 Demo。
品牌与行业：【品牌名称、主营业务】
目标用户：【谁会使用】
最重要的操作：【例如选服务后预约，或看项目后提交需求】
现有资料：【公司介绍、产品手册、正式 Logo、实拍图或旧版本】
视觉参考：【附图或链接，并说明需要还原的特征】
交付方式：【先看交互 / 微信原生工程 / 真实需求收集后台】

请把审美和元素一致性作为核心，先复用现有资料，只问影响制作的关键缺项。围绕品牌和用户任务确定首屏与主流程，实测手机显示、返回保留、校验和结果反馈，交付能持续打开的文件，并说明真实依赖。
~~~

缺失价格、资质、客户评价和真实图片不自行补造。演示预约、模拟订单与真实业务清楚区分，生成图片不能冒充已落地案例。

## Skill 示例

两份虚构品牌展示不同的信息结构与操作路径，均使用原创示意插画，不代表真实场所、花材或供货。

| 民宿预约 | 花店下单 |
| --- | --- |
| [![栖雾山居手机首屏](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/examples/miniapp-architecture-example/stay-home.jpg)](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/examples/miniapp-architecture-example/stay.html) | [![枝间花房手机首屏](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/examples/miniapp-architecture-example/flower-home.jpg)](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/examples/miniapp-architecture-example/flower.html) |
| 目的地画面 → 日期 → 房型 → 模拟预约 | 花束比较 → 数量 → 卡片 → 配送 → 模拟订单 |

点击截图下载 HTML，用普通浏览器打开即可体验。[示例说明与实测范围](https://github.com/haoyun8665/ai-brand-marketing-growth/tree/main/examples/miniapp-architecture-example/)

<details>
<summary>手动安装、升级与自检</summary>

本页 ZIP 为 WorkBuddy 完整安装包，包含独立资源和原生展示字段。Codex 用户可将仓库源码中的完整 `ai-marketing-miniapp-architecture-expert` 目录放入 `~/.codex/skills/`，展示字段来自 `agents/openai.yaml`。

原型曾用内部标识 `brand-miniapp-demo`；同一工具中已有该技能时，先备份到扫描目录之外再替换，避免重复启用。[SHA256 校验清单](https://github.com/haoyun8665/ai-brand-marketing-growth/blob/main/dist/SHA256SUMS)可核对下载文件。

在技能目录运行：

~~~bash
python3 -B scripts/check_install.py
~~~

这是只读文件、引用与语法检查，不生成 Demo、不代表宿主已注册，也不等于微信完整编译、真机、云权限或审核通过。辅助脚本维护时可另运行 `python3 -B scripts/test_helpers.py`。

</details>

显示异常或安装出现旧名时，参照[统一安装与旧版修复说明](https://github.com/haoyun8665/ai-brand-marketing-growth/blob/main/guides/workbuddy-installation.md)。

---

[← 上一步：07 官网架构](../ai-marketing-website-architecture-expert/) · [🏠 返回八大专家总览](../../README.md)
