[← 返回八大专家总览](../../README.md) · [前往 08Brand Miniapp 下载与用法 →](../../skills/ai-marketing-miniapp-architecture-expert/)

# 小程序架构示例 · v2 写实摄影版

虚构品牌「枝间花房」用白底、鲜明品牌色与真实花艺摄影演示选花流程。照片展示花艺风格，价格为交互演示数字，不代表真实商品、库存、经营场所或供货。

[![白底写实摄影版手机首屏](photo-demo-home.jpg)](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/examples/miniapp-architecture-example/photo-demo.html)

[下载完整交互 HTML](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/examples/miniapp-architecture-example/photo-demo.html) · [查看摄影来源](photo-asset-sources.json) · [下载可维护源码](photo-demo-source.zip)

HTML 内嵌图片、样式和脚本，不依赖原来的临时服务器。流程为选花风格 → 数量 → 卡片留言 → 自提或配送 → 核对 → 模拟结果。没有付款、地址收集或向企业发送数据。

## 素材怎么来

本品牌为虚构品牌，没有可核实的品牌官网；未编造一个官网或冒用真实花店商品。主图由 Natalie Kinnear 拍摄，花艺细节由 Evelien Van Den Brink 拍摄，均从原作品页查到并按 Unsplash 公开许可使用。原作品页、下载地址、作者、日期、尺寸与用途记录在来源 JSON。照片是实拍摄影，但只是风格展示，不能作为本品牌实物证明。

- [主图原作品](https://unsplash.com/photos/a-bouquet-of-flowers-on-a-white-background-pqV23kQAHbI)
- [明橙花艺原作品](https://unsplash.com/photos/a-vibrant-bouquet-of-assorted-colorful-flowers-vAu6rRynBDY)
- [热粉花艺原作品](https://unsplash.com/photos/a-vibrant-bouquet-of-assorted-colorful-flowers-JM6xXCtSsSY)
- [摄影许可](https://unsplash.com/license)

## 实际验收

在 320、390 手机宽度和 1280 桌面宽度实际打开；三张摄影加载正常，主内容为纯白，检查了关键控件边界和横向溢出。发现窄屏首屏的小字与叶材重叠后，删去冗余小字并调整照片裁切、标题位置，定点复查。

点击验证数量 0 被拦截，热粉两束配送合计 ¥476，返回后花束、数量、留言与配送保留；改自提后模拟结果为 ¥456。留言中的 HTML 字符按普通文字显示，核对和结果使用正确的同款照片。素材说明弹层可打开、关闭，运行控制台未见错误。

这些结果不代表所有行业已通过审美验收，尚未取得目标受众反馈；未测试微信原生完整编译、真机或真实云后台。

<details><summary>历史试跑文件</summary>

之前的 [民宿插画版](stay.html) 与 [花店插画版](flower.html) 仅留作历史记录，不再作为 v2 默认视觉示例。它们不能说明当前真实摄影与白底策略的产出质量。

</details>
