[← 返回八大专家总览](../README.md) · [跟做三题同题示例](../examples/first-project/) · [完整工作流程和验收](workflow.md)

# WorkBuddy 安装与升级

这套系统有 8 个工作环节、10 个可独立安装的 Skill。先选要做的任务，只安装这一项即可开始。第一次使用，请先下载并安装桌面客户端。[前往 WorkBuddy 官网下载](https://www.workbuddy.cn/)

| 角色 | Skill（点击进入下载页） | 第一次装好能做什么 | 运行与费用 |
| --- | --- | --- | --- |
| AI营销价值场景专家 | [01Brand Value](../skills/ai-marketing-value-scenario-expert/) | 梳理客户的购买场景，拿到品牌价值场景卡。 | 本地免费 |
| AI营销意图洞察专家 | [02Brand Discover](../skills/geo-intent-discovery/) | 整理客户怎么问，拿到意图地图和监测题单。 | 本地免费 |
| AI营销平台监测专家 | [03Brand Checker](../skills/ai-marketing-platform-monitor-expert/) | 实测选定平台的回答和引用。首次使用先做免扣点初始化。 | 初始化免费 · 实采按积分 |
| AI营销声誉评估专家 | [04Brand Assessment](../skills/ai-marketing-reputation-evaluation-expert/) | 用首次监测原答生成品牌声誉初监报告。 | 本地免费 |
| AI营销内容策划专家 | [05Brand Create](05-brand-create.md) | 按文章、图集与口播、三平台内容选一款单独安装。 | 本地免费 |
| AI营销阶段监测专家 | [06Brand Tracker](../skills/ai-marketing-stage-monitor-expert/) | 用本期采集表、固定题库和发布台账生成周报。 | 本地免费 |
| AI营销官网架构专家 | [07Brand Website](../skills/ai-marketing-website-architecture-expert/) | 把品牌资料做成可预览、可部署的官网文件和 AI 可读资料。 | 本地免费 |
| AI营销小程序架构专家 | [08Brand Miniapp](../skills/ai-marketing-miniapp-architecture-expert/) | 优先品牌真图与官网素材，制作白底鲜明、可点击的小程序 Demo；按需交付微信原生工程。 | 本地免费 |

## 第一次安装（两种方式任选其一）

### 方式一：下载 ZIP 直接上传（最稳妥 · 推荐新手）

1. 点击上表对应的 **Skill**，在详情页的首次安装区下载 ZIP。选择 05 时，先打开对应子技能的安装区。
2. 在 WorkBuddy 客户端依次打开「**专家·技能·连接器 → 技能 → 添加技能 → 上传技能**」，选择刚下载的 ZIP。
3. 打开「**已安装**」，搜索上表对应的 Skill 名称（如 `01Brand Value`）确认启用。
4. 进入对话框输入 `/`，选中该 Skill；通过「更多操作 → 添加文件」附上所需资料，用自己的话说明任务。需要参考时，展开详情页「安装后怎么用」里的示例。

### 方式二：复制首次安装提示词

打开对应的 Skill 详情页，把「首次安装提示词」整段发到 WorkBuddy 对话框。按该 Skill 的说明完成安装和检查后，到「已安装」确认名称。如果对话无法下载或导入，就按方式一手动上传 ZIP。

#### 两种入口的版本怎么选

01、02、03、07 的首次安装提示词锁定各自页面标注的稳定版本，手动 ZIP 提供该页列出的更新版本。按你的需要选一种，导入后在「已安装」核对显示名及实际版本。

[用三题模拟资料练复测](../examples/first-project/) · [WorkBuddy 技能导入说明](https://cloud.tencent.com/document/product/1831/134432)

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

