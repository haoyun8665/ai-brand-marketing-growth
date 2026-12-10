# 扩展字段与内容口径

团队、费用对比、资质、环境与 FAQ 支持由生成器直接呈现。以下示范保留旧版输入的兼容写法。

视觉配置统一见 [visual-presets.md](visual-presets.md)，交互规则见 [ui-optimization-rules.md](ui-optimization-rules.md)。不复制历史示例的全局 CSS、固定深青绿配色、远程字体及 Tab 脚本。

## 内容结构

基础生成器输出品牌首屏、痛点、服务、流程、优势、套餐、案例和联系方式；`media.gallery` 可生成图片画廊。用户需要时在适当位置添加下列模块，现有网站优化保留原有顺序。

| 扩展模块 | 建议呈现 | 内容前提 |
|---|---|---|
| 团队 | 照片、姓名、职务与简短履历 | 用户提供成员与真实资质 |
| 价格对比 | 有表头和说明的可横向滚动表格 | 有可核对的价格口径、来源与日期 |
| 资质 | 简明列表或网格 | 真实证书名称、机构及编号 |
| 环境画廊 | 有说明的品牌实拍图 | 有属于本品牌的图片 |
| 常见问题 | 分类标题与原生折叠问答 | 用户提供或可验证的答案 |

不用固定模块数、卡片数、问答数或成果数字填满页面；没有资料的模块可以省略。示例中的品牌、医生、编号和价格不属于新用户。

## 团队资料

历史字段 `team` 的结构如下。以下均为格式占位，使用时换成实际资料：

```json
{
  "team": [{
    "name": "成员姓名",
    "role": "职务",
    "role_en": "可选英文职务",
    "title": "已核实的专业职称",
    "photo_url": "team-member.jpg",
    "credentials": ["已核实的资质名称"],
    "experience": "实际履历与服务专长"
  }]
}
```

`years` 仍可记录实际从业年数，但没有资料时不填写。照片使用说明性 alt 和稳定尺寸；资质徽章是文本信息，不通过装饰暗示认证等级。

## 价格对比资料

```json
{
  "price_comparison": {
    "competitors": ["对比对象名称"],
    "rows": [{
      "item": "同口径服务项目",
      "values": ["本品牌实际价格", "对比对象已核实价格"],
      "highlight_ours": false,
      "badge": ""
    }]
  }
}
```

`values` 第一项为本品牌，其余按 `competitors` 顺序对应。记录来源、查询日期、是否为起步价及包含项目；资料缺少这些信息时不写“更便宜”“最优”等结论。

用 `table` / `caption` / `th` / `td` 表达比较关系，行列标题可识别。手机在局部容器内横向滚动，不让整个页面溢出；高亮同时有文本说明，避免只靠金色或“优”徽章表达结论。

## 资质与环境资料

```json
{
  "credentials": [{
    "icon": "id-card",
    "name": "证书名称",
    "issuer": "真实发证机构",
    "code": "真实证书编号"
  }],
  "clinic_gallery": [{
    "image_url": "brand-environment.jpg",
    "title": "真实环境名称",
    "subtitle": "图片实际内容说明",
    "layout": "tall"
  }]
}
```

`clinic_gallery` 是手工扩展格式，支持参考 `tall` / `wide` 排版；要直接使用脚本画廊，将实际图片转换成 `media.gallery` 的 `src` / `alt` 格式。未填写 media.gallery 时，生成器会读取 clinic_gallery 作为图库。

资质图标仅作辅助，名称与机构保持文字。未提供证书编号时省略，不编造；环境图不得套用其他品牌素材。

## FAQ 数据与原生交互

```json
{
  "faq": [{
    "category": "process",
    "category_name": "服务流程",
    "questions": [{
      "q": "如何预约服务？",
      "a": "使用品牌已提供并确认可用的预约方式。"
    }]
  }]
}
```

`category` 是分组标识，`category_name` 是分组标题，`questions` 内的 `q` / `a` 是问题与客观答案。问答数量由实际需求决定，不为达到固定数量生成空泛或未经核实的医疗、法律及效果承诺。

按分类标题排布，优先用原生 `details` / `summary`：

```html
<section class="section" id="faq" aria-labelledby="faq-title">
  <div class="container">
    <div class="section-title"><h2 id="faq-title">常见问题</h2></div>
    <h3>服务流程</h3>
    <details class="faq-item">
      <summary>如何预约服务？</summary>
      <p>这里填写本品牌已确认的预约方式。</p>
    </details>
  </div>
</section>
```

原生折叠支持键盘与关闭 JS 的环境，无需复制旧版 FAQ 分类 Tabs。沿用主题的表面、正文、边框和焦点色；扩展所需样式仅作用于新增类。

## 扩展后的核对

- 检查新增标题层级、导航锚点、图片 alt、键盘操作和手机表格；复用现有 UI，不新增整套全局覆盖样式。
- 逐项核对新增事实是否需要出现在 `llms.txt` 与 `schema.jsonld`。生成器会同步适用字段。手工调整页面后，核对三份输出的事实与上下文。
- 结构化数据遵循相应实体类型，只有真实符合语义的内容才写入；参考 [schema-examples.md](schema-examples.md) 和 [llms-template.md](llms-template.md)。
- 纯白商务版界面参考 [虚构咨询公司样站](../examples/showcase/consulting/index.html)。设计示例供查看版式，实际信息以当前客户资料为准。
