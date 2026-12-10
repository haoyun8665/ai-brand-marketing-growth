#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 V3 提取共享内容，批量生成 V4-V7 四个风格版本。"""
from pathlib import Path

OUT = Path('/Users/xch-cyf/WorkBuddy/2026-10-21-14-36-01/娜拉之夏官网')
src = (OUT / 'index-v3-沉浸图文风.html').read_text(encoding='utf-8')

# ---- 提取共享部分 ----
css_start = src.find('<style>') + len('<style>')
css_end = src.find('</style>')
BASE_CSS = src[css_start:css_end]

i = src.find('<!-- 数据条 -->')
j = src.find('<!-- 页脚 / 联系 -->')
BODY_CORE = src[i:j]  # statband 到 notes

k = src.find('<footer class="footer"')
kf = src.find('</footer>') + len('</footer>')
FOOTER_HTML = src[k:kf]

m = src.find('<script>')
ms = src.find('</script>') + len('</script>')
SCRIPT = src[m:ms]

HEAD_TMPL = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>__TITLE__</title>
<meta name="description" content="娜拉之夏是聚焦浴室场景的生活方式新锐品牌，开创香氛养肤花洒品类单品：养肤、香氛、过滤、增压为一体。除氯率99%、抑菌率99.5%、保湿率56.65%，均有检测报告。">
<style>__CSS__</style>
</head>
<body>
<a class="skip-link" href="#main">跳至正文</a>

<header class="nav" id="siteNav">
  <div class="wrap nav-in">
    <a class="logo" href="#top">LALAPERCARE<i>.</i></a>
    <button class="menu-toggle" aria-expanded="false" aria-controls="navlist">菜单 ☰</button>
    <ul class="nav-links" id="navlist">
      <li><a href="#pains">痛点</a></li>
      <li><a href="#products">产品</a></li>
      <li><a href="#compare">对比</a></li>
      <li><a href="#credentials">检测资质</a></li>
      <li><a href="#faq">常见问题</a></li>
      <li><a href="#contact" class="nav-cta">联系我们</a></li>
    </ul>
  </div>
</header>

<main id="main">
__HERO__
__BODY__
__FOOTER__
</main>
__SCRIPT__
</body>
</html>
'''

# ---- 公共页脚覆写（内容沿用 V3 footer，仅调整视觉） ----
FOOT_OVERRIDE = '''
/* 页脚通用覆写 */
.footer .hero-img{opacity:.28}
.footer .hero-img::after{background:linear-gradient(90deg,var(--deep) 6%,rgba(0,0,0,.25) 55%,rgba(0,0,0,.55) 100%)}
.footer h4{color:#fff}
.footer a,.footer p{color:rgba(255,255,255,.82)}
.footer a:hover{color:#fff}
.footer .fine{color:rgba(255,255,255,.55)}
@media(max-width:960px){.footer .hero-img{opacity:.18}}
'''

STYLES = {}

# ================= V4 双色分屏 =================
STYLES['v4'] = dict(
    slug='v4-双色分屏',
    title='娜拉之夏 Lalapercare · 净养，从这只花洒开始',
    root='''--deep:#0E3F41; --deep2:#15605C; --teal:#1B6B66; --teal-soft:#24807A;
  --mint:#2FA98C; --amber:#F2B33D;
  --bg:#F4FBF8; --bg-alt:#E9F5EF; --card:#FFFFFF;
  --ink:#12211E; --muted:#5E7A73; --line:#D7EAE1;
  --display:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;
  --body:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;
  --radius:10px;''',
    extra='''
/* ===== V4 双色分屏 ===== */
.nav{background:rgba(14,63,65,.5);backdrop-filter:blur(10px)}
.nav.solid{background:rgba(14,63,65,.94)}
.hero-duo{min-height:92vh;display:grid;grid-template-columns:1.05fr 1fr;color:#fff}
.duo-left{background:linear-gradient(165deg,#0E3F41 0%,#15605C 78%,#1B6B66 100%);display:flex;flex-direction:column;justify-content:center;padding:140px min(7vw,80px) 90px}
.duo-left h1{font-family:var(--display);font-weight:600;font-size:clamp(38px,4.6vw,62px);line-height:1.22;letter-spacing:.02em;margin-top:26px}
.duo-left .lede{margin-top:22px;max-width:44ch;color:#CFE8E0;font-size:15.5px}
.duo-foot{margin-top:34px;font-size:12.5px;letter-spacing:.12em;color:#9CC6BB}
.duo-right{background:#CDEFE1;position:relative;display:flex;align-items:center;justify-content:center}
.duo-photo{width:min(76%,430px);aspect-ratio:3/4;border-radius:14px;overflow:hidden;box-shadow:0 44px 90px rgba(14,63,65,.38)}
.duo-photo img{width:100%;height:100%;object-fit:cover}
.duo-price{position:absolute;top:16%;right:10%;background:#fff;color:#0E3F41;border-radius:999px;padding:14px 24px;font-weight:700;font-size:20px;box-shadow:0 18px 40px rgba(14,63,65,.22)}
.duo-price i{display:block;font-style:normal;font-weight:500;font-size:11px;letter-spacing:.14em;color:#5E7A73;margin-top:2px}
.duo-idx{position:absolute;left:7%;bottom:8%;font-family:var(--display);font-weight:200;font-size:64px;color:rgba(14,63,65,.28);line-height:1}
.duo-note{position:absolute;right:16px;bottom:14px;font-size:10px;color:rgba(14,63,65,.55);letter-spacing:.1em}
.duo-strip{grid-column:1/-1;background:#0E3F41;color:#BFE0D6;display:flex;flex-wrap:wrap;gap:8px 44px;justify-content:center;padding:18px 24px;font-size:12px;letter-spacing:.16em}
.thead-o thead th{background:#EAF6F1}
td.hl{background:#DDF3EA;color:var(--ink)}
.step b{-webkit-text-stroke-color:#1B6B66}
@media(max-width:960px){
  .hero-duo{grid-template-columns:1fr;min-height:0}
  .duo-left{padding:120px 24px 60px}
  .duo-right{padding:56px 24px 64px}
  .duo-photo{width:min(72%,340px)}
  .duo-idx{display:none}
  .duo-strip{display:none}
}
''',
    hero='''<!-- HERO 双色分屏 -->
<section class="hero-duo" id="top">
  <div class="duo-left">
    <p class="eyebrow">娜拉之夏 · 香氛养肤花洒开创者</p>
    <h1>净养，<br>从这只花洒开始</h1>
    <p class="lede">聚焦浴室场景的生活方式新锐品牌——把养肤、香氛、过滤、增压装进一只花洒，让每天一次的沐浴，变成水质净化、肌肤养护与情绪调节的完整仪式。</p>
    <div class="hero-actions">
      <a class="btn" href="#products">了解产品 <span aria-hidden="true">→</span></a>
      <a class="btn ghost" href="#credentials">看检测报告</a>
    </div>
    <p class="duo-foot">太空环花洒 日常价 ¥136 &nbsp;·&nbsp; 除氯率 99% &nbsp;·&nbsp; 保湿率 56.65%</p>
  </div>
  <div class="duo-right">
    <figure class="duo-photo" aria-hidden="true"><img src="img/hero-bath.jpg" alt=""></figure>
    <span class="duo-price">¥136<i>太空环组合 · 日常价</i></span>
    <span class="duo-idx" aria-hidden="true">01.</span>
    <span class="duo-note">视觉示意图 · AI 生成</span>
  </div>
  <div class="duo-strip"><span>99% 除氯率</span><span>99.5% 抑菌率</span><span>56.65% 保湿率</span><span>21.7万 抖音粉丝</span></div>
</section>
''',
)

# ================= V5 全屏摄影 =================
STYLES['v5'] = dict(
    slug='v5-全屏摄影',
    title='娜拉之夏 Lalapercare · 每天八分钟，给肌肤喝一口好水',
    root='''--deep:#101418; --deep2:#1B2128; --teal:#25313B; --teal-soft:#33424E;
  --mint:#5FB8A5; --amber:#C98C6A;
  --bg:#FFFFFF; --bg-alt:#F5F4F1; --card:#FFFFFF;
  --ink:#15181B; --muted:#69727B; --line:#E4E2DC;
  --display:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;
  --body:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;
  --radius:4px;''',
    extra='''
/* ===== V5 全屏摄影 ===== */
.nav.solid{background:rgba(16,20,24,.94)}
.hero-photo{position:relative;min-height:100vh;display:flex;align-items:flex-end;color:#fff;overflow:hidden}
.hero-photo .hp-bg{position:absolute;inset:0}
.hero-photo .hp-bg img{width:100%;height:100%;object-fit:cover}
.hero-photo .hp-bg::after{content:"";position:absolute;inset:0;background:linear-gradient(0deg,rgba(10,13,15,.82) 0%,rgba(10,13,15,.28) 46%,rgba(10,13,15,.12) 100%)}
.hp-in{position:relative;z-index:2;padding:0 0 clamp(56px,8vh,110px)}
.hp-eyebrow{font-size:11px;letter-spacing:.5em;text-transform:uppercase;color:rgba(255,255,255,.72);margin-bottom:20px}
.hero-photo h1{font-family:var(--display);font-weight:700;font-size:clamp(40px,6.6vw,86px);line-height:1.14;letter-spacing:.02em;text-shadow:0 4px 30px rgba(0,0,0,.35)}
.hp-sub{margin-top:20px;font-size:14px;letter-spacing:.18em;color:rgba(255,255,255,.82)}
.hero-photo .hero-actions{margin-top:34px}
.hero-photo .btn{background:#fff;color:#101418;box-shadow:0 14px 34px rgba(0,0,0,.35)}
.hero-photo .btn.ghost{background:transparent;color:#fff;border:1px solid rgba(255,255,255,.55);box-shadow:none}
.hero-photo .img-note{position:absolute;right:24px;bottom:20px;z-index:3;font-size:10px;color:rgba(255,255,255,.55);letter-spacing:.1em}
/* 画廊感区块 */
.card{border:none;box-shadow:0 14px 40px rgba(16,20,24,.08)}
.card:hover{box-shadow:0 24px 56px rgba(16,20,24,.13)}
.figure{border-radius:4px;box-shadow:0 24px 56px rgba(16,20,24,.16)}
.table-wrap{border:none;box-shadow:0 14px 40px rgba(16,20,24,.08)}
.step{border:none;box-shadow:0 14px 40px rgba(16,20,24,.08)}
.step b{-webkit-text-stroke-color:#25313B}
.note-src{border:none;box-shadow:0 10px 30px rgba(16,20,24,.06)}
.price-card{border-radius:4px}
.dark-band{border-radius:4px}
.statband{background:#101418}
.thead-o thead th{background:#F0EEE9}
td.hl{background:#E4F2ED;color:var(--ink)}
.cred-item{background:var(--card)}
.sec-kicker{color:#3E4C57}
.sec-kicker::before{background:#3E4C57}
@media(max-width:960px){.hero-photo h1{font-size:clamp(34px,9.4vw,52px)}}
''',
    hero='''<!-- HERO 全屏摄影 -->
<section class="hero-photo" id="top">
  <div class="hp-bg" aria-hidden="true"><img src="img/hero-bath.jpg" alt=""></div>
  <div class="wrap hp-in">
    <p class="hp-eyebrow">LALAPERCARE — 娜拉之夏</p>
    <h1>每天八分钟<br>给肌肤喝一口好水</h1>
    <p class="hp-sub">香氛养肤花洒开创者 · 除氯率 99% · 抑菌率 99.5% · 保湿率 56.65%</p>
    <div class="hero-actions">
      <a class="btn" href="#products">了解产品 <span aria-hidden="true">→</span></a>
      <a class="btn ghost" href="#credentials">看检测报告</a>
    </div>
  </div>
  <span class="img-note">视觉示意图 · AI 生成</span>
</section>
''',
)

# ================= V6 暗夜水光 =================
STYLES['v6'] = dict(
    slug='v6-暗夜水光',
    title='娜拉之夏 Lalapercare · 让肌肤喝饱好水',
    root='''--deep:#0A101C; --deep2:#0F1930; --teal:#16233F; --teal-soft:#1D2C4F;
  --mint:#4FC3E8; --amber:#E8B06A;
  --bg:#0B1220; --bg-alt:#0E1526; --card:#121B2E;
  --ink:#E9EFF7; --muted:#94A5BC; --line:#202D4A;
  --display:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;
  --body:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;
  --radius:18px;''',
    extra='''
/* ===== V6 暗夜水光 ===== */
body{background:#0B1220}
.nav.solid{background:rgba(10,16,28,.94);box-shadow:0 1px 0 rgba(79,195,232,.18)}
.hero-night{position:relative;min-height:94vh;display:flex;align-items:center;color:#fff;overflow:hidden;background:radial-gradient(1200px 700px at 78% 30%,#12233F 0%,#0A101C 62%)}
.night-orbs{position:absolute;inset:0;pointer-events:none}
.night-orbs i{position:absolute;border-radius:50%;background:radial-gradient(circle,rgba(79,195,232,.5),rgba(79,195,232,0) 68%);animation:floaty 7s ease-in-out infinite}
.night-orbs i:nth-child(1){width:14px;height:14px;left:14%;top:26%}
.night-orbs i:nth-child(2){width:8px;height:8px;left:26%;top:62%;animation-delay:1.2s}
.night-orbs i:nth-child(3){width:10px;height:10px;left:56%;top:16%;animation-delay:2.1s}
.night-orbs i:nth-child(4){width:6px;height:6px;left:68%;top:72%;animation-delay:3s}
.night-orbs i:nth-child(5){width:12px;height:12px;left:88%;top:44%;animation-delay:1.8s}
@keyframes floaty{0%,100%{transform:translateY(0);opacity:.85}50%{transform:translateY(-22px);opacity:.4}}
.night-photo{position:absolute;right:6%;top:50%;transform:translateY(-50%);width:min(34vw,470px);aspect-ratio:1/1;border-radius:50%;overflow:hidden;box-shadow:0 0 0 1px rgba(79,195,232,.35),0 0 90px rgba(79,195,232,.28)}
.night-photo img{width:100%;height:100%;object-fit:cover;opacity:.92}
.night-in{position:relative;z-index:2;max-width:640px;padding:140px 0 120px}
.night-eyebrow{font-size:12px;letter-spacing:.4em;text-transform:uppercase;color:#7FA9C4;margin-bottom:26px}
.hero-night h1{font-family:var(--display);font-weight:600;font-size:clamp(44px,6.2vw,82px);line-height:1.16;letter-spacing:.03em}
.hero-night h1 span{color:#fff;text-shadow:0 0 26px rgba(79,195,232,.75),0 0 70px rgba(79,195,232,.4)}
.hero-night .lede{margin-top:26px;max-width:46ch;color:#AFC3DC;font-size:16px}
.hero-night .btn{box-shadow:0 12px 36px rgba(79,195,232,.4)}
.hero-night .btn.ghost{color:#fff;border-color:rgba(79,195,232,.5)}
.hero-night .img-note{position:absolute;right:24px;bottom:20px;z-index:3;font-size:10px;color:rgba(255,255,255,.5);letter-spacing:.1em}
/* 深色组件覆写 */
.card{border-color:var(--line)}
.card:hover{box-shadow:0 24px 48px rgba(0,0,0,.5)}
.figure{box-shadow:0 30px 70px rgba(0,0,0,.55)}
.figure figcaption{background:rgba(10,16,28,.78);color:#B9CBDD}
.thead-o thead th{background:#101A30;color:#9FB4D0}
td{color:var(--muted)}
td.hl{background:rgba(79,195,232,.13);color:#fff}
.table-wrap{border-color:var(--line)}
.step{border-color:var(--line);background:#121B2E}
.step b{-webkit-text-stroke-color:var(--mint)}
.price-card{background:#101A30;border:1px solid #24365C}
.price-card p{color:#8FA6C6}
.price-card h3{color:#9FB4D0}
.dark-band{background:linear-gradient(115deg,#0F1930 0%,#16233F 100%);border:1px solid #24365C}
.dark-band p{color:#AFC3DC}
.cred-item{background:#121B2E}
.note-src{background:#121B2E;border-color:var(--line)}
.statband{background:#0A101C;border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
.stat span{color:#7FA9C4}
.statband{background:#0A101C}
.prod .no{color:#2A3A5C}
.prod ul li{border-top-color:var(--line)}
.card ul li{border-top-color:var(--line)}
.sec-head p{color:var(--muted)}
.card p{color:var(--muted)}
.footnote{color:var(--muted)}
.footer{background:#070C16;border-top:1px solid var(--line)}
.footer .hero-img{opacity:.2}
@media(max-width:960px){
  .night-photo{position:relative;right:auto;top:auto;transform:none;width:min(64vw,300px);margin:120px auto -40px;display:block}
  .hero-night{display:block}
  .night-in{padding:40px 0 90px}
}
''',
    hero='''<!-- HERO 暗夜水光 -->
<section class="hero-night" id="top">
  <div class="night-orbs" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i></div>
  <figure class="night-photo" aria-hidden="true"><img src="img/water-skin.jpg" alt=""></figure>
  <div class="wrap">
    <div class="night-in">
      <p class="night-eyebrow">LALAPERCARE · 娜拉之夏</p>
      <h1>让肌肤<br><span>喝饱好水</span></h1>
      <p class="lede">聚焦浴室场景的生活方式新锐品牌——把养肤、香氛、过滤、增压装进一只花洒，除氯率 99%、抑菌率 99.5%、保湿率 56.65%，每一项都有检测报告。</p>
      <div class="hero-actions">
        <a class="btn" href="#products">了解产品 <span aria-hidden="true">→</span></a>
        <a class="btn ghost" href="#credentials">看检测报告</a>
      </div>
    </div>
  </div>
  <span class="img-note">视觉示意图 · AI 生成</span>
</section>
''',
)

# ================= V7 活力几何 =================
STYLES['v7'] = dict(
    slug='v7-活力几何',
    title='娜拉之夏 Lalapercare · 好水质，才配得上好皮肤',
    root='''--deep:#221D14; --deep2:#3A3222; --teal:#4A3F22; --teal-soft:#5C4F2C;
  --mint:#E8A100; --amber:#F6C21A;
  --bg:#FDF7EA; --bg-alt:#F8EFD9; --card:#FFFFFF;
  --ink:#221D14; --muted:#7A6E56; --line:#EBDFC4;
  --display:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;
  --body:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;
  --radius:18px;''',
    extra='''
/* ===== V7 活力几何 ===== */
.nav{color:var(--ink)}
.nav .nav-links a.nav-cta{border-color:rgba(34,29,20,.35)}
.nav.solid{color:#fff;background:rgba(34,29,20,.94)}
.nav.solid .nav-links a.nav-cta{border-color:rgba(255,255,255,.4)}
.hero-pop{position:relative;min-height:92vh;display:flex;align-items:center;overflow:hidden;color:var(--ink)}
.hero-pop .blob{position:absolute;border-radius:50%}
.hero-pop .b1{width:520px;height:520px;background:#F6C21A;right:-140px;top:-160px;opacity:.9}
.hero-pop .b2{width:300px;height:300px;background:#F3D98B;left:-120px;bottom:-110px;opacity:.8}
.hero-pop .b3{width:70px;height:70px;background:#E8A100;right:24%;bottom:18%;opacity:.75}
.pop-in{position:relative;z-index:2;max-width:640px;padding:140px 0 120px}
.pop-eyebrow{display:inline-flex;align-items:center;gap:12px;font-size:12px;letter-spacing:.3em;font-weight:700;color:var(--ink);margin-bottom:24px}
.pop-eyebrow::before{content:"";width:34px;height:4px;background:var(--amber);border-radius:2px}
.hero-pop h1{font-family:var(--display);font-weight:700;font-size:clamp(40px,5.8vw,76px);line-height:1.2;letter-spacing:.02em}
.hero-pop h1 b{color:#C9880A;font-weight:700}
.hero-pop .lede{margin-top:24px;max-width:44ch;color:#6B5F45;font-size:16px}
.hero-pop .btn{background:#221D14;color:#F6C21A;box-shadow:0 14px 34px rgba(34,29,20,.28)}
.hero-pop .btn:hover{box-shadow:0 20px 44px rgba(34,29,20,.36)}
.pop-price{display:inline-flex;align-items:baseline;gap:8px;font-weight:700;font-size:15px}
.pop-price b{font-size:24px;color:#C9880A}
.pop-photo{position:absolute;right:6%;top:50%;transform:translateY(-50%);width:min(36vw,460px);aspect-ratio:1/1;border-radius:50%;overflow:hidden;border:10px solid #fff;box-shadow:0 34px 70px rgba(34,29,20,.24);z-index:2}
.pop-photo img{width:100%;height:100%;object-fit:cover}
.hero-pop .img-note{position:absolute;right:24px;bottom:18px;z-index:3;font-size:10px;color:rgba(34,29,20,.55);letter-spacing:.1em}
/* 组件化用暖色 */
.statband{background:#221D14}
.stat b{color:#F6C21A}
.stat span{color:#B3A480}
.card{border-color:var(--line)}
.card .tag{color:#C9880A}
.card ul li::before{content:"●";font-size:8px;color:#E8A100}
.step b{-webkit-text-stroke-color:#C9880A}
.thead-o thead th{background:#F8EFD9}
td.hl{background:#FCF0CE;color:var(--ink)}
.dark-band{background:linear-gradient(115deg,#221D14 0%,#4A3F22 100%)}
.dark-band h2 b{color:#F6C21A}
.dark-band p{color:#D8CBA8}
.price-card .pv{color:#F6C21A}
.price-card h3{color:#D8CBA8}
.price-card p{color:#B3A480}
.prod .price{color:#A66F00}
.sec-kicker{color:#C9880A}
.sec-kicker::before{background:#C9880A}
.btn{background:#E8A100;color:#221D14;box-shadow:0 12px 30px rgba(232,161,0,.35)}
.nav .logo i{color:#F6C21A}
@media(max-width:960px){
  .hero-pop{display:block}
  .pop-photo{position:relative;right:auto;top:auto;transform:none;width:min(64vw,300px);margin:120px auto -30px;display:block}
  .pop-in{padding:120px 0 70px}
}
''',
    hero='''<!-- HERO 活力几何 -->
<section class="hero-pop" id="top">
  <span class="blob b1" aria-hidden="true"></span>
  <span class="blob b2" aria-hidden="true"></span>
  <span class="blob b3" aria-hidden="true"></span>
  <figure class="pop-photo" aria-hidden="true"><img src="img/fragrance.jpg" alt=""></figure>
  <div class="wrap">
    <div class="pop-in">
      <p class="pop-eyebrow">娜拉之夏 LALAPERCARE · 香氛养肤花洒</p>
      <h1>好水质，<br>才配得上<b>好皮肤</b></h1>
      <p class="lede">把养肤、香氛、过滤、增压装进一只花洒。除氯率 99%、抑菌率 99.5%、保湿率 56.65%，每一项都有检测报告编号，可自行核验。</p>
      <div class="hero-actions">
        <a class="btn" href="#products">了解产品 <span aria-hidden="true">→</span></a>
        <span class="pop-price">太空环组合 日常价<b>¥136</b></span>
      </div>
    </div>
  </div>
  <span class="img-note">视觉示意图 · AI 生成</span>
</section>
''',
)

# ---- 组装输出 ----
for key, st in STYLES.items():
    css = ':root{' + st['root'] + '}' + BASE_CSS[BASE_CSS.find('*,*::before'):]
    full_css = css + FOOT_OVERRIDE + st['extra']
    html = (HEAD_TMPL
            .replace('__TITLE__', st['title'])
            .replace('__CSS__', full_css)
            .replace('__HERO__', st['hero'])
            .replace('__BODY__', BODY_CORE)
            .replace('__FOOTER__', FOOTER_HTML)
            .replace('__SCRIPT__', SCRIPT))
    out = OUT / f"index-{st['slug']}.html"
    out.write_text(html, encoding='utf-8')
    print('written', out.name, len(html))
