# 品牌数据输入格式规范

## 目录
- [概述](#概述)
- [完整格式定义](#完整格式定义)
- [字段说明](#字段说明)
- [视觉风格配置](#视觉风格配置)
- [示例](#示例)
- [验证规则](#验证规则)

## 概述

本 Skill 接受 JSON 格式的品牌数据输入，用于生成单页营销网站。业务字段保持兼容；视觉配置提供 15 个兼容预设及旧值映射，详见 [visual-presets.md](visual-presets.md)。Agent 根据企业资料决定视觉方向，脚本按配置生成页面。comparison 布局与团队、费用、资质、FAQ 的详细字段见 [客户官网制作参考](customer-site.md)。pain_points 缺资料时可省略。联系方式需要实际可用的 contact.phone 或 contact.url。

## 完整格式定义

```json
{
  "brand": {
    "name": "品牌名称",
    "slogan": "一句话标语",
    "slogan_subtitle": "副标题（英文或补充说明）",
    "description": "品牌核心描述",
    "stats": [
      {
        "number": "58%-200%",
        "label": "基础业绩增长"
      },
      {
        "number": "300+",
        "label": "已服务企业"
      }
    ]
  },
  "brand_style": "traditional",
  "hero_image_url": "https://example.com/hero-bg.jpg",
  "theme": {
    "primary_color": "#D4AF37",
    "secondary_color": "#8B7355",
    "accent_color": "#D4AF37",
    "background_color": "#FFFFFF",
    "text_color": "#333333",
    "nav_bg": "rgba(255, 255, 255, 0.98)"
  },
  "font_style": {
    "slogan_font": "Ma Shan Zheng, cursive",
    "body_font": "Noto Sans SC, sans-serif"
  },
  "pain_points": [
    {
      "icon": "user-slash",
      "title": "痛点标题",
      "description": "痛点描述内容"
    }
  ],
  "services": [
    {
      "id": "service1",
      "title": "服务名称",
      "description": "服务详细描述",
      "features": [
        "特性或功能1",
        "特性或功能2",
        "特性或功能3"
      ],
      "icon": "cogs"
    }
  ],
  "solution_steps": [
    {
      "number": "01",
      "title": "步骤标题",
      "description": "步骤详细描述"
    }
  ],
  "advantages": [
    {
      "icon": "cogs",
      "title": "优势标题",
      "description": "优势详细描述"
    }
  ],
  "packages": [
    {
      "name": "套餐名称",
      "description": "套餐描述",
      "features": [
        "包含内容1",
        "包含内容2",
        "包含内容3"
      ],
      "featured": false
    }
  ],
  "cases": [
    {
      "title": "案例标题",
      "tag": "标签（如：标准版）",
      "pain_point": "客户核心痛点描述",
      "solution": "解决方案描述",
      "result": "量化结果描述"
    }
  ],
  "contact": {
    "phone": "联系电话",
    "address": "公司地址",
    "company": "公司全称",
    "working_hours": "工作时间"
  }
}
```

## 字段说明

### brand（品牌信息）

| 字段 | 类型 | 必需 | 说明 |
|---|---|---|---|
| name | string | 是 | 品牌名称，显示在导航栏和页脚 |
| slogan | string | 是 | 一句话标语，显示在 Hero 区域顶部 |
| slogan_subtitle | string | 否 | 副标题，如英文标语或补充说明 |
| description | string | 是 | 品牌核心描述，显示在 Hero 区域 |
| stats | array | 否 | 核心数据展示，每个元素包含 number 和 label |

### template / brand_style（视觉预设）

选择优先级为 `template` > `brand_style` > `editorial`。支持 `apple_glass`、`editorial`、`quiet_luxury`、`institutional`、`clinical`、`signal`、`cultural`、`material`、`spatial`、`architectural`、`organic`、`atelier`、`swiss_poster`、`architecture`、`color_pop`。

主预览为 `editorial`、`signal`、`material`、`apple_glass`、`atelier`、`swiss_poster`、`architecture`、`color_pop` 八种，用户可明确指定任意一种；其余七种保留兼容。注意 `architecture` 是建筑杂志新方向，`architectural` 是旧工程几何预设。

旧值映射保持兼容：

| 旧值 | 对应预设 |
|---|---|
| traditional | cultural |
| modern / minimalist | editorial |
| luxury | quiet_luxury |
| nature | organic |
| vibrant / tech | signal |
| glassmorphism / liquid_glass / apple | apple_glass |

预设共用业务内容结构，可改变首屏构图、服务呈现、图片比例、材质和调色；企业定制设计在生成后有针对性地调整。完整说明见 [visual-presets.md](visual-presets.md)。

### hero_image_url（旧版 Hero 图片）

可选图片地址，兼容原输入。`media.hero.src` 存在时优先使用后者；本地相对路径以输出 HTML 所在目录解析。没有图片时使用实际服务信息承接首屏，不默认补入其他品牌场景或渐变占位图。

### media（品牌图片资产）

```json
{
  "media": {
    "hero": {"src": "brand-hero.jpg", "alt": "与实际图片一致的描述"},
    "services": [{"id": "service-id", "src": "service.jpg", "alt": "与实际图片一致的描述"}],
    "gallery": [{"src": "environment.jpg", "alt": "与实际图片一致的描述"}]
  }
}
```

图片使用品牌实际素材，`services[].id` 对应服务 ID，Hero 保留其 alt。没有素材时保留文字与实际服务索引；不将其他品牌环境或未经确认的患者案例当成该企业事实。本地图片交付时应与 HTML 一起复制。

### theme / theme_mode（主题配色）

显式指定 `template` 或 `brand_style` 时，默认使用预设配色；设置 `theme_mode` 为 `merge` 或 `override` 才会用 `theme` 的指定字段覆盖预设。未指定任何预设但有 `theme` 时，保留旧输入直接应用颜色的兼容行为。

| theme_mode | 行为 |
|---|---|
| preset 或省略 | 已选择预设时采用其颜色 |
| merge / override | 覆盖 `theme` 中提供的颜色字段，未提供的字段仍用预设；两者对颜色字段等价 |

用户明确给出品牌色时，Agent 应同时设置 `theme_mode: "merge"`，不能让选用的预设覆盖用户意图。

| theme 字段 | 用途 |
|---|---|
| primary_color | 品牌主色 |
| secondary_color | 辅助色 |
| accent_color | 强调色 |
| background_color | 页面背景 |
| text_color | 正文色 |
| nav_bg | 导航背景 |

颜色 token 接受 `#RGB` / `#RRGGBB`；未提供字段由所选预设决定，无统一金色默认值。生成器提供按钮前景与深浅表面色，自定义正文色未达到对比要求时会自动调整。`nav_bg` 兼容保留，不保证原 `rgba()` 原样输出；普通预设导航按背景色生成实底，`apple_glass` 可使用受控玻璃并提供实底降级。仍需检查实际渲染。

### font_style（历史字体字段）

兼容保留 `slogan_font` 和 `body_font`，当前脚本不会据此自动加载或应用自定义字体。界面使用预设的系统字体栈；需要品牌指定字体时，在生成结果中有针对性地修改并检查回退排版。


### pain_points（痛点分析）

数组类型，建议 6-9 个痛点。

| 字段 | 类型 | 必需 | 说明 |
|---|---|---|---|
| icon | string | 否 | Font Awesome 图标名称 |
| title | string | 是 | 痛点标题，简洁有力 |
| description | string | 是 | 痛点详细描述 |

### services（核心服务）

数组类型，建议 3-5 个服务。

| 字段 | 类型 | 必需 | 说明 |
|---|---|---|---|
| id | string | 是 | 服务唯一标识（英文） |
| title | string | 是 | 服务名称 |
| description | string | 是 | 服务详细描述 |
| features | array | 否 | 服务特性列表 |
| icon | string | 否 | Font Awesome 图标名称 |

### solution_steps（解决方案步骤）

数组类型，建议 3-4 个步骤。

| 字段 | 类型 | 必需 | 说明 |
|---|---|---|---|
| number | string | 是 | 步骤编号（如 "01"） |
| title | string | 是 | 步骤标题 |
| description | string | 是 | 步骤详细描述 |

### advantages（核心优势）

数组类型，建议 3-6 个优势。

| 字段 | 类型 | 必需 | 说明 |
|---|---|---|---|
| icon | string | 否 | Font Awesome 图标名称 |
| title | string | 是 | 优势标题 |
| description | string | 是 | 优势详细描述 |

### packages（服务套餐）

数组类型，建议 3 个套餐。

| 字段 | 类型 | 必需 | 说明 |
|---|---|---|---|
| name | string | 是 | 套餐名称 |
| description | string | 是 | 套餐描述 |
| features | array | 是 | 包含内容列表 |
| featured | boolean | 否 | 是否为推荐套餐 |

### cases（成功案例）

数组类型，建议 1-3 个案例。

| 字段 | 类型 | 必需 | 说明 |
|---|---|---|---|
| title | string | 是 | 案例标题 |
| tag | string | 否 | 标签 |
| pain_point | string | 是 | 客户核心痛点 |
| solution | string | 是 | 解决方案描述 |
| result | string | 是 | 量化结果描述 |

### contact（联系方式）

| 字段 | 类型 | 必需 | 说明 |
|---|---|---|---|
| phone | string | 二选一 | 联系电话 |
| address | string | 否 | 公司地址 |
| company | string | 是 | 公司全称 |
| working_hours | string | 否 | 工作时间 |

### decorative_elements（历史装饰字段）

历史输入可保留此对象，当前脚本不按它自动生成玻璃、渐变文字、光晕或弹跳效果。明确要求苹果毛玻璃时选择 `template: "apple_glass"`，不依赖 `decorative_elements` 开关。不要向用户承诺这些字段已被应用。界面统一使用 [ui-optimization-rules.md](ui-optimization-rules.md) 中的排版、对比度及交互规则，品牌明确需要的效果可在结果中有针对性地实现。

## 视觉风格配置

根据企业资料选预设作为起点，而不是由行业名强制决定颜色。只需预设时：

```json
{"template": "editorial"}
```

已有明确品牌色时，在完整输入中加入：

```json
{
  "template": "editorial",
  "theme_mode": "merge",
  "theme": {
    "primary_color": "#102C31",
    "accent_color": "#B58B42"
  }
}
```

苹果毛玻璃可使用 `{"template": "apple_glass"}`，也接受 `glassmorphism`、`liquid_glass`、`apple` 别名。玻璃层需真实模糊与可读性降级，规则见 [ui-optimization-rules.md](ui-optimization-rules.md)。

这些是配置片段，不是完整品牌输入。旧 `brand_style` 值可继续使用，但不会再自动恢复原版书法、霓虹或玻璃效果；15 个兼容预设与兼容规则以 [visual-presets.md](visual-presets.md) 为准。

## 示例

以下是历史输入格式示例，其中企业信息和数字不能直接作为新品牌事实或最新资料使用。`traditional` 现映射到 `cultural`；若确需使用示例中提供的颜色，应同时设置 `theme_mode: "merge"`。

### 历史格式兼容示例

```json
{
  "brand": {
    "name": "亚朵集团",
    "slogan": "中国体验 亚朵见",
    "slogan_subtitle": "Life is ATOUR",
    "description": "亚朵集团是中国领先的生活方式品牌集团，专注于提供高品质的住宿体验和文化生活服务。",
    "stats": [
      {"number": "1000+", "label": "全国门店"},
      {"number": "5000万+", "label": "会员数量"},
      {"number": "100+", "label": "覆盖城市"}
    ]
  },
  "brand_style": "traditional",
  "hero_image_url": "https://example.com/mountain-bg.jpg",
  "theme": {
    "primary_color": "#D4AF37",
    "secondary_color": "#8B7355",
    "accent_color": "#D4AF37",
    "background_color": "#F5F5F0"
  },
  "pain_points": [
    {"icon": "user-slash", "title": "缺顾客", "description": "获取新客难，老客户流失严重"},
    {"icon": "chart-line-down", "title": "缺业绩", "description": "门店自营基础业绩严重不足"}
  ],
  "services": [
    {
      "id": "hotel",
      "title": "高品质住宿",
      "description": "提供舒适、温馨的住宿体验",
      "features": ["智能客房", "24h服务", "文化体验"],
      "icon": "bed"
    }
  ],
  "solution_steps": [
    {"number": "01", "title": "深度调研", "description": "了解客户需求和市场趋势"},
    {"number": "02", "title": "方案设计", "description": "制定个性化解决方案"},
    {"number": "03", "title": "落地执行", "description": "专业团队全程跟进"}
  ],
  "advantages": [
    {"icon": "star", "title": "文化底蕴", "description": "东方美学与现代设计融合"},
    {"icon": "heart", "title": "人文关怀", "description": "有温度的服务体验"}
  ],
  "packages": [
    {
      "name": "基础版",
      "description": "适合初次体验的门店",
      "features": ["标准服务", "基础支持"],
      "featured": false
    },
    {
      "name": "尊享版",
      "description": "全方位的高品质服务",
      "features": ["尊贵服务", "专属顾问", "文化体验"],
      "featured": true
    }
  ],
  "cases": [
    {
      "title": "某连锁酒店品牌升级案例",
      "tag": "尊享版",
      "pain_point": "客户满意度低，品牌形象不突出",
      "solution": "引入新中式设计理念，提升服务品质",
      "result": "3个月内，客户满意度提升60%，品牌影响力显著提升"
    }
  ],
  "contact": {
    "phone": "400-800-8888",
    "address": "上海市静安区",
    "company": "亚朵集团",
    "working_hours": "24小时服务"
  }
}
```

## 验证规则

- 所有必需字段必须存在且非空
- brand_style 必须是 traditional、modern 或 tech 之一
- 颜色值必须是有效的十六进制格式（如 #D4AF37）
- hero_image_url 必须是有效的 HTTPS 链接
- 数组类型的字段至少包含一个元素
