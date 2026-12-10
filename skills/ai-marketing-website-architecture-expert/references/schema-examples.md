# Schema.org JSON-LD 代码示例

## 目录
- [Schema.org 简介](#schemaorg-简介)
- [Organization 类型](#organization-类型)
- [Product 类型](#product-类型)
- [Service 类型](#service-类型)
- [LocalBusiness 类型](#localbusiness-类型)
- [嵌入方法](#嵌入方法)

## Schema.org 简介

Schema.org 是一个结构化数据词汇表，用于帮助搜索引擎理解网页内容。JSON-LD 是推荐的格式。

### 基本结构

```json
{
  "@context": "https://schema.org",
  "@type": "Organization",
  "name": "企业名称",
  "url": "https://www.example.com"
}
```

## Organization 类型

适用于企业、公司、非营利组织等。

### 完整示例

```json
{
  "@context": "https://schema.org",
  "@type": "Organization",
  "name": "云帆科技有限公司",
  "url": "https://www.yunfan-tech.com",
  "logo": "https://www.yunfan-tech.com/logo.png",
  "description": "为中小企业提供AI驱动的客户关系管理软件解决方案",
  "foundingDate": "2018-01-15",
  "legalName": "云帆科技有限公司",
  "contactPoint": {
    "@type": "ContactPoint",
    "telephone": "+86-400-123-4567",
    "contactType": "customer service",
    "email": "contact@yunfan-tech.com",
    "areaServed": "CN",
    "availableLanguage": "Chinese"
  },
  "address": {
    "@type": "PostalAddress",
    "streetAddress": "中关村大街1号",
    "addressLocality": "海淀区",
    "addressRegion": "北京市",
    "postalCode": "100080",
    "addressCountry": "CN"
  },
  "sameAs": [
    "https://www.linkedin.com/company/yunfan-tech",
    "https://www.weibo.com/yunfantech"
  ]
}
```

### 必需字段
- `@type`: "Organization"
- `name`: 组织名称

### 推荐字段
- `url`: 官网地址
- `logo`: 标志图片URL
- `description`: 组织描述
- `contactPoint`: 联系方式
- `address`: 地址
- `sameAs`: 社交媒体链接

## Product 类型

适用于单个产品。

### 完整示例

```json
{
  "@context": "https://schema.org",
  "@type": "Product",
  "name": "云帆CRM专业版",
  "image": "https://www.yunfan-tech.com/products/crm-pro.png",
  "description": "支持自定义销售流程的CRM系统，适合中型企业使用",
  "brand": {
    "@type": "Brand",
    "name": "云帆科技"
  },
  "offers": {
    "@type": "Offer",
    "url": "https://www.yunfan-tech.com/products/crm-pro",
    "priceCurrency": "CNY",
    "price": "999",
    "priceValidUntil": "2024-12-31",
    "availability": "https://schema.org/InStock"
  },
  "aggregateRating": {
    "@type": "AggregateRating",
    "ratingValue": "4.5",
    "reviewCount": "128"
  },
  "specification": [
    {
      "@type": "PropertyValue",
      "name": "最大用户数",
      "value": "100"
    },
    {
      "@type": "PropertyValue",
      "name": "数据存储",
      "value": "100GB"
    }
  ]
}
```

### 必需字段
- `@type`: "Product"
- `name`: 产品名称

### 推荐字段
- `description`: 产品描述
- `image`: 产品图片
- `brand`: 品牌
- `offers`: 价格信息
- `aggregateRating`: 评分

## Service 类型

适用于服务类业务。

### 完整示例

```json
{
  "@context": "https://schema.org",
  "@type": "Service",
  "name": "企业数字化转型咨询",
  "description": "为企业提供全面的数字化转型咨询服务",
  "provider": {
    "@type": "Organization",
    "name": "云帆科技"
  },
  "areaServed": {
    "@type": "Country",
    "name": "中国"
  },
  "offers": {
    "@type": "Offer",
    "@type": "PriceSpecification",
    "priceCurrency": "CNY",
    "price": "50000",
    "priceType": "StartingPrice"
  },
  "hasOfferCatalog": {
    "@type": "OfferCatalog",
    "name": "咨询服务套餐",
    "itemListElement": [
      {
        "@type": "Offer",
        "itemOffered": {
          "@type": "Service",
          "name": "基础诊断服务"
        },
        "price": "10000",
        "priceCurrency": "CNY"
      },
      {
        "@type": "Offer",
        "itemOffered": {
          "@type": "Service",
          "name": "完整方案设计"
        },
        "price": "50000",
        "priceCurrency": "CNY"
      }
    ]
  }
}
```

### 必需字段
- `@type`: "Service"
- `name`: 服务名称

### 推荐字段
- `description`: 服务描述
- `provider`: 服务提供商
- `areaServed`: 服务区域
- `offers`: 价格信息

## LocalBusiness 类型

适用于本地商家。

### 完整示例

```json
{
  "@context": "https://schema.org",
  "@type": "LocalBusiness",
  "name": "云帆科技北京分公司",
  "image": "https://www.yunfan-tech.com/beijing-office.jpg",
  "description": "云帆科技在北京的服务中心",
  "address": {
    "@type": "PostalAddress",
    "streetAddress": "中关村大街1号",
    "addressLocality": "海淀区",
    "addressRegion": "北京市",
    "postalCode": "100080",
    "addressCountry": "CN"
  },
  "geo": {
    "@type": "GeoCoordinates",
    "latitude": "39.9822",
    "longitude": "116.3109"
  },
  "url": "https://www.yunfan-tech.com/beijing",
  "telephone": "+86-10-1234-5678",
  "openingHoursSpecification": [
    {
      "@type": "OpeningHoursSpecification",
      "dayOfWeek": [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday"
      ],
      "opens": "09:00",
      "closes": "18:00"
    }
  ],
  "priceRange": "¥¥"
}
```

### 必需字段
- `@type`: "LocalBusiness"
- `name`: 商家名称
- `address`: 地址

### 推荐字段
- `telephone`: 电话
- `openingHoursSpecification`: 营业时间
- `geo`: 地理坐标
- `url`: 网址

## 嵌入方法

### 方法一：嵌入 HTML 页面

```html
<!DOCTYPE html>
<html>
<head>
  <title>企业官网</title>
  <script type="application/ld+json">
  {
    "@context": "https://schema.org",
    "@type": "Organization",
    "name": "企业名称",
    "url": "https://www.example.com"
  }
  </script>
</head>
<body>
  <!-- 页面内容 -->
</body>
</html>
```

### 方法二：通过外部文件引用

```html
<head>
  <link rel="schema.org" href="/schema.jsonld">
</head>
```

### 验证工具
- Google 结构化数据测试工具：https://search.google.com/test/rich-results
- Schema.org 验证工具：https://validator.schema.org/

### 常见错误
- JSON 语法错误（缺少逗号、引号未闭合）
- 字段名称拼写错误
- 必需字段缺失
- 值格式不正确（如电话号码应包含国家代码）
