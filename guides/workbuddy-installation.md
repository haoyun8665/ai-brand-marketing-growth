[← 返回八大专家总览](../README.md) · [跟做三题同题示例](../examples/first-project/) · [完整工作流程和验收](workflow.md)

# WorkBuddy 安装与升级

每个 Skill 都有独立安装包，可按需单独安装，也可全部装齐串联使用。第一次使用 WorkBuddy 的同学，请先下载并安装桌面客户端：[前往 WorkBuddy 官网下载](https://www.workbuddy.cn/)。

| 角色 | Skill（点击进入下载页） | 第一次装好能做什么 | 运行与费用 |
| --- | --- | --- | --- |
| AI营销价值场景专家 | [01Brand Value](../skills/ai-marketing-value-scenario-expert/) | 梳理客户的购买场景，拿到品牌价值场景卡。 | 本地免费 |
| AI营销意图洞察专家 | [02Brand Discover](../skills/geo-intent-discovery/) | 整理客户怎么问，拿到意图地图和监测题单。 | 本地免费 |
| AI营销平台监测专家 | [03Brand Checker](../skills/ai-marketing-platform-monitor-expert/) | 实测选定平台的回答和引用。首次使用先做免扣点初始化。 | 初始化免费 · 实采按积分 |
| AI营销声誉评估专家 | [04Brand Assessment](../skills/ai-marketing-reputation-evaluation-expert/) | [下载 v2.1.0](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/dist/ai-marketing-reputation-evaluation-expert-v2.1.0.zip) · [安装或升级提示词](../skills/ai-marketing-reputation-evaluation-expert/README.md#安装提示词) · [初监报告提示词](../skills/ai-marketing-reputation-evaluation-expert/README.md#使用提示词) | 本地免费 |
| AI营销内容策划专家 | [05Brand Create](../skills/official-geo-article/) | 把一个客户问题写成供审核的官方号 GEO 稿件。 | 本地免费 |
| AI营销阶段监测专家 | [06Brand Tracker](../skills/ai-marketing-stage-monitor-expert/) | [下载 v1.2.1](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/dist/ai-marketing-stage-monitor-expert-v1.2.1.zip) · [安装或升级提示词](../skills/ai-marketing-stage-monitor-expert/README.md#workbuddy-install) · [本期周报提示词](../skills/ai-marketing-stage-monitor-expert/README.md#workbuddy-weekly) | 本地免费 |
| AI营销官网架构专家 | [07Brand Website](../skills/ai-marketing-website-architecture-expert/) | 把品牌资料做成可预览、可部署的官网文件和 AI 可读资料。 | 本地免费 |
| AI营销小程序架构专家 | [08Brand Miniapp](../skills/ai-marketing-miniapp-architecture-expert/) | 优先品牌真图与官网素材，制作白底鲜明、可点击的小程序 Demo；按需交付微信原生工程。 | 本地免费 |

## 第一次安装（两种方式任选其一）

### 方式一：下载 ZIP 直接上传（最稳妥 · 推荐新手）

1. 点击上表对应的 **Skill**，在详情页顶部点击「下载新版 Skill ZIP」（或「下载 Skill ZIP」）。
2. 在 WorkBuddy 客户端依次打开「**专家·技能·连接器 → 技能 → 添加技能 → 上传技能**」，选择刚下载的 ZIP。
3. 打开「**已安装**」，搜索上表对应的 Skill 名称（如 `01Brand Value`）确认启用。
4. 进入对话框输入 `/`，选中该 Skill；通过「更多操作 → 添加文件」附上品牌资料，复制详情页的「第一次怎么用」提示词发送即可。

### 方式二：复制提示词自动安装（免手动上传）

打开对应的 Skill 详情页，复制「安装 Skill 提示词」整段发到 WorkBuddy 对话框即可。提示词会自动拉取页面锁定的已验证安装包并跑完离线自检；安装后同样在「已安装」中确认名称即可使用（两种方式任选一种，无需重复操作）。

想试完整流程，可以用同一份三题题单从首轮诊断练到复测。 [跟做三题示例](../examples/first-project/) · [WorkBuddy 技能导入说明](https://cloud.tencent.com/document/product/1831/134432)

## 03 Brand Checker 首次使用

在 WorkBuddy 里选择 **03Brand Checker**，按技能页做账号和采集浏览器初始化。需要 Node.js 18 或以上、Chrome 或 Edge、星辰汇统一账号。正式采集前确认题单、平台和本次报价。独立桌面端和官方原版 Skill 从 BrandChecker 官网获取。 [03 平台、账号及积分说明](ai-marketing-platform-monitor.md)

## 升级已有技能

先备份同一技能的旧目录到技能扫描范围外，再导入新版 ZIP 或完整换包。安装后从「已安装」核对是否启用了正确的 Skill。升级时保留旧报告、账号授权和采集浏览器配置。

原有的 `1-chang-jing-dong-cha-zhuan-jia-skill`、`geo-intent-discovery`、`brandchecker`、`brand-miniapp-demo` 等名称可用于识别旧安装或内部标识。已有同一个 Skill 时，按上面的方法升级。

<details>
<summary>安装异常怎么排查</summary>

显示异常时先核对解压后的完整目录、`SKILL.md` 和包内资源，再按客户端方式刷新技能列表。

用户级或项目级手动安装时，放入的是包含 `SKILL.md` 的完整技能目录。WorkBuddy 包中的 `display_name` 和 `description_zh` 用于展示。Codex 的展示字段来自 `agents/openai.yaml`。旧目录曾带 UTF-8 BOM 时，可重新下载完整 ZIP 修复。

可用包清单和 SHA256 核对下载文件。各 Skill 页列有针对该包的离线检查。 [安装包清单](../dist/workbuddy-packages.json) · [SHA256 校验清单](../dist/SHA256SUMS) · [WorkBuddy 开放平台字段说明](https://open.workbuddy.cn/docs/skill)

</details>

