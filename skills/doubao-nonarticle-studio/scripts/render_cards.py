#!/usr/bin/env python3
"""豆包抖音高清信息图集渲染器（默认 1080×1440 竖图 PNG）。

四级零门槛渲染链路：
1. Playwright（优先：若已安装，自动检测系统 Chrome/Edge/Chromium 并精确汇报字数溢出与对象名折行）
2. 零 pip 依赖系统浏览器 CLI（次选：直接调用本机自带 Chrome / Edge `--headless=new --screenshot`，无需安装任何第三方 Python 包！）
3. Pillow 简版兜底（若系统无 Chrome/Edge 但装了 Pillow + 中文字体）
4. 纯 HTML 降级输出（若以上均不可用，导出 HTML 并以退出码 2 提醒；绝不用 AI 生图或照片替代文字信息卡）

用法：
  python3 render_cards.py <cards.json> <输出图片目录> [--size 1080x1440]
"""
from __future__ import annotations

import glob
import hashlib
import html
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

W, H = 1080, 1440


def e(s: object) -> str:
    return html.escape(str(s if s is not None else "")).replace("\n", "<br>")


CSS = """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:%(w)dpx;height:%(h)dpx;background:%(bg)s;color:%(fg)s;overflow:hidden;
 font-family:"Noto Sans CJK SC","Source Han Sans SC","PingFang SC","Microsoft YaHei","Hiragino Sans GB",sans-serif}
#c{position:absolute;left:0;top:0;width:%(w)dpx;height:%(h)dpx;padding:64px 64px 96px;font-size:var(--fs,36px);line-height:1.5}
.hd{font-size:.72em;color:%(accent)s;font-weight:800;letter-spacing:1px;margin-bottom:.6em}
.ft{position:absolute;left:64px;right:64px;bottom:36px;font-size:24px;line-height:1.35;color:%(sub)s;display:flex;justify-content:space-between;gap:1em}
.ft span:first-child{flex:1}
h1{font-size:min(2.2em,92px);line-height:1.2;font-weight:900;margin-bottom:.35em}
h2{font-size:min(1.45em,66px);line-height:1.25;font-weight:900;margin-bottom:.5em}
.sub{color:%(sub)s;margin-bottom:.7em}
.note{color:%(sub)s;font-size:.78em;margin-top:.7em}
#in{display:flow-root}
#c.t-cover{display:flex;flex-direction:column;justify-content:center}
#c.t-cover .ln{font-size:1.08em;margin-bottom:.35em}
.names{margin-top:.6em}
.nm{display:block;font-weight:800;border-left:.22em solid %(accent)s;padding-left:.45em;margin-bottom:.3em}
.tier{margin-bottom:.55em;border-left:.28em solid %(accent)s;padding-left:.55em}
.tn{font-weight:900;color:%(accent)s}
.tn small{color:%(sub)s;font-weight:500;margin-left:.4em;font-size:.8em}
.row{display:flex;flex-wrap:wrap;column-gap:.6em;align-items:baseline}
.row b{font-weight:800}
.row .p{color:%(accent)s;font-weight:800;white-space:nowrap}
.row .t{color:%(sub)s}
.obj{border-bottom:2px dashed rgba(0,0,0,.12);padding:.45em 0}
.obj:last-child{border-bottom:none}
.on{font-size:1.12em;font-weight:900}
.on .tg{font-size:.78em;color:#fff;background:%(accent)s;border-radius:.3em;padding:.05em .4em;margin-left:.4em;font-weight:700}
.op{color:%(accent)s;font-weight:800}
.fd b{color:%(accent)s}
table{width:100%%;border-collapse:collapse;font-size:.86em;line-height:1.38}
th{background:%(accent)s;color:#fff;font-weight:800;padding:.4em .35em;text-align:left;vertical-align:top}
td{padding:.4em .35em;border-bottom:1px solid rgba(0,0,0,.12);vertical-align:top}
td:first-child{font-weight:800}
.blk{margin-bottom:.6em}
.blk .bn{font-weight:900;font-size:1.08em}
.pro b{color:#1a8f4c}.con b{color:#c0392b}
.vd{font-weight:800;color:%(accent)s}
.sec{margin-bottom:.5em}.sec .sn{font-weight:900;color:%(accent)s}
.sum{display:block;margin-bottom:.5em}
.sum>div{display:inline}
.sum .if{background:%(band)s;border-radius:.3em;padding:.05em .35em}
.sum .ar{color:%(accent)s;font-weight:900;margin:0 .3em}
.sum .th{font-weight:900}
.sum .why{display:block;font-weight:500;color:%(sub)s;font-size:.82em}
.st{margin-bottom:.4em}.st b{color:%(accent)s;margin-right:.4em}
.ln{margin-bottom:.22em}
.ln.band{background:%(band)s;color:%(accent)s;font-weight:900;border-radius:.3em;padding:.08em .4em;margin-top:.35em}
.ln.bul{padding-left:1em;text-indent:-1em}
.ln b{font-weight:900}
.ln .lb{color:%(accent)s;font-weight:800}
p{margin-bottom:.5em}
ul{padding-left:1.1em;margin-bottom:.4em}
"""

FIT = """
<script>
(function(){var c=document.getElementById('c');var b=document.getElementById('in');var fs=36;
var cs=getComputedStyle(c);var avail=c.clientHeight-parseFloat(cs.paddingTop)-parseFloat(cs.paddingBottom);
function over(){return b.getBoundingClientRect().height>avail+1;}
c.style.setProperty('--fs',fs+'px');
while(over()&&fs>24){fs-=1;c.style.setProperty('--fs',fs+'px');}
document.body.setAttribute('data-fs',fs);document.body.setAttribute('data-over',over()?'1':'0');
var w=0;document.querySelectorAll('#in b,.on,.bn').forEach(function(x){if(x.getClientRects().length>1)w++;});
document.body.setAttribute('data-wrap',w);})();
</script>
"""

ALIAS = {
    "tier": "tiers",
    "item": "objects",
    "proscons": "memo",
    "price": "prices",
    "criteria": "steps",
    "route": "steps",
    "note": "text",
}


def inline(s: object) -> str:
    txt = e(s)
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", txt)


def render_lines(lines: list, t: str = "") -> str:
    out: list[str] = []
    for raw in lines:
        l = str(raw)
        if t == "summary" and "→" in l and not l.startswith(("# ", "- ")):
            a, b = re.split(r"\s*→\s*", l, maxsplit=1)
            out.append(f'<div class="sum"><div class="if">{inline(a)}</div><div class="ar">→</div><div class="th">{inline(b)}</div></div>')
        elif l.startswith("# "):
            out.append(f'<div class="ln band">{inline(l[2:])}</div>')
        elif l[:2] in ("- ", "• "):
            out.append(f'<div class="ln bul">• {inline(l[2:])}</div>')
        else:
            m = re.match(r"^([^：:*]{1,8})[：:](.+)$", l)
            if m and not l.startswith("**"):
                out.append(f'<div class="ln"><span class="lb">{e(m.group(1))}：</span>{inline(m.group(2))}</div>')
            else:
                out.append(f'<div class="ln">{inline(l)}</div>')
    return "".join(out)


def body(c: dict) -> str:
    t = ALIAS.get(c.get("type", "text"), c.get("type", "text"))
    if t == "list":
        t = "table" if c.get("rows") else "objects"
    out: list[str] = []
    if c.get("title"):
        out.append(f'<h1>{e(c["title"])}</h1>' if t == "cover" else f'<h2>{e(c["title"])}</h2>')
    if c.get("subtitle"):
        out.append(f'<div class="sub">{e(c["subtitle"])}</div>')
    if t == "cover":
        names = c.get("names") or []
        if names:
            out.append('<div class="names">' + "".join(f'<span class="nm">{e(n)}</span>' for n in names) + "</div>")
    elif t == "tiers":
        for tr in c.get("tiers", []):
            rows = "".join(
                f'<div class="row"><b>{e(r.get("name"))}</b><span class="p">{e(r.get("price"))}</span><span class="t">{e(r.get("tag"))}</span></div>'
                for r in tr.get("rows", [])
            )
            note = f'<small>{e(tr.get("note"))}</small>' if tr.get("note") else ""
            out.append(f'<div class="tier"><div class="tn">{e(tr.get("name"))}{note}</div>{rows}</div>')
    elif t == "objects":
        for it in c.get("items", []):
            tg = f'<span class="tg">{e(it.get("tag"))}</span>' if it.get("tag") else ""
            pr = f'<div class="op">{e(it.get("price"))}</div>' if it.get("price") else ""
            fds = "".join(f'<div class="fd"><b>{e(k)}：</b>{e(v)}</div>' for k, v in it.get("fields", []))
            tx = f'<div>{e(it.get("text"))}</div>' if it.get("text") else ""
            out.append(f'<div class="obj"><div class="on">{e(it.get("name"))}{tg}</div>{pr}{tx}{fds}</div>')
    elif t in ("table", "rounds"):
        for line in c.get("intro", []):
            out.append(f"<p>• {e(line)}</p>")
        cols = c.get("cols") or (c.get("header") if isinstance(c.get("header"), list) else [])
        head = "".join(f"<th>{e(x)}</th>" for x in cols)
        rows = "".join("<tr>" + "".join(f"<td>{e(x)}</td>" for x in r) + "</tr>" for r in c.get("rows", []))
        if head or rows:
            out.append(f"<table>{'<tr>' + head + '</tr>' if head else ''}{rows}</table>")
        for v in c.get("verdict", []):
            out.append(f'<p class="vd" style="margin-top:.5em">{e(v)}</p>')
    elif t == "memo":
        for b in c.get("blocks", []):
            pro = f'<div class="pro"><b>优点：</b>{e(b.get("pros"))}</div>' if b.get("pros") else ""
            con = f'<div class="con"><b>缺点：</b>{e(b.get("cons"))}</div>' if b.get("cons") else ""
            vd = f'<div class="vd">{e(b.get("verdict"))}</div>' if b.get("verdict") else ""
            out.append(f'<div class="blk"><div class="bn">{e(b.get("name"))}</div>{pro}{con}{vd}</div>')
    elif t == "prices":
        for s in c.get("sections", []):
            lines_html = "".join(f"<div>{e(l)}</div>" for l in s.get("lines", []))
            out.append(f'<div class="sec"><div class="sn">{e(s.get("name"))}</div>{lines_html}</div>')
    elif t == "summary":
        for r in c.get("rows", []):
            why = f'<span class="why">{e(r.get("why"))}</span>' if r.get("why") else ""
            out.append(f'<div class="sum"><div class="if">{e(r.get("if"))}</div><div class="ar">→</div><div class="th">{e(r.get("then"))}{why}</div></div>')
    elif t == "steps":
        for k, s in enumerate(c.get("steps", []), 1):
            out.append(f'<div class="st"><b>{k:02d}</b>{e(s)}</div>')
    else:
        for p in c.get("paragraphs", []):
            out.append(f"<p>{e(p)}</p>")
    if c.get("lines"):
        out.append(render_lines(c["lines"], t))
    if c.get("note"):
        out.append(f'<div class="note">{e(c["note"])}</div>')
    return "".join(out)


def page(c: dict, spec: dict, theme: dict, i: int, n: int) -> str:
    css = CSS % dict(w=W, h=H, **theme)
    h = c["header"] if "header" in c and not isinstance(c.get("header"), list) else spec.get("header")
    hd = f'<div class="hd">{e(h)}</div>' if h else ""
    ft = f'<div class="ft"><span>{e(c.get("footer") or spec.get("footer") or "")}</span><span>{i}/{n}</span></div>'
    cls = ALIAS.get(c.get("type", "text"), c.get("type", "text"))
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body><div id="c" class="t-{cls}"><div id="in">{hd}{body(c)}</div></div>{ft}{FIT}</body></html>'


def find_system_browsers() -> list[str]:
    """跨 macOS / Windows / Linux 自动查找本机 Chrome / Edge / Chromium 路径。"""
    candidates: list[str] = []
    env_path = os.environ.get("GEO_BROWSER_PATH", "").strip()
    if env_path and os.path.isfile(env_path):
        candidates.append(env_path)
    local_app = os.environ.get("LOCALAPPDATA", "")
    prog_files = os.environ.get("PROGRAMFILES", r"C:\Program Files")
    prog_x86 = os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)")
    paths = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        os.path.join(prog_files, "Google", "Chrome", "Application", "chrome.exe"),
        os.path.join(prog_x86, "Google", "Chrome", "Application", "chrome.exe"),
        os.path.join(local_app, "Google", "Chrome", "Application", "chrome.exe") if local_app else "",
        os.path.join(prog_x86, "Microsoft", "Edge", "Application", "msedge.exe"),
        os.path.join(prog_files, "Microsoft", "Edge", "Application", "msedge.exe"),
        "/usr/bin/google-chrome",
        "/usr/bin/chromium",
        "/usr/bin/chromium-browser",
        "/usr/bin/microsoft-edge",
        "/opt/pw-browsers/chromium",
    ]
    for p in paths:
        if p and os.path.isfile(p) and p not in candidates:
            candidates.append(p)
    return candidates


def _launch_playwright_browser(p):
    base_args = ["--disable-gpu", "--disable-dev-shm-usage", "--font-render-hinting=none"]
    attempts = []
    for exe in find_system_browsers():
        attempts.append({"executable_path": exe, "args": base_args})
    attempts.extend([{"args": base_args}, {"channel": "chrome", "args": base_args}, {"channel": "msedge", "args": base_args}])
    last_err = None
    for kwargs in attempts:
        try:
            return p.chromium.launch(**kwargs)
        except Exception as ex:
            last_err = ex
    raise last_err or RuntimeError("未找到可用的 Chrome / Edge / Chromium 浏览器")


def render_playwright(pages: list[str], out: str) -> tuple[list[str], list[int], list[int]]:
    from playwright.sync_api import sync_playwright
    paths, over, wraps = [], [], []
    with sync_playwright() as p:
        b = _launch_playwright_browser(p)
        try:
            pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
            for k, h in enumerate(pages, 1):
                pg.set_content(h, wait_until="load")
                pg.evaluate("() => (document.fonts ? document.fonts.ready : Promise.resolve()).then(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))))")
                if pg.evaluate("document.body.getAttribute('data-over')") == "1":
                    over.append(k)
                if int(pg.evaluate("document.body.getAttribute('data-wrap')") or 0) > 0:
                    wraps.append(k)
                fp = os.path.join(out, f"{k:02d}.png")
                pg.screenshot(path=fp, clip={"x": 0, "y": 0, "width": W, "height": H})
                paths.append(fp)
        finally:
            b.close()
    return paths, over, wraps


def render_browser_cli(pages: list[str], out: str) -> list[str]:
    """零 pip 依赖：直接调用系统自带 Chrome / Edge 无头命令行截图输出高清 PNG。"""
    browsers = find_system_browsers()
    if not browsers:
        raise RuntimeError("未检测到系统 Chrome / Edge / Chromium")
    last_err: Exception | None = None
    for exe in browsers:
        try:
            paths: list[str] = []
            with tempfile.TemporaryDirectory(prefix="geo_cards_") as tmpdir:
                for k, h in enumerate(pages, 1):
                    html_path = Path(tmpdir) / f"{k:02d}.html"
                    html_path.write_text(h, encoding="utf-8")
                    out_png = os.path.abspath(os.path.join(out, f"{k:02d}.png"))
                    url = html_path.resolve().as_uri()
                    prof_dir = os.path.join(tmpdir, f"profile_{k}")
                    os.makedirs(prof_dir, exist_ok=True)
                    env = dict(os.environ)
                    if sys.platform != "win32":
                        env["HOME"] = prof_dir
                        env["XDG_CONFIG_HOME"] = prof_dir
                        env["XDG_CACHE_HOME"] = prof_dir
                    cmd = [
                        exe,
                        "--headless=new",
                        f"--user-data-dir={prof_dir}",
                        f"--crash-dumps-dir={prof_dir}",
                        "--disable-crash-reporter",
                        "--disable-gpu",
                        "--hide-scrollbars",
                        "--no-first-run",
                        "--no-default-browser-check",
                        f"--window-size={W},{H}",
                        "--force-device-scale-factor=1",
                        "--virtual-time-budget=2000",
                        f"--screenshot={out_png}",
                        url,
                    ]
                    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=30, env=env)
                    if proc.returncode != 0 or not os.path.isfile(out_png) or os.path.getsize(out_png) < 1000:
                        # Retry with legacy --headless flag for older Chrome/Edge
                        cmd[1] = "--headless"
                        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=30, env=env)
                    if not os.path.isfile(out_png) or os.path.getsize(out_png) < 1000:
                        raise RuntimeError(f"浏览器截图失败 (rc={proc.returncode}): {(proc.stderr or '')[:160]}")
                    paths.append(out_png)
            return paths
        except Exception as ex:
            last_err = ex
    raise last_err or RuntimeError("系统浏览器 CLI 渲染失败")


def flat_text(c: dict) -> list[str]:
    parts = [c.get("title", ""), c.get("subtitle", "")]
    parts += c.get("names", [])
    for tr in c.get("tiers", []):
        parts.append(tr.get("name", ""))
        parts += [" ".join(str(r.get(k, "")) for k in ("name", "price", "tag")) for r in tr.get("rows", [])]
    for it in c.get("items", []):
        parts.append(" ".join(str(it.get(k, "")) for k in ("name", "tag", "price", "text")))
        parts += [f"{k}：{v}" for k, v in it.get("fields", [])]
    parts += c.get("intro", [])
    if isinstance(c.get("header"), list) or c.get("cols"):
        parts.append(" | ".join(c.get("cols") or c["header"]))
    parts += [" | ".join(map(str, r)) for r in c.get("rows", []) if isinstance(r, list)]
    parts += c.get("verdict", [])
    for b in c.get("blocks", []):
        parts += [b.get("name", ""), "优点：" + str(b.get("pros", "")), "缺点：" + str(b.get("cons", "")), b.get("verdict", "")]
    for s in c.get("sections", []):
        parts += [s.get("name", "")] + s.get("lines", [])
    for r in c.get("rows", []):
        if isinstance(r, dict):
            parts.append(f"{r.get('if', '')} → {r.get('then', '')} {r.get('why', '')}")
    parts += c.get("steps", []) + c.get("paragraphs", []) + [str(x).replace("**", "").lstrip("# ") for x in c.get("lines", [])] + [c.get("note", "")]
    return [str(x) for x in parts if x]


def render_pillow(spec: dict, out: str) -> list[str]:
    from PIL import Image, ImageDraw, ImageFont
    env_font = os.environ.get("GEO_CJK_FONT", "")
    fp = env_font if env_font and os.path.exists(env_font) else None
    pats = [
        "/usr/share/fonts/**/NotoSansCJK*.tt*",
        "/usr/share/fonts/**/*SourceHanSans*",
        "/usr/share/fonts/**/wqy*.tt*",
        "/usr/share/fonts/**/*CJK*",
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/Hiragino Sans GB.ttc",
        "/System/Library/Fonts/STHeiti*.ttc",
        "/Library/Fonts/Arial Unicode.ttf",
        "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/msyh.ttf",
        "C:/Windows/Fonts/simhei.ttf",
    ]
    for pat in ([] if fp else pats):
        g = glob.glob(pat, recursive=True)
        if g:
            fp = g[0]
            break
    if not fp:
        raise RuntimeError("没有找到中文字体：请安装 Noto Sans CJK 或设置环境变量 GEO_CJK_FONT")
    paths: list[str] = []
    for k, c in enumerate(spec["cards"], 1):
        im = Image.new("RGB", (W, H), "#FFFFFF")
        d = ImageDraw.Draw(im)
        lines = flat_text(c)
        size = 34
        while size > 22:
            per = max(1, int((W - 128) / size))
            n = sum(max(1, -(-len(l) // per)) for l in lines)
            if n * size * 1.45 < H - 200:
                break
            size -= 2
        f = ImageFont.truetype(fp, size)
        y = 70
        per = max(1, int((W - 128) / size))
        for l in lines:
            while l:
                d.text((64, y), l[:per], font=f, fill="#1F1F1F")
                l = l[per:]
                y += int(size * 1.45)
        d.text((64, H - 64), f"{spec.get('footer', '')}   {k}/{len(spec['cards'])}", font=ImageFont.truetype(fp, 24), fill="#6B6B6B")
        p = os.path.join(out, f"{k:02d}.png")
        im.save(p)
        paths.append(p)
    return paths


def write_manifest(out: str, cards_path: str, paths: list[str], mode: str) -> None:
    with open(cards_path, "rb") as cf:
        cards_sha1 = hashlib.sha1(cf.read()).hexdigest()
    imgs = []
    for p in paths:
        with open(p, "rb") as pf:
            imgs.append({"file": os.path.basename(p), "sha1": hashlib.sha1(pf.read()).hexdigest()})
    man = {"tool": "render_cards.py", "mode": mode, "size": [W, H], "cards_sha1": cards_sha1, "images": imgs}
    with open(os.path.join(out, ".render.json"), "w", encoding="utf-8") as mf:
        json.dump(man, mf, ensure_ascii=False, indent=1)


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass
    if len(sys.argv) < 3:
        print(__doc__)
        return 1
    with open(sys.argv[1], encoding="utf-8-sig") as sf:
        spec = json.load(sf)
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    global W, H
    editorial = spec.get("layout") == "editorial"
    if "--size" in sys.argv:
        W, H = map(int, sys.argv[sys.argv.index("--size") + 1].lower().split("x"))
    elif editorial:
        W, H = 1440, 1920
    if editorial:
        from editorial_cards import render
        try:
            paths, mode = render(spec, out, W, H, render_browser_cli)
        except (KeyError, TypeError, ValueError, OSError, RuntimeError) as ex:
            print(f"精排出图未完成：{ex}", file=sys.stderr)
            return 2
        # 删除同一图集上一次渲染多出的编号页。
        for old in Path(out).glob("*.png"):
            if old.stem.isdecimal() and str(old) not in paths:
                old.unlink()
        write_manifest(out, sys.argv[1], paths, mode)
        print(f"精排图集已生成（{W}×{H}）：", *paths, sep="\n  ")
        return 0
    for f in (
        glob.glob(os.path.join(out, "*.png"))
        + glob.glob(os.path.join(out, "*.jpg"))
        + glob.glob(os.path.join(out, "*.html"))
        + glob.glob(os.path.join(out, ".render.json"))
    ):
        os.remove(f)
    theme = {"accent": "#2563EB", "bg": "#FFFFFF", "fg": "#1F1F1F", "sub": "#5C6470", "band": "#EFF6FF"}
    presets = {
        "blue": {"accent": "#2563EB", "band": "#EFF6FF"},
        "teal": {"accent": "#0F766E", "band": "#F0FDFA"},
        "green": {"accent": "#15803D", "band": "#F0FDF4"},
        "sage": {"accent": "#2F6B4F", "band": "#EDF5F0"},
        "rose": {"accent": "#BE185D", "band": "#FDF2F8"},
        "pink": {"accent": "#DB2777", "band": "#FDF2F8"},
        "amber": {"accent": "#B45309", "band": "#FFFBEB"},
        "orange": {"accent": "#C2410C", "band": "#FFF7ED"},
        "purple": {"accent": "#6D28D9", "band": "#F5F3FF"},
        "slate": {"accent": "#334155", "band": "#F1F5F9"},
    }
    raw_theme = spec.get("theme")
    if isinstance(raw_theme, dict):
        theme.update(raw_theme)
    elif isinstance(raw_theme, str) and raw_theme.strip().lower() in presets:
        theme.update(presets[raw_theme.strip().lower()])
    cards = spec["cards"]
    pages = [page(c, spec, theme, i, len(cards)) for i, c in enumerate(cards, 1)]
    counts = [
        len(re.findall(r"[\u4e00-\u9fff]", "".join(flat_text(c))))
        + len(re.findall(r"[A-Za-z0-9][A-Za-z0-9.\-+/]*", "".join(flat_text(c))))
        for c in cards
    ]

    # Tier 1: Playwright
    try:
        paths, over, wraps = render_playwright(pages, out)
        write_manifest(out, sys.argv[1], paths, "playwright")
        print("已生成（Playwright）：", *paths, sep="\n  ")
        print("每张卡字数：", counts, "（信息卡建议 200–350，组内中位不低于 200）")
        if over:
            print(f"注意：第 {over} 张字太多，最小字号仍放不下，请拆成两张或删减。")
        if wraps:
            print(f"提示：第 {wraps} 张有对象名被折成两行，缩短这一行（每行 ≤26 字）或把标签挪到下一行。")
        return 0
    except Exception as ex:
        print("Playwright 不可用，尝试零依赖系统浏览器 CLI：", ex)

    # Tier 2: Zero-pip System Chrome/Edge CLI
    try:
        paths = render_browser_cli(pages, out)
        write_manifest(out, sys.argv[1], paths, "browser_cli")
        print("已生成（系统浏览器无头直出，零 pip 依赖）：", *paths, sep="\n  ")
        print("每张卡字数：", counts, "（信息卡建议 200–350，组内中位不低于 200）")
        return 0
    except Exception as ex:
        print("系统浏览器 CLI 不可用，尝试 Pillow：", ex)

    # Tier 3: Pillow
    try:
        paths = render_pillow(spec, out)
        write_manifest(out, sys.argv[1], paths, "pillow")
        print("已生成（Pillow 简版）：", *paths, sep="\n  ")
        print("每张卡字数：", counts)
        return 0
    except Exception as ex:
        print("Pillow 也不可用：", ex)

    # Tier 4: Standalone HTML fallback
    for k, h in enumerate(pages, 1):
        with open(os.path.join(out, f"{k:02d}.html"), "w", encoding="utf-8") as hf:
            hf.write(h)
    print(
        f"出图失败：已输出 HTML 版（{W}×{H}），可在浏览器打开截图。"
        "严禁用生图模型或产品照片代替信息卡；交付时请在发布计划里注明「图片待出」。",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
