# WorkBuddy 安装与升级

在 WorkBuddy 技能列表中，按 `01Brand Value` 到 `07Brand Website` 的系列名称查找。每项附有中文用途说明。

| 中文名称 | 系列名称 | 用途 |
| --- | --- | --- |
| AI营销价值场景专家 | 01Brand Value | 找准客户为什么买，输出品牌价值场景卡。 |
| AI营销意图洞察专家 | 02Brand Discover | 整理客户会怎么问，输出意图地图和AI监测题单。 |
| AI营销平台监测专家 | 03Brand Checker | 采集四个AI平台的回答与引用，正式检测按积分结算。 |
| AI营销声誉评估专家 | 04Brand Assessment | 分析品牌在AI里的可见度、推荐与认知缺口，输出初监报告。 |
| AI营销内容策划专家 | 05Brand Create | 把客户问题和品牌证据，写成可发布的GEO文章。 |
| AI营销阶段监测专家 | 06Brand Tracker | 核对内容台账与AI引用，评估阶段成果和下一步动作。 |
| AI营销官网架构专家 | 07Brand Website | 把品牌资料做成响应式官网，交付网页与AI可读资料。 |

## 新安装

1. 打开对应技能页，复制“WorkBuddy 安装提示词”，或下载该页链接的最新完整 ZIP。
2. 导入整个包，保留 SKILL.md、scripts、references、assets 和 agents，不要把 GitHub 网页或 README 当成技能入口。
3. 安装后在 WorkBuddy 的“专家·技能·连接器 → 技能 → 已安装”检查名称和中文说明，再按该技能页运行离线检查。只通过文件检查时，不能说已经在界面注册成功。

## 已安装的旧版本

先把同一技能的旧目录备份到 **skills 扫描目录之外**，再完整替换。不要把 -old、-backup 或备份子目录继续放在 skills 中；不要删除历史报告、账号授权或采集浏览器配置。重新打开技能列表；缓存未更新时按当前客户端提供的重新加载方式操作。

第一项曾用过 `1-chang-jing-dong-cha-zhuan-jia-skill` 和带 `-old` 的目录。第二项的内部标识是 `geo-intent-discovery`。第三项沿用 `brandchecker` 的底层账号与采集器。它们都是同一能力的旧名或内部标识，不应重复启用。

## 给已安装用户的修复提示词

```text
请按这个仓库各技能页的最新完整安装包，修复我已安装的 AI品牌营销增长系列技能：
https://github.com/haoyun8665/ai-brand-marketing-growth

只升级我已经安装的项，保留账号、采集浏览器和历史报告。先把旧技能目录备份到 skills 扫描目录之外，再完整替换。不要按网页重写 SKILL.md，不要把备份作为另一个技能安装。

完成后逐项重新读取已安装文件，核对系列名称、编号与中文说明，并检查 WorkBuddy 的实际列表。只完成文件验证时如实说明；本次不发起客户分析或积分采集。
```

## 安装包为什么与源码不同

内部标识是工具识别和升级用的，展示名是给人看的。修改 ZIP 文件名或 README 标题不会自动修正安装列表。

仓库的标准 SKILL.md 保留兼容的内部标识，使用简短中文 description；Codex 展示名由 agents/openai.yaml 提供。WorkBuddy 完整包在同一份源码上补入其原生 display_name、displayName 和中文 description_zh 字段。对应配置保存在 agents/workbuddy.json，使用 scripts/build_workbuddy_packages.py 可离线重建，不依赖安装时临时改写。

WorkBuddy ZIP 使用 UTF-8 无 BOM 格式。旧版第一项曾带 BOM，可能令读取器无法识别开头的 YAML 标记，把整段元数据当作说明显示。新版源文件与安装包均检查这一点。

第 03 项的本系列包只调整展示字段与说明，保留官方启动器、版本信任文件和采集契约；官网原包仍可能显示其底层产品名，使用本仓库链接的系列包才能获得统一名称。官网桌面程序入口仍保留在对应技能页。

字段依据：[WorkBuddy 官方技能说明](https://open.workbuddy.cn/docs/skill)。新版完整包已逐个解压核对系列名称。不同客户端版本的实际显示，以导入后的技能列表为准。

