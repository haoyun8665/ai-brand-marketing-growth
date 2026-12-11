[← 返回八大专家总览](../../README.md) · [前往 08Brand Miniapp 下载与用法 →](../../skills/ai-marketing-miniapp-architecture-expert/)

# 小程序架构示例 · 虚构品牌

这两例用于查看审美与交互如何共同设计。全部为虚构品牌，图像是原创 SVG 示意，不是真实场所、花材或客户记录。仅浏览器端模拟，不查询房态、不付款、不发送消息或向企业提交。

| 民宿预约 | 花店下单 |
| --- | --- |
| [![民宿手机首屏](stay-home.jpg)](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/examples/miniapp-architecture-example/stay.html) | [![花店手机首屏](flower-home.jpg)](https://github.com/haoyun8665/ai-brand-marketing-growth/raw/refs/heads/main/examples/miniapp-architecture-example/flower.html) |

点击截图下载完整 HTML，用普通浏览器打开。素材与脚本已内嵌，不依赖原来的临时服务器。民宿日期会按打开时的日期预填周末，可自行调整。

民宿的主要路径是日期 → 房型 → 核对 → 模拟结果；错误离店日期会被拦截。花店的主要路径是花束 → 数量 → 留言 → 自提或配送 → 核对 → 模拟结果。返回会保留选择。

原试跑已在 320、390 宽度和桌面实际查看，验证日期拦截、两晚金额、花束数量与配送金额、留言特殊字符、返回保留和动态结果图。修复了民宿核对页固定写“住一晚”与可选多晚冲突的问题，已定点复查。辅助脚本 12 项维护测试与 15 项业务规则测试通过。

这些证据支持上述浏览器流程与显示检查，不证明所有行业的审美，也未验证微信原生完整编译、真机、云后台或审核。两例共同采用自然色与纸感，实际客户仍应依据品牌资料和参考重新定方向。

[安装与用法](../../skills/ai-marketing-miniapp-architecture-expert/)
