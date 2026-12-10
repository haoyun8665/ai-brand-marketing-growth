# 视觉预设与品牌配置

15 个兼容预设共用业务内容和语义结构。主展示为八种不同设计方向：`editorial`、`signal`、`material`、`apple_glass`、`atelier`、`swiss_poster`、`architecture`、`color_pop`；用户可指定任意一种。其余七种保留兼容，不能将 15 个预设称为 15 套完整独立布局，也不能用换色代替企业设计。

## 选择预设

| 预设 | 可参考的行业 / 需求 | 视觉与构图倾向 |
|---|---|---|
| `apple_glass` | 明确要求苹果风格毛玻璃、现代产品 / 服务展示 | 银白、蓝紫与青背景光色；居中标题与服务窗体；真实背景模糊及透光层次 |
| `editorial` | 企业咨询、声誉运营、GEO | 纯白商务画布、清晰标题、大图与品牌行动色 |
| `quiet_luxury` | 精品服务、高端品牌 | 深底、暖金、克制衬线 |
| `institutional` | 律所、财税、金融 | 浅底、深蓝、规整层级 |
| `clinical` | 医疗、健康、专业服务 | 浅底、青绿、清晰温和 |
| `signal` | AI、软件、数据 | 黑橙对比、横向服务索引、直接的行动节奏 |
| `cultural` | 文化、文旅、内容机构 | 暖纸色、砖红、衬线标题 |
| `material` | 茶酒、食品、家居及消费品牌 | 森林绿、产品图片优先、具展示性的图文比例 |
| `spatial` | 企业软件、数字化服务 | 深蓝底、冷青与紫、无衬线 |
| `architectural` | 建筑、工程、制造 | 浅灰绿、深青、简明几何形状 |
| `organic` | 教育、健康、可持续生活 | 自然浅底、草木绿、柔和衬线 |
| `atelier` | 精品工作室、个人品牌、精致服务 | 暖白、细腻文字层级、安静留白与精品气质 |
| `swiss_poster` | 设计、文化、活动、鲜明品牌表达 | 瑞士字体海报、强字级、规整网格与鲜明版面重心 |
| `architecture` | 建筑设计、空间、室内与设计机构 | 建筑杂志、大幅空间图、编辑式图文节奏 |
| `color_pop` | 年轻消费、创意服务、活力品牌 | 明快拼色与块面、活力节奏和清楚的行动入口 |

已有品牌视觉规范时优先延续其颜色与气质，再根据受众、业务特点、真实素材和主行动选择接近的预设。没有足够线索时，企业类页面可从 `editorial` 起步。Agent 需要继续调整该企业的构图、字体、密度、图片与节奏；不能只按行业换一组颜色。脚本不会自动完成这些设计判断，也不需要为此新增输入接口。

`architecture` 是本版主展示的建筑杂志方向；`architectural` 是保留的旧工程几何预设，两个输入值不同。

苹果玻璃别名：`glassmorphism` / `liquid_glass` / `apple` → `apple_glass`。

旧值继续映射：`traditional` → `cultural`；`modern` / `minimalist` → `editorial`；`luxury` → `quiet_luxury`；`nature` → `organic`；`vibrant` / `tech` → `signal`。

资源实现分别位于 `assets/ui.css` 通用层、`assets/brand-variants.css` 的 `editorial` / `signal` / `material` 独立命名空间、`assets/apple-glass.css` 玻璃材质专用层、`assets/atelier-architecture.css` 的 `atelier` / `architecture` 独立命名空间，以及 `assets/poster-pop.css` 的 `swiss_poster` / `color_pop` 独立命名空间；`assets/ui.js` 提供交互。所需资源生成时按需内嵌到 HTML，企业定制保持相同职责边界。

## 配置优先级

1. `template` 优先于 `brand_style`；两者均未提供时使用 `editorial`。
2. 显式选择预设时，默认采用该预设配色。`theme_mode: "merge"` 或 `"override"` 才将 `theme` 中提供的颜色覆盖到预设上；未提供的字段仍来自预设。editorial 的 merge 只接收品牌与文字色，白底由预设提供；客户明确指定页面背景时用 override。
3. 两个预设字段均未提供、但有 `theme` 时，支持直接覆盖品牌色与文字色，走默认白底商务布局。
4. 用户明确要求品牌色时，Agent 应主动写入 `theme` 并设置 `theme_mode: "merge"`，不能让预设吞掉用户指定颜色。直接在历史 JSON 中保留的旧 `theme` 不等于用户重新指定了颜色。

只覆盖实际需要调整的字段，例如：

```json
{
  "template": "editorial",
  "theme_mode": "merge",
  "theme": {
    "primary_color": "#102C31",
    "accent_color": "#B58B42",
    "text_color": "#182126"
  }
}
```

`theme` 兼容颜色字段：`primary_color`、`secondary_color`、`accent_color`、`background_color`、`text_color` 和 `nav_bg`。颜色 token 接受 `#RGB` 或 `#RRGGBB`。生成器提供按钮前景与深浅表面色，自定义正文色未达到对比要求时会自动调整；仍须检查品牌覆盖后的实际渲染。`nav_bg` 字段兼容保留，不保证原 `rgba()` 值原样输出。普通预设采用与页面背景匹配的实底；`apple_glass` 可按其可读性规则使用受控玻璃，降级时恢复实底。

`font_style` 作为历史输入字段保留，但当前脚本不会据此加载自定义字体或应用完整字体配置。预设使用系统字体栈，中文标题在衬线和无衬线之间选择；需要品牌指定字体时应在生成结果中有针对性地修改并验证回退效果。

## 苹果风格毛玻璃

用户或品牌明确选择时，用 `{"template": "apple_glass"}`；它不是全行业默认风格。银白底与蓝紫 / 青背景光色为半透明层提供可以被模糊的实际背景，玻璃层使用 `backdrop-filter: blur(...)` 及兼容前缀。不要只将白卡片降低透明度就称为毛玻璃。

玻璃默认使用浅色材质，主 CTA 会使用显式品牌主题色；若自定义深色背景，需要人工调整表面、前景、边缘与背景光色并验收，不能保证直接覆盖所有 `theme` 字段就能成为合适的深色玻璃。

正文与关键操作保留足够不透明度，通过细边缘、高光、适量阴影和前后景距离区分层次，不把多层玻璃叠在正文上。按钮、Tabs 和焦点依然清楚可辨。无滤镜环境使用稳定的实色表面；`prefers-reduced-transparency: reduce` 下减少或移除透明及模糊，`prefers-reduced-motion` 下关闭非必要运动。三种模式都需检查首屏和服务内容。

## 品牌图片

```json
{
  "media": {
    "hero": {"src": "brand-hero.jpg", "alt": "品牌提供的办公接待区"},
    "services": [{"id": "service-id", "src": "service.jpg", "alt": "该服务的实际工作过程"}],
    "gallery": [{"src": "environment.jpg", "alt": "品牌提供的环境照片"}]
  }
}
```

`media.hero.src` 优先于旧字段 `hero_image_url`；`media.services[].id` 对应原服务 ID。填写与真实素材相符的 alt；本地相对路径以输出 HTML 所在目录解析，交付时一起复制图片。

WorkBuddy 兼容包不附带茶与建筑示例的大体积 AI 演示图，示例使用无图首屏。实际生成时仍按企业资料配置品牌图片和背景；AI 生成的概念图须明确标示为示意，不能冒充真实产品或已完成项目。

没有素材时保留文字和实际服务索引，不生成“真实诊所”“客户现场”等虚构照片描述。医疗和其他专业服务的图片不能借用历史示例来冒充本品牌。
