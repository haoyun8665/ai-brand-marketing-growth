#!/usr/bin/env python3
"""
根据品牌资料与视觉预设生成单页营销网站
根据输入的品牌数据生成精美的单页 HTML 网站（内嵌 CSS 和 JS）
"""

import argparse
import html
import json
from pathlib import Path
from typing import Dict, List, Any, Optional


def validate_input(data: Dict[str, Any]) -> None:
    """验证输入数据格式"""
    # 验证必需字段
    if "brand" not in data:
        raise ValueError("缺少必需字段: brand")

    brand = data["brand"]
    required_brand_fields = ["name", "slogan", "description"]
    for field in required_brand_fields:
        if field not in brand or not brand[field]:
            raise ValueError(f"缺少品牌必需字段: brand.{field}")

    # 验证痛点
    if not isinstance(data.get("pain_points", []), list):
        raise ValueError("pain_points 必须为数组")
    for i, point in enumerate(data.get("pain_points", [])):
        if "title" not in point or not point["title"]:
            raise ValueError(f"痛点 {i+1} 缺少必需字段: title")
        if "description" not in point or not point["description"]:
            raise ValueError(f"痛点 {i+1} 缺少必需字段: description")

    # 验证服务
    if "services" not in data or not isinstance(data["services"], list):
        raise ValueError("缺少必需字段: services（必须为数组）")

    if len(data["services"]) == 0:
        raise ValueError("服务列表不能为空")

    for i, service in enumerate(data["services"]):
        if "id" not in service or not service["id"]:
            raise ValueError(f"服务 {i+1} 缺少必需字段: id")
        if "title" not in service or not service["title"]:
            raise ValueError(f"服务 {i+1} 缺少必需字段: title")
        if "description" not in service or not service["description"]:
            raise ValueError(f"服务 {i+1} 缺少必需字段: description")

    # 验证联系方式
    if "contact" not in data:
        raise ValueError("缺少必需字段: contact")

    contact = data["contact"]
    if not phone_url(contact.get("phone") or "")[4:] and not public_url(contact.get("url")):
        raise ValueError("请提供有效的 contact.phone 或实际咨询网址 contact.url")
    if "company" not in contact or not contact["company"]:
        raise ValueError("缺少联系方式必需字段: contact.company")


def get_style_config(data: Dict[str, Any]) -> Dict[str, str]:
    """获取高级视觉预设；预设优先，显式 custom theme 才覆盖颜色。"""
    brand_style = resolve_template(data)
    theme = data.get("theme", {})

    # 八种主展示风格和保留的旧预设，继续兼容原有别名。
    configs = {
        "editorial": {
            "primary_color": "#193FAD", "secondary_color": "#4765B1", "accent_color": "#B8CAFA",
            "background_color": "#FFFFFF", "text_color": "#162433", "nav_bg": "#FFFFFF",
            "slogan_font": "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif", "body_font": "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif",
            "hero_bg": "#FFFFFF"
        },
        "quiet_luxury": {
            "primary_color": "#C8A66A", "secondary_color": "#51483C", "accent_color": "#E7D7B5",
            "background_color": "#151513", "text_color": "#F2EDE2", "nav_bg": "rgba(21,21,19,.90)",
            "slogan_font": "'Songti SC', 'STSong', 'SimSun', serif", "body_font": "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif",
            "hero_bg": "linear-gradient(135deg, #151513 0%, #2D2922 58%, #121311 100%)"
        },
        "institutional": {
            "primary_color": "#17324A", "secondary_color": "#5B7284", "accent_color": "#B08A55",
            "background_color": "#F4F6F5", "text_color": "#1B2730", "nav_bg": "rgba(244,246,245,.94)",
            "slogan_font": "'Songti SC', 'STSong', 'SimSun', serif", "body_font": "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif",
            "hero_bg": "linear-gradient(135deg, #F4F6F5 0%, #DCE5E7 100%)"
        },
        "clinical": {
            "primary_color": "#0F4A56", "secondary_color": "#4B7C80", "accent_color": "#D0A45F",
            "background_color": "#F5F8F7", "text_color": "#173037", "nav_bg": "rgba(245,248,247,.94)",
            "slogan_font": "'Songti SC', 'STSong', 'SimSun', serif", "body_font": "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif",
            "hero_bg": "linear-gradient(135deg, #F5F8F7 0%, #D9E9E5 100%)"
        },
        "signal": {
            "primary_color": "#E15B3D", "secondary_color": "#F0C45C", "accent_color": "#B6E1DB",
            "background_color": "#17191B", "text_color": "#F1F0E9", "nav_bg": "rgba(23,25,27,.92)",
            "slogan_font": "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif", "body_font": "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif",
            "hero_bg": "linear-gradient(135deg, #17191B 0%, #273A40 100%)"
        },
        "cultural": {
            "primary_color": "#A3482E", "secondary_color": "#7B7567", "accent_color": "#D3B47A",
            "background_color": "#E6E0D3", "text_color": "#292721", "nav_bg": "rgba(230,224,211,.94)",
            "slogan_font": "'Songti SC', 'STSong', 'SimSun', serif", "body_font": "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif",
            "hero_bg": "linear-gradient(135deg, #E6E0D3 0%, #CFC7B6 100%)"
        },
        "material": {
            "primary_color": "#254D34", "secondary_color": "#6C7B50", "accent_color": "#D8BF84",
            "background_color": "#F1F1E8", "text_color": "#1C3023", "nav_bg": "#F1F1E8",
            "slogan_font": "'Songti SC', 'STSong', 'SimSun', serif", "body_font": "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif",
            "hero_bg": "linear-gradient(135deg, #F4EEE4 0%, #DDE1D3 100%)"
        },
        "spatial": {
            "primary_color": "#5F8F9A", "secondary_color": "#5C6ED0", "accent_color": "#D5A4F0",
            "background_color": "#171B35", "text_color": "#EDF0FF", "nav_bg": "rgba(23,27,53,.92)",
            "slogan_font": "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif", "body_font": "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif",
            "hero_bg": "linear-gradient(135deg, #171B35 0%, #273160 100%)"
        },
        "architectural": {
            "primary_color": "#1D4949", "secondary_color": "#738786", "accent_color": "#D1A35F",
            "background_color": "#E4EBEA", "text_color": "#172B2A", "nav_bg": "rgba(228,235,234,.94)",
            "slogan_font": "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif", "body_font": "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif",
            "hero_bg": "linear-gradient(135deg, #E4EBEA 0%, #C8D6D4 100%)"
        },
        "organic": {
            "primary_color": "#345F4C", "secondary_color": "#98724D", "accent_color": "#D4AA67",
            "background_color": "#E4E9DE", "text_color": "#21352B", "nav_bg": "rgba(228,233,222,.94)",
            "slogan_font": "'Songti SC', 'STSong', 'SimSun', serif", "body_font": "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif",
            "hero_bg": "linear-gradient(135deg, #E4E9DE 0%, #C5D4C1 100%)"
        },
        "apple_glass": {
            "primary_color": "#0069D9", "secondary_color": "#5144C6", "accent_color": "#5144C6",
            "background_color": "#EEF3FA", "text_color": "#182238", "nav_bg": "#EEF3FA",
            "slogan_font": "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif",
            "body_font": "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif",
            "hero_bg": "#EEF3FA"
        },
        "atelier": {
            "primary_color": "#4C5543", "secondary_color": "#746B5D", "accent_color": "#C1A373",
            "background_color": "#F6F2EA", "text_color": "#302B25", "nav_bg": "#F6F2EA",
            "slogan_font": "'Songti SC', 'STSong', 'SimSun', serif",
            "body_font": "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif",
            "hero_bg": "#F6F2EA"
        },
        "swiss_poster": {
            "primary_color": "#B82727", "secondary_color": "#50534F", "accent_color": "#181A18",
            "background_color": "#F5F4EE", "text_color": "#171817", "nav_bg": "#F5F4EE",
            "slogan_font": "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif",
            "body_font": "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif",
            "hero_bg": "#F5F4EE"
        },
        "architecture": {
            "primary_color": "#333C38", "secondary_color": "#6D736D", "accent_color": "#A55137",
            "background_color": "#EBEBE8", "text_color": "#252726", "nav_bg": "#EBEBE8",
            "slogan_font": "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif",
            "body_font": "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif",
            "hero_bg": "#EBEBE8"
        },
        "color_pop": {
            "primary_color": "#5B36BB", "secondary_color": "#E47C95", "accent_color": "#F3D44C",
            "background_color": "#FAF5EB", "text_color": "#29214D", "nav_bg": "#FAF5EB",
            "slogan_font": "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif",
            "body_font": "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif",
            "hero_bg": "#FAF5EB"
        },
        # 向后兼容旧输入值，避免升级后已有品牌资料样式失效。
        "traditional": "cultural", "modern": "editorial", "tech": "signal"
    }

    selected = configs.get(brand_style, configs["editorial"])
    if isinstance(selected, str):
        selected = configs[selected]
    selected = dict(selected)
    # 预设是默认设计来源，避免旧示例中的 theme 把所有 preset 锁成同一套颜色。
    theme_mode = data.get("theme_mode")
    should_apply_theme = ("brand_style" not in data and "template" not in data and bool(theme)) or theme_mode in {"override", "merge"}
    if should_apply_theme:
        keys = ("primary_color", "secondary_color", "accent_color", "text_color")
        if brand_style != "editorial" or theme_mode == "override":
            keys += ("background_color", "nav_bg")
        for key in keys:
            if key in theme:
                selected[key] = theme[key]
    return selected



def resolve_template(data):
    aliases = {"traditional": "cultural", "modern": "editorial", "tech": "signal",
               "minimalist": "editorial", "luxury": "quiet_luxury", "nature": "organic", "vibrant": "signal",
               "glassmorphism": "apple_glass", "liquid_glass": "apple_glass", "apple": "apple_glass",
               "warm_luxury": "atelier", "swiss": "swiss_poster", "architecture_editorial": "architecture", "playful": "color_pop"}
    name = data.get("template") or data.get("brand_style") or "editorial"
    name = aliases.get(name, name)
    return name if name in {"editorial", "quiet_luxury", "institutional", "clinical", "signal", "cultural", "material", "spatial", "architectural", "organic", "apple_glass", "atelier", "swiss_poster", "architecture", "color_pop"} else "editorial"


def _rgb(value):
    if not isinstance(value, str) or not value.startswith("#"):
        raise ValueError("主题颜色请使用 #RGB 或 #RRGGBB 格式")
    value = value.lstrip("#")
    if len(value) == 3:
        value = "".join(c * 2 for c in value)
    if len(value) != 6 or any(c not in "0123456789abcdefABCDEF" for c in value):
        raise ValueError("主题颜色请使用 #RGB 或 #RRGGBB 格式")
    return tuple(int(value[i:i+2], 16) for i in (0, 2, 4))


def _mix(a, b, amount):
    return "#" + "".join(f"{round(x * (1-amount) + y * amount):02x}" for x, y in zip(_rgb(a), _rgb(b)))


def _luminance(color):
    values = [v / 255 for v in _rgb(color)]
    linear = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in values]
    return sum(v*w for v, w in zip(linear, (.2126, .7152, .0722)))


def contrast(a, b):
    high, low = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (high + .05) / (low + .05)


def _on(color):
    return max(("#000000", "#ffffff"), key=lambda ink: contrast(ink, color))


def semantic_tokens(config):
    bg, ink, primary, accent = (config[k] for k in ("background_color", "text_color", "primary_color", "accent_color"))
    for key in ("primary_color", "secondary_color", "accent_color", "background_color", "text_color"):
        _rgb(config[key])
    if contrast(ink, bg) < 4.5:
        ink = _on(bg)
    if _rgb(bg) == (255, 255, 255):
        surface = surface_alt = bg
    else:
        surface, surface_alt = _mix(bg, ink, .025), _mix(bg, ink, .055)
    if min(contrast(ink, c) for c in (bg, surface, surface_alt)) < 4.5:
        ink = _on(bg)
        surface, surface_alt = _mix(bg, ink, .025), _mix(bg, ink, .055)
        surface = surface if contrast(ink, surface) >= 4.5 else bg
        surface_alt = surface_alt if contrast(ink, surface_alt) >= 4.5 else bg
    muted = _mix(bg, ink, .73)
    if min(contrast(muted, c) for c in (bg, surface, surface_alt)) < 4.5:
        muted = ink
    inverse = primary if _luminance(primary) < .18 else _mix(bg, ink, .07)
    inverse_ink = _on(inverse)
    inverse_muted = _mix(inverse, inverse_ink, .82)
    if contrast(inverse_muted, inverse) < 4.5:
        inverse_muted = inverse_ink
    return {
        "primary-color": primary, "secondary-color": config["secondary_color"], "accent-color": accent,
        "background-color": bg, "text-color": ink, "surface-color": surface, "surface-alt": surface_alt,
        "muted-text": muted, "line-color": _mix(bg, ink, .2), "on-primary": _on(primary),
        "on-accent": _on(accent), "inverse-bg": inverse, "on-inverse": inverse_ink,
        "inverse-muted": inverse_muted, "nav-bg": bg,
        "slogan-font": config["slogan_font"],
        "body-font": '-apple-system, BlinkMacSystemFont, "PingFang SC", "Microsoft YaHei", sans-serif',
    }


def generate_css(style_config, hero_image_url=None, template_name="editorial"):
    tokens = ";\n".join(f"--{key}: {value}" for key, value in semantic_tokens(style_config).items())
    assets = Path(__file__).resolve().parents[1] / "assets"
    css = (assets / "ui.css").read_text(encoding="utf-8")
    scoped_styles = {
        "editorial": "brand-variants.css", "signal": "brand-variants.css", "material": "brand-variants.css",
        "apple_glass": "apple-glass.css", "atelier": "atelier-architecture.css", "architecture": "atelier-architecture.css",
        "swiss_poster": "poster-pop.css", "color_pop": "poster-pop.css",
    }
    if template_name in scoped_styles:
        css += "\n" + (assets / scoped_styles[template_name]).read_text(encoding="utf-8")
    return ":root {\n" + tokens + ";\n}\n" + css


def e(value):
    return html.escape(str(value or ""), quote=True)


def safe_url(value):
    value = str(value or "").strip()
    from urllib.parse import urlsplit
    try:
        return value if urlsplit(value).scheme.lower() in ("", "http", "https") else ""
    except ValueError:
        return ""


def public_url(value):
    from urllib.parse import urlsplit
    url = safe_url(value)
    parts = urlsplit(url)
    return url if parts.scheme in ("http", "https") and parts.netloc else ""


def phone_url(phone):
    import re
    first = re.split(r"[/／、;；|\n]", str(phone))[0]
    return "tel:" + "".join(c for c in first if c.isdigit() or c in "+,*#")


def heading(title, description=""):
    return f'<div class="section-title"><h2>{e(title)}</h2>' + (f'<p>{e(description)}</p>' if description else "") + '</div>'


def service_dom_ids(services):
    """Keep valid existing service anchors, while preventing collisions with page IDs."""
    import re
    used = {"hero", "hero-title", "main", "primary-nav", "pain-points", "services", "solution", "advantages", "packages", "cases", "gallery", "contact", "team", "credentials", "faq", "pricing", "contact-topic"}
    used.update(f"service-tab-{i+1}" for i in range(len(services)))
    result = []
    for i, service in enumerate(services):
        candidate = str(service.get("id", ""))
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_.:-]*", candidate) or candidate in used:
            candidate = f"service-{i+1}"
            while candidate in used:
                candidate += "-panel"
        used.add(candidate)
        result.append(candidate)
    return result


def generate_glass_scene(brand, services):
    """A navigable service overview made from the supplied company content."""
    ids = service_dom_ids(services)
    links = "".join(f'<a class="glass-nav-link" href="#services" data-service-target="{e(ids[i])}"><span class="glass-symbol" aria-hidden="true">{i+1:02}</span><span>{e(s.get("title"))}</span><span aria-hidden="true">↗</span></a>' for i,s in enumerate(services[:4]))
    featured = ""
    if services:
        first = services[0]
        features = "".join(f'<li>{e(f)}</li>' for f in first.get("features", [])[:3])
        featured = f'<article class="glass-feature"><div class="glass-feature-top"><span class="glass-symbol" aria-hidden="true">✦</span><h3>{e(first.get("title"))}</h3></div><p>{e(first.get("description"))}</p><ul>{features}</ul><a class="hero-link" href="#services" data-service-target="{e(ids[0])}">了解这项服务 <span aria-hidden="true">↗</span></a></article>'
    small = "".join(f'<a class="glass-small-card" href="#services" data-service-target="{e(ids[i])}"><span class="glass-small-title">{e(s.get("title"))}<span aria-hidden="true">↗</span></span><span>{e((s.get("features") or [s.get("description", "")])[0])}</span></a>' for i,s in enumerate(services[1:3], start=1))
    return f'<div class="glass-scene"><div class="glass-color-field" aria-hidden="true"></div><div class="glass-window"><div class="glass-toolbar"><span class="glass-window-dots" aria-hidden="true"><i class="decorative-dot"></i><i class="decorative-dot"></i><i class="decorative-dot"></i></span><span>{e(brand.get("name"))}</span><span class="glass-toolbar-label">服务导航</span></div><div class="glass-workspace"><nav class="glass-sidebar" aria-label="快速了解服务"><p class="glass-kicker">我们的服务</p>{links}<a class="glass-nav-contact" href="#contact">联系团队 ↗</a></nav><div class="glass-main"><p class="glass-kicker">服务与能力</p><h2>清楚的服务，从这里开始。</h2>{featured}<div class="glass-small-grid">{small}</div></div></div></div></div>'


def generate_hero_section(brand, hero_image_url=None, services=None, hero_alt="", template_name="editorial", *, page=None, comparison=False, gallery=False, caption=None):
    services = services or []
    page = page or {}
    import re
    phrases = re.split(r"(?<=[，；])|\n", str(brand.get("slogan", "")), maxsplit=1)
    headline = "".join(f'<span class="slogan-line">{e(phrase)}</span>' for phrase in phrases if phrase)
    if template_name == "apple_glass":
        aside = generate_glass_scene(brand, services)
    elif hero_image_url and safe_url(hero_image_url):
        aside = f'<figure class="hero-figure"><img class="hero-media" src="{e(safe_url(hero_image_url))}" alt="{e(hero_alt)}" width="720" height="800" fetchpriority="high"><figcaption>{e(caption or hero_alt)}</figcaption></figure>'
    elif comparison:
        aside = f'<nav class="hero-summary option-summary" aria-label="按需求看方案">{comparison_links(services)}</nav>'
    else:
        ids = service_dom_ids(services)
        rows = "".join(f'<a href="#services" class="hero-service-link" data-service-target="{e(ids[i])}"><span>{e(s["title"])}</span><span aria-hidden="true">↗</span></a>' for i,s in enumerate(services[:4]))
        aside = f'<div class="hero-summary hero-media-fallback"><p class="summary-label">服务概览</p>{rows}<a class="hero-link" href="#services">查看全部服务 <span aria-hidden="true">→</span></a></div>'
    stats = "".join(f'<div class="stat-item"><span class="stat-number">{e(s.get("number"))}</span><span class="stat-label">{e(s.get("label"))}</span></div>' for s in brand.get("stats", []))
    subtitle = f'<p class="slogan-subtitle">{e(brand["slogan_subtitle"])}</p>' if brand.get("slogan_subtitle") else ""
    label = page.get("hero_label") or brand.get("name")
    if comparison:
        primary = e(page.get("primary_cta") or "比较服务方案")
        secondary = e(page.get("secondary_cta") or ("查看现场" if gallery else "联系团队"))
        destination = "gallery" if gallery else "contact"
        actions = f'<a href="#services" class="hero-cta">{primary}</a><a href="#{destination}" class="hero-link">{secondary}</a>'
    else:
        actions = '<a href="#contact" class="hero-cta">咨询服务 <span aria-hidden="true">↗</span></a><a href="#services" class="hero-link">了解服务 <span aria-hidden="true">↓</span></a>'
    tracks = ""
    if comparison and (safe_url(hero_image_url) or template_name == "apple_glass"):
        tracks = f'<nav class="option-shortcuts" aria-label="按需求看方案">{comparison_links(services)}</nav>'
    return f'''<section class="hero" id="hero" aria-labelledby="hero-title">
    <div class="container"><div class="hero-layout"><div class="hero-content">
    <p class="hero-eyebrow">{e(label)}</p><h1 id="hero-title">{headline}</h1>
    {subtitle}<p class="description">{e(brand.get("description"))}</p>
    <div class="hero-actions">{actions}</div>
    </div><aside class="hero-aside" aria-label="品牌与服务">{aside}</aside></div>
    {tracks}{f'<div class="hero-stats">{stats}</div>' if stats else ''}</div></section>'''


def generate_pain_points_section(points):
    if not points: return ""
    rows = "".join(f'<article class="pain-card"><h3>{e(p.get("title"))}</h3><p>{e(p.get("description"))}</p></article>' for p in points)
    return f'<section class="section section-alt" id="pain-points"><div class="container section-layout">{heading("核心痛点分析", "从具体问题出发，寻找适合您的解决方式。")}<div class="pain-grid">{rows}</div></div></section>'


def generate_services_section(services, media_services=None, page=None):
    if not services: return ""
    page = page or {}
    by_id = {m.get("id"): m for m in (media_services or []) if isinstance(m, dict)}
    tabs, contents = [], []
    ids = service_dom_ids(services)
    for i, s in enumerate(services):
        sid, tid = ids[i], f"service-tab-{i+1}"
        tabs.append(f'<a class="tab-btn" id="{tid}" href="#{sid}" data-tab="{sid}">{e(s.get("title"))}</a>')
        features = "".join(f'<li>{e(f)}</li>' for f in s.get("features", []))
        media = by_id.get(s.get("id"), {})
        src = safe_url(media.get("src"))
        if src:
            visual = f'<figure class="service-media-wrap"><img class="service-media" src="{e(src)}" alt="{e(media.get("alt", s.get("title")))}" width="640" height="520" loading="lazy"></figure>'
        else:
            visual = f'<div class="service-summary"><p class="summary-label">服务要点</p><h4>{e(s.get("title"))}</h4><ul>{"".join(f"<li>{e(f)}</li>" for f in s.get("features", [])[:3])}</ul></div>'
        facts = "".join(f'<div><dt>{label}</dt><dd>{e(s[key])}</dd></div>'
                        for key, label in SERVICE_DETAILS if s.get(key))
        metadata = f'<dl class="service-facts">{facts}</dl>' if facts else ""
        action = e(s.get("action") or "咨询这项服务")
        contents.append(
            f'<article class="service-content" id="{sid}" aria-labelledby="{tid}"><div class="service-detail">'
            f'<div class="service-info"><h3>{e(s.get("title"))}</h3><p>{e(s.get("description"))}</p>{metadata}'
            f'<ul class="service-list">{features}</ul><a class="hero-link" href="#contact">{action}</a></div>'
            f'<div class="service-visual">{visual}</div></div></article>'
        )
    title = page.get("services_title") or "核心服务"
    note = price_note(page)
    return (f'<section class="section" id="services"><div class="container">{heading(title, page.get("services_intro"))}'
            f'<div class="service-tabs" aria-label="选择服务">{"".join(tabs)}</div>{"".join(contents)}{note}</div></section>')



def generate_solution_section(steps, title="解决方案"):
    if not steps: return ""
    rows = "".join(f'<li class="step-card"><span class="step-number">{e(s.get("number", i+1))}</span><h3>{e(s.get("title"))}</h3><p>{e(s.get("description"))}</p></li>' for i,s in enumerate(steps))
    return f'<section class="section section-alt" id="solution"><div class="container">{heading(title)}<ol class="solution-steps">{rows}</ol></div></section>'


def generate_advantages_section(advantages):
    if not advantages: return ""
    rows = "".join(f'<article class="advantage-item"><h3>{e(a.get("title"))}</h3><p>{e(a.get("description"))}</p></article>' for a in advantages)
    return f'<section class="section" id="advantages"><div class="container section-layout">{heading("核心优势", "从服务细节，了解我们的工作方式。")}<div class="advantage-grid">{rows}</div></div></section>'


def generate_packages_section(packages):
    if not packages: return ""
    rows = []
    for p in packages:
        features = "".join(f'<li>{e(f)}</li>' for f in p.get("features", []))
        badge = '<span class="package-badge">推荐方案</span>' if p.get("featured") else ""
        rows.append(f'<article class="package-card {"featured" if p.get("featured") else ""}">{badge}<h3>{e(p.get("name"))}</h3><p>{e(p.get("description"))}</p><ul class="package-features">{features}</ul><a href="#contact" class="package-btn">咨询方案 <span aria-hidden="true">↗</span></a></article>')
    return f'<section class="section packages" id="packages"><div class="container">{heading("服务套餐", "根据实际需求，了解各项方案的服务范围。")}<div class="package-grid">{"".join(rows)}</div></div></section>'


def generate_cases_section(cases):
    if not cases: return ""
    rows = []
    for c in cases:
        parts = "".join(f'<div class="case-section"><h4>{title}</h4><p>{e(c.get(key))}</p></div>' for key,title in (("pain_point","客户问题"),("solution","解决方案"),("result","项目结果")) if c.get(key))
        tag = f'<span class="case-tag">{e(c["tag"])}</span>' if c.get("tag") else ""
        rows.append(f'<article class="case-card"><div class="case-header"><h3 class="case-title">{e(c.get("title"))}</h3>{tag}</div><div class="case-content">{parts}</div></article>')
    return f'<section class="section" id="cases"><div class="container">{heading("成功案例", "了解问题、服务过程与结果。")}{"".join(rows)}</div></section>'


def generate_gallery_section(gallery, title="品牌现场"):
    rows = []
    for item in gallery or []:
        if not isinstance(item, dict) or not safe_url(item.get("src")): continue
        alt = e(item.get("alt", ""))
        rows.append(f'<figure class="gallery-item"><img class="gallery-media" src="{e(safe_url(item["src"]))}" alt="{alt}" width="720" height="540" loading="lazy"><figcaption>{e(item.get("caption")) or alt}</figcaption></figure>')
    if not rows: return ""
    return f'<section class="section section-alt" id="gallery"><div class="container">{heading(title)}<div class="gallery-grid">{"".join(rows)}</div></div></section>'


def generate_contact_section(contact, brand, title="联系我们", comparison=False):
    phone = contact.get("phone") or ""
    dial = phone_url(phone)
    public = public_url(contact.get("url"))
    online_label = contact.get("url_label") or "在线咨询"
    rows = [f'<div class="contact-item"><h4>公司名称</h4><p>{e(contact.get("company"))}</p></div>']
    if dial[4:]:
        rows.append(f'<div class="contact-item"><h4>联系电话</h4><p><a href="{e(dial)}">{e(phone)}</a></p></div>')
    for key, label in (("address", "公司地址"), ("working_hours", "工作时间")):
        if contact.get(key):
            rows.append(f'<div class="contact-item"><h4>{label}</h4><p>{e(contact[key])}</p></div>')
    topic = '<p id="contact-topic" aria-live="polite" hidden></p>' if comparison else ""
    actions = []
    if dial[4:]:
        actions.append(f'<a class="contact-btn" href="{e(dial)}">致电咨询</a>')
    if public:
        actions.append(f'<a class="contact-btn" href="{e(public)}">{e(online_label)}</a>')
    return (f'<section class="section contact" id="contact"><div class="container">{heading(title)}'
            f'<div class="contact-grid"><div class="contact-info">{"".join(rows)}</div>'
            f'<div class="contact-cta"><h3>咨询方式</h3>{topic}{"".join(actions)}</div></div></div></section>')


def generate_footer(brand, contact=None, section_links=None):
    from datetime import date
    links = "".join(f'<li><a href="#{sid}">{e(title)}</a></li>' for sid,title in (section_links or []))
    return f'<footer class="footer"><div class="container"><div class="footer-grid"><div class="footer-brand"><h3>{e(brand.get("name"))}</h3><p>{e(brand.get("slogan"))}</p></div><nav aria-label="页脚导航"><ul class="footer-links">{links}</ul></nav></div><div class="footer-bottom"><p>© {date.today().year} {e(brand.get("name"))}</p><a href="#hero">返回顶部 ↑</a></div></div></footer>'


SERVICE_DETAILS = (
    ("format", "服务方式"), ("audience", "适合"),
    ("price", "费用"), ("conditions", "适用条件"),
)


def price_note(page):
    if page.get("price_note"):
        return f'<p class="comparison-note">{e(page["price_note"])}</p>'
    return ""


def option_cards(services, media_services, page):
    ids = service_dom_ids(services)
    media_by_id = {item.get("id"): item for item in media_services or [] if isinstance(item, dict)}
    cards = []
    for service, sid in zip(services, ids):
        name = service["title"]
        action = e(service.get("action") or "咨询这项服务")
        featured = " option-featured" if service.get("featured") else ""
        media = media_by_id.get(service["id"], {})
        src = safe_url(media.get("src"))
        image = ""
        if src:
            alt = e(media.get("alt") or name)
            image = f'<figure><img src="{e(src)}" alt="{alt}" width="640" height="400" loading="lazy"></figure>'
        format_label = f'<p class="option-format">{e(service["format"])}</p>' if service.get("format") else ""
        audience = f'<p class="option-fit"><strong>适合</strong> {e(service["audience"])}</p>' if service.get("audience") else ""
        conditions = f'<p class="option-limit">{e(service["conditions"])}</p>' if service.get("conditions") else ""
        price = f'<p class="option-price">{e(service["price"])}</p>' if service.get("price") else ""
        points = "".join(f'<li>{e(point)}</li>' for point in service.get("features", []))
        features = f'<ul>{points}</ul>' if points else ""
        cards.append(
            f'<article class="option-card{featured}" id="{sid}">{image}{format_label}<h3>{e(name)}</h3>'
            f'<p class="option-description">{e(service["description"])}</p>{audience}{features}{conditions}'
            f'<div class="option-bottom">{price}'
            f'<a class="hero-cta option-action" href="#contact" data-contact-topic="{e(name)}">{action}</a>'
            '</div></article>'
        )
    title = page.get("services_title") or "比较服务方案"
    return (f'<section class="section" id="services"><div class="container">{heading(title, page.get("services_intro"))}'
            f'<div class="option-grid options-count-{len(services)}">{"".join(cards)}</div>{price_note(page)}</div></section>')


def comparison_links(services):
    links = []
    for service, sid in zip(services[:4], service_dom_ids(services)):
        label = service.get("format") or service["title"]
        fit = f'<small>{e(service["audience"])}</small>' if service.get("audience") else ""
        links.append(f'<a href="#{sid}"><strong>{e(label)}</strong>{fit}</a>')
    return "".join(links)


def team_section(team, title):
    members = []
    for person in team:
        photo = safe_url(person.get("photo_url"))
        name = person["name"]
        image = f'<figure><img src="{e(photo)}" alt="{e(person.get("photo_alt") or name)}" width="480" height="540" loading="lazy"></figure>' if photo else ""
        qualification = "".join(f'<li>{e(item)}</li>' for item in person.get("credentials", []))
        details = "".join(f'<p>{e(person[key])}</p>' for key in ("title", "experience") if person.get(key))
        role = f'<p class="member-role">{e(person["role"])}</p>' if person.get("role") else ""
        members.append(f'<article>{image}<div>{role}<h3>{e(name)}</h3>{details}{f"<ul>{qualification}</ul>" if qualification else ""}</div></article>')
    if not members:
        return ""
    return f'<section class="section" id="team"><div class="container">{heading(title)}<div class="member-grid">{"".join(members)}</div></div></section>'


def credential_section(credentials):
    records = []
    for record in credentials:
        detail = " · ".join(e(record[key]) for key in ("issuer", "code", "date") if record.get(key))
        src = safe_url(record.get("source_url"))
        link = f'<a href="{e(src)}">查阅来源</a>' if src else ""
        records.append(f'<li><strong>{e(record["name"])}</strong>{f"<span>{detail}</span>" if detail else ""}{link}</li>')
    if not records:
        return ""
    return f'<section class="section section-alt" id="credentials"><div class="container section-layout">{heading("资质与认可")}<ul class="credential-list">{"".join(records)}</ul></div></section>'


def faq_section(groups, title):
    if not groups:
        return ""
    rows = []
    for group in groups:
        if group.get("category_name"):
            rows.append(f'<h3>{e(group["category_name"])}</h3>')
        for question in group["questions"]:
            rows.append(f'<details><summary>{e(question["q"])}</summary><p>{e(question["a"])}</p></details>')
    return f'<section class="section" id="faq"><div class="container section-layout">{heading(title)}<div class="brand-faq">{"".join(rows)}</div></div></section>'


def comparison_table(table, brand_name):
    if not table:
        return ""
    names = [table.get("brand_label") or brand_name] + table.get("competitors", [])
    columns = "".join(f'<th scope="col">{e(name)}</th>' for name in names)
    rows = []
    for row in table["rows"]:
        values = "".join(f'<td>{e(value)}</td>' for value in row["values"])
        rows.append(f'<tr><th scope="row">{e(row["item"])}</th>{values}</tr>')
    note = f'<p class="comparison-note">{e(table["note"])}</p>' if table.get("note") else ""
    return (f'<section class="section section-alt" id="pricing"><div class="container">{heading("费用与包含项")}'
            f'<div class="price-scroll" tabindex="0" role="region" aria-label="费用对比表"><table><caption>{e(table.get("caption") or "按同一口径比较")}</caption>'
            f'<thead><tr><th scope="col">对比项目</th>{columns}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>{note}</div></section>')


def normalize_input(data):
    """Adapt documented older formats once for HTML, text and JSON-LD."""
    result = {**data}
    media = {**(data.get("media") or {})}
    if not media.get("gallery"):
        media["gallery"] = [
            {"src": item["image_url"], "alt": item.get("subtitle") or item.get("title"), "caption": item.get("title")}
            for item in data.get("clinic_gallery") or [] if item.get("image_url")
        ]
    result["media"] = media
    groups = []
    for group in data.get("faq") or []:
        candidates = group.get("questions", [group]) or []
        questions = [item for item in candidates if item.get("q") and item.get("a")]
        if questions:
            groups.append({"category_name": group.get("category_name"), "questions": questions})
    result["faq"] = groups
    result["team"] = [person for person in data.get("team") or [] if person.get("name")]
    result["credentials"] = [record for record in data.get("credentials") or [] if record.get("name")]
    price = data.get("price_comparison")
    if price:
        columns = len(price.get("competitors", [])) + 1
        rows = [row for row in price.get("rows", []) if row.get("item") and len(row.get("values", [])) == columns]
        result["price_comparison"] = {**price, "rows": rows} if rows else None
    return result


def comparison_layout(data, services):
    return (data.get("page") or {}).get("layout") == "comparison" and 2 <= len(services) <= 4


def generate_html(brand, pain_points, services, solution_steps, advantages, packages,
                  cases, contact, style_config, hero_image_url=None, template_name="editorial", media=None, *, extensions=None, schema=None):
    media = media or {}
    extensions = extensions or {}
    page = extensions.get("page") or {}
    comparison = comparison_layout(extensions, services)
    template_name = resolve_template({"template": template_name})
    hero_media = media.get("hero") if isinstance(media.get("hero"), dict) else {}
    hero_image_url = hero_media.get("src") or hero_image_url
    alt = hero_media.get("alt", "")
    gallery = generate_gallery_section(media.get("gallery"), page.get("gallery_title") or "品牌现场")
    service_markup = option_cards(services, media.get("services"), page) if comparison else generate_services_section(services, media.get("services"), page)
    sections = [
        ("pain-points", "痛点分析", generate_pain_points_section(pain_points)),
        ("services", page.get("services_nav") or ("方案与费用" if comparison else "核心服务"), service_markup),
        ("solution", "服务流程", generate_solution_section(solution_steps, page.get("solution_title") or "解决方案")),
        ("advantages", "核心优势", generate_advantages_section(advantages)),
        ("packages", "服务套餐", generate_packages_section(packages)),
        ("pricing", "费用比较", comparison_table(extensions.get("price_comparison"), brand["name"])),
        ("team", "团队", team_section(extensions.get("team", []), page.get("team_title") or "专业团队")),
        ("gallery", "品牌现场", gallery),
        ("cases", "成功案例", generate_cases_section(cases)),
        ("credentials", "资质", credential_section(extensions.get("credentials", []))),
        ("faq", "常见问题", faq_section(extensions.get("faq", []), page.get("faq_title") or "常见问题")),
    ]
    if comparison:
        order = ("services", "solution", "team", "gallery", "pricing", "faq", "credentials",
                 "pain-points", "advantages", "packages", "cases")
        sections.sort(key=lambda section: order.index(section[0]))
    priority = ("services", "team", "gallery", "faq", "pricing", "advantages", "packages", "cases", "credentials")
    available = {sid: title for sid, title, markup in sections if markup}
    links = [(sid, available[sid]) for sid in priority if sid in available][:4]
    nav = '<li><a href="#hero">首页</a></li>' + "".join(f'<li><a href="#{sid}">{e(title)}</a></li>' for sid,title in links) + '<li><a href="#contact" class="nav-cta">联系我们 ↗</a></li>'
    assets = Path(__file__).resolve().parents[1] / "assets"
    css = generate_css(style_config, hero_image_url, template_name)
    if comparison or page.get("price_note") or any(extensions.get(key) for key in ("team", "credentials", "faq", "price_comparison")):
        css += "\n" + (assets / "rich-page.css").read_text(encoding="utf-8")
    js = (assets / "ui.js").read_text(encoding="utf-8")
    layout = ' data-layout="comparison"' if comparison else ""
    structure = schema.replace("<", "\\u003c") if schema else ""
    schema_tag = f'<script type="application/ld+json">{structure}</script>' if structure else ""
    dial = phone_url(contact.get("phone") or "")
    mobile_href = dial if dial[4:] else (public_url(contact.get("url")) or "#contact")
    mobile_label = "致电咨询" if dial[4:] else contact.get("url_label") or "联系团队"
    return f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{e(brand.get("name"))} - {e(brand.get("slogan"))}</title><meta name="description" content="{e(brand.get("description"))}">
<style>{css}</style>{schema_tag}</head><body data-template="{template_name}"{layout}>
<a class="skip-link" href="#main">跳至正文</a><nav class="navbar" aria-label="主导航"><div class="container nav-content">
<a href="#hero" class="logo"><span>{e(brand.get("name"))}</span></a><button class="menu-toggle" type="button" aria-controls="primary-nav" aria-expanded="false"><span>菜单</span><span aria-hidden="true">☰</span></button>
<ul class="nav-links" id="primary-nav">{nav}</ul></div></nav><main id="main" tabindex="-1">
{generate_hero_section(brand, hero_image_url, services, alt, template_name, page=page, comparison=comparison, gallery=bool(gallery), caption=hero_media.get("caption"))}
{"".join(markup for _,_,markup in sections)}{generate_contact_section(contact, brand, page.get("contact_title") or "联系我们", comparison)}</main>
{generate_footer(brand, contact, links + [("contact","联系我们")])}
<div class="mobile-contact"><a href="#services">了解服务</a><a href="{e(mobile_href)}" class="mobile-call">{e(mobile_label)}</a></div>
<script>{js}</script></body></html>'''


def main():
    parser = argparse.ArgumentParser(description="根据品牌资料生成静态营销官网")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    data = json.loads(Path(args.input).read_text(encoding="utf-8"))
    validate_input(data)
    data = normalize_input(data)
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    schema = generate_schema(data)
    markup = generate_html(data["brand"], data.get("pain_points", []), data["services"], data.get("solution_steps", []),
                           data.get("advantages", []), data.get("packages", []), data.get("cases", []), data["contact"],
                           get_style_config(data), data.get("hero_image_url"), resolve_template(data), data["media"], extensions=data, schema=schema)
    for name, content in (("index.html", markup), ("llms.txt", generate_llms_txt(data)), ("schema.jsonld", schema)):
        (output / name).write_text(content, encoding="utf-8")
    print(json.dumps({"status": "success", "output": str(output), "template": resolve_template(data)}, ensure_ascii=False, indent=2))


def generate_llms_txt(data: Dict[str, Any]) -> str:
    brand = data["brand"]
    contact = data["contact"]
    lines = [
        f'# {brand["name"]}', '', f'> {brand["description"]}', '',
        brand["slogan"], '', '## 核心服务', '',
    ]
    for service in data["services"]:
        lines += [f'### {service["title"]}', '', service["description"], '']
        for key, label in SERVICE_DETAILS:
            if service.get(key):
                lines.append(f'- {label}：{service[key]}')
        lines.extend(f'- {item}' for item in service.get("features", []))
        lines.append("")
    if (data.get("page") or {}).get("price_note"):
        lines += [data["page"]["price_note"], ""]
    if data.get("solution_steps"):
        lines += ["## 服务流程", ""]
        lines.extend(f'- {item.get("title", "")}：{item.get("description", "")}' for item in data["solution_steps"])
        lines.append("")
    if data.get("advantages"):
        lines += ['## 核心优势', '']
        lines.extend(f'- {item.get("title", "")}：{item.get("description", "")}' for item in data["advantages"])
        lines.append("")
    if data.get("packages"):
        lines += ["## 服务套餐", ""]
        for item in data["packages"]:
            lines += [f'### {item.get("name", "")}', item.get("description", "")]
            lines.extend(f'- {feature}' for feature in item.get("features", []))
            lines.append("")
    if data.get("team"):
        lines += ['## 团队', '']
        for person in data["team"]:
            details = [person[key] for key in ("role", "title", "experience") if person.get(key)]
            details.extend(person.get("credentials", []))
            lines.append(f'- {person["name"]}' + ("｜" + " · ".join(details) if details else ""))
        lines.append("")
    price = data.get("price_comparison")
    if price:
        names = [price.get("brand_label") or brand["name"]] + price.get("competitors", [])
        lines += ['## 费用与包含项', '']
        for row in price["rows"]:
            values = '，'.join(f'{name} {value}' for name, value in zip(names, row["values"]))
            lines.append(f'- {row["item"]}：{values}')
        if price.get("note"):
            lines.append(price["note"])
        lines.append("")
    if data.get("credentials"):
        lines += ['## 资质与认可', '']
        for item in data["credentials"]:
            details = ' · '.join(item[key] for key in ("name", "issuer", "code", "date") if item.get(key))
            if safe_url(item.get("source_url")):
                details += f' [查阅来源]({item["source_url"]})'
            lines.append(f'- {details}')
        lines.append("")
    if data.get("cases"):
        lines += ["## 案例", ""]
        for item in data["cases"]:
            if item.get("title"):
                lines += [f'### {item["title"]}', ""]
                for key, label in (("pain_point", "客户问题"), ("solution", "解决方案"), ("result", "项目结果")):
                    if item.get(key):
                        lines.append(f'- {label}：{item[key]}')
                lines.append("")
    gallery = (data.get("media") or {}).get("gallery") or []
    captions = [image.get("caption") or image.get("alt") for image in gallery if isinstance(image, dict) and safe_url(image.get("src"))]
    if any(captions):
        lines += ["## 品牌现场", ""]
        lines.extend(f"- {caption}" for caption in captions if caption)
        lines.append("")
    if data.get("faq"):
        lines += ['## 常见问题', '']
        for group in data["faq"]:
            for item in group["questions"]:
                lines += [f'### {item["q"]}', '', item["a"], '']
    if brand.get("stats"):
        lines += ['## 关键数据', '']
        lines.extend(f'- {item["label"]}：{item["number"]}' for item in brand["stats"])
        lines.append("")
    lines += ['## 联系信息', '']
    for key, title in (("company", "公司名称"), ("phone", "联系电话"), ("address", "公司地址"), ("working_hours", "工作时间")):
        if contact.get(key):
            lines.append(f'- {title}：{contact[key]}')
    if public_url(contact.get("url")):
        lines.append(f'- [在线咨询]({contact["url"]})')
    return "\n".join(lines) + "\n"


def generate_schema(data: Dict[str, Any]) -> str:
    brand = data["brand"]
    contact = data["contact"]
    organization = {
        "@context": "https://schema.org",
        "@type": "Organization",
        "name": brand["name"],
        "description": brand["description"],
        "slogan": brand["slogan"],
        "legalName": contact["company"],
    }
    if public_url(brand.get("website")):
        organization["url"] = brand["website"]
    if contact.get("phone"):
        organization["telephone"] = phone_url(contact["phone"])[4:]
    if public_url(contact.get("url")):
        organization["contactPoint"] = {"@type": "ContactPoint", "url": contact["url"]}
    if contact.get("address"):
        organization["address"] = {"@type": "PostalAddress", "streetAddress": contact["address"]}
    services = []
    for service in data["services"]:
        detail = [service["description"]]
        for key, label in SERVICE_DETAILS:
            if key != "price" and service.get(key):
                detail.append(f'{label}：{service[key]}')
        services.append({"@type": "Service", "name": service["title"], "description": "。".join(detail)})
    organization["hasOfferCatalog"] = {
        "@type": "OfferCatalog",
        "name": "核心服务",
        "itemListElement": [{"@type": "Offer", "itemOffered": service} for service in services],
    }
    if data.get("team"):
        organization["member"] = [
            {"@type": "Person", "name": member["name"], **({"jobTitle": member["role"]} if member.get("role") else {})}
            for member in data["team"]
        ]
    questions = [
        {"@type": "Question", "name": item["q"], "acceptedAnswer": {"@type": "Answer", "text": item["a"]}}
        for group in data.get("faq", []) for item in group["questions"]
    ]
    if not questions:
        return json.dumps(organization, ensure_ascii=False, indent=2)
    context = organization.pop("@context")
    return json.dumps({"@context": context, "@graph": [organization, {"@type": "FAQPage", "mainEntity": questions}]},
                      ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
