"""可独立阅读的图文卡。使用同一套排版坐标输出 PNG 或浏览器绘图稿。"""
from __future__ import annotations

import html
import os
import re
import tempfile
from functools import lru_cache
from pathlib import Path
from unicodedata import east_asian_width

WIDTH, HEIGHT = 720, 960
LEFT, RIGHT = 38, 682
PALETTES = {
    "clay": ("#943D29", "#F0E1D4", "#FFFBF4"),
    "teal": ("#12574E", "#DFEEEA", "#F8FBF8"),
    "indigo": ("#324E78", "#E4E9F1", "#FBFAF6"),
}
INK, MUTED, RULE = "#202B2A", "#485854", "#BDBDB1"
FONTS = {
    "body": ("Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC", "sans-serif"),
    "bold": ("Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC", "sans-serif"),
    "display": ("Songti SC", "SimSun", "Noto Serif CJK SC", "serif"),
}
CLOSING = "，。；：、！？）】》」”％）,.?!%"
OPENING = "（【《「“"
TOKEN = re.compile(r"[A-Za-z0-9]+(?:[.%-][A-Za-z0-9]+)*|.", re.DOTALL)


@lru_cache(maxsize=None)
def face(role, size):
    from PIL import ImageFont
    override = os.environ.get("GEO_CJK_FONT", "")
    candidates = [(override, 0)]
    if role == "display":
        candidates += [
            ("/System/Library/Fonts/Supplemental/Songti.ttc", 1),
            ("C:/Windows/Fonts/simsun.ttc", 0),
            ("/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc", 2),
        ]
    bold = role != "body"
    candidates += [
        ("/System/Library/Fonts/Hiragino Sans GB.ttc", 2 if bold else 0),
        ("C:/Windows/Fonts/" + ("msyhbd.ttc" if bold else "msyh.ttc"), 0),
        ("/usr/share/fonts/opentype/noto/NotoSansCJK-" + ("Bold" if bold else "Regular") + ".ttc", 2),
        ("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", 0),
    ]
    for path, index in candidates:
        if path and Path(path).is_file():
            return ImageFont.truetype(path, size, index=index)
    raise OSError("找不到中文字体，请用 GEO_CJK_FONT 指定本机中文字体")


@lru_cache(maxsize=8192)
def length(s, size, role):
    try:
        return face(role, size * 2).getlength(s) / 2
    except (ImportError, OSError):
        return size * sum(1 if east_asian_width(c) in "FWA" else .67 for c in s)


def wrap(value, size, role, width):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("标题、表格单元或证据文字为空")
    lines = []
    for paragraph in value.strip().splitlines():
        tokens = TOKEN.findall(paragraph)
        run = ""
        for word in tokens:
            if length(word, size, role) > width:
                raise ValueError(f"单个词超过栏宽，请缩短：{word}")
            if run and length(run + word, size, role) > width:
                carry = ""
                if (word in CLOSING or run[-1] in OPENING) and len(run) > 1:
                    carry, run = run[-1], run[:-1]
                lines.append(run.strip())
                run = carry
            run += word
        if run.strip():
            lines.append(run.strip())
    return lines


class Sheet:
    def __init__(self, palette):
        self.accent, self.tint, self.paper = PALETTES[palette]
        self.ops = []
        self.rect(0, 0, WIDTH, HEIGHT, self.paper)

    def rect(self, x, y, width, height, color):
        self.ops.append(("rect", x, y, width, height, color))

    def text(self, x, y, s, size, role="body", color=INK):
        self.ops.append(("text", x, y, s, size, role, color))

    def lines(self, x, y, lines, size, gap, role="body", color=INK):
        for line in lines:
            self.text(x, y, line, size, role, color)
            y += gap
        return y

    def paragraph(self, x, y, s, size, width, gap, role="body", color=INK):
        return self.lines(x, y, wrap(s, size, role, width), size, gap, role, color)


def sheet_for(spec, card, number, total):
    sheet = Sheet(spec.get("palette", "clay"))
    accent, tint = sheet.accent, sheet.tint
    width = RIGHT - LEFT
    header = card.get("header") or spec.get("header")
    if len(wrap(header, 17, "bold", width - 110)) != 1:
        raise ValueError("页眉过长")
    sheet.rect(LEFT, 32, 7, 21, accent)
    sheet.text(LEFT + 16, 33, header, 17, "bold")
    folio = f"{number:02d} / {total:02d}"
    sheet.text(RIGHT - length(folio, 16, "bold"), 34, folio, 16, "bold", accent)
    sheet.rect(LEFT, 68, width, 1, RULE)
    y = sheet.paragraph(LEFT, 90, card["title"], 46, width, 58, "display")
    y = sheet.paragraph(LEFT, y + 3, card["subtitle"], 21, width, 30, color=MUTED) + 20
    cols, rows = card["cols"], card["rows"]
    if len(cols) not in (2, 3) or not rows or any(len(r) != len(cols) for r in rows):
        raise ValueError("需要两至三列、列数相同的表头和数据行")
    widths = [146, width - 146] if len(cols) == 2 else [110, 263, width - 373]
    sheet.rect(LEFT, y, width, 42, INK)
    x = LEFT
    for col, w in zip(cols, widths):
        if len(wrap(col, 18, "bold", w - 18)) != 1:
            raise ValueError(f"列名太长：{col}")
        sheet.text(x + 10, y + 10, col, 18, "bold", "#FFFFFF")
        x += w
    y += 42
    # 为短表保留舒适的行距；证据较长时按实际行数增高。
    for idx, row in enumerate(rows):
        cells = [wrap(s, 21, "bold" if j == 0 else "body", w - 20) for j, (s,w) in enumerate(zip(row,widths))]
        row_h = max(57 if len(rows) > 4 else 78, 25 * max(map(len, cells)) + 16)
        if idx % 2 == 0:
            sheet.rect(LEFT, y, width, row_h, tint)
        x = LEFT
        for j, (lines, w) in enumerate(zip(cells, widths)):
            offset = (row_h - (len(lines)-1)*25 - 21)/2
            sheet.lines(x+10, y+offset, lines, 21, 25, "bold" if j==0 else "body", accent if j==0 else INK)
            x += w
        y += row_h
        sheet.rect(LEFT, y-1, width, 1, RULE)
    notes = card["notes"]
    if not 1 <= len(notes) <= 2:
        raise ValueError("表后放一至两个证据或核验要点")
    y += 24
    note_width = (width - 28) / 2 if len(notes) == 2 else width
    bottoms = []
    for i, note in enumerate(notes):
        x = LEFT + i*(note_width+28)
        sheet.rect(x, y, note_width, 3, accent)
        b = sheet.paragraph(x, y+13, note["title"], 23, note_width, 30, "bold")
        bottoms.append(sheet.paragraph(x, b+4, note["body"], 21, note_width, 30, color=MUTED))
    y = max(bottoms)
    footer = wrap(card.get("footer") or spec.get("footer"), 15, "body", width)
    footer_top = HEIGHT - 29 - 21 * len(footer)
    if card.get("takeaway"):
        tip = card["takeaway"]
        label = wrap(tip["title"], 17, "bold", width - 32)
        lines = wrap(tip["body"], 21, "body", width - 32)
        box_h = 23 + 24 * len(label) + 27 * len(lines)
        box_y = footer_top - 23 - box_h
        if y > box_y - 10:
            raise ValueError("底部判断区与正文重叠，请缩短本页或拆页")
        sheet.rect(LEFT, box_y, width, box_h, INK)
        sheet.lines(LEFT+15, box_y+10, label, 17, 24, "bold", "#E7CBB2")
        sheet.lines(LEFT+15, box_y+11+24*len(label), lines, 21, 27, color="#FFFFFF")
    if y > footer_top - 18:
        raise ValueError(f"正文侵入来源区 {int(y - footer_top + 18)} 像素，请精简或拆页")
    sheet.rect(LEFT, footer_top-9, width, 1, RULE)
    sheet.lines(LEFT, footer_top, footer, 15, 21, color=MUTED)
    return sheet


def save_pillow(sheet, width, height, path):
    from PIL import Image, ImageDraw
    scale = width / WIDTH
    image = Image.new("RGB", (width,height))
    draw = ImageDraw.Draw(image)
    for op in sheet.ops:
        kind,x,y,*args = op
        if kind == "rect":
            w,h,color = args
            draw.rectangle((round(x*scale),round(y*scale),round((x+w)*scale)-1,round((y+h)*scale)-1),fill=color)
        else:
            s,size,role,color = args
            draw.text((round(x*scale),round(y*scale)), s, font=face(role,round(size*scale)),fill=color,anchor="lt")
    image.save(path)


def browser_page(sheet, width, height):
    parts = [f'<meta charset="utf-8"><style>*{{margin:0}}</style><svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 720 960">']
    for op in sheet.ops:
        kind,x,y,*args = op
        if kind == "rect":
            w,h,color = args
            parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>')
        else:
            s,size,role,color = args
            fonts = ",".join(FONTS[role])
            weight = "400" if role == "body" else "700"
            parts.append(f'<text x="{x}" y="{y+size*.87}" font-size="{size}" font-family="{fonts}" font-weight="{weight}" fill="{color}" textLength="{length(s,size,role):.2f}" lengthAdjust="spacingAndGlyphs">{html.escape(s)}</text>')
    return "".join(parts) + "</svg>"


def render(spec, out, width, height, browser_render):
    if width * 4 != height * 3 or width < 1080:
        raise ValueError("精排图集需要 3:4 画幅，宽至少 1080，默认 1440×1920")
    cards = spec["cards"]
    if not cards:
        raise ValueError("图集为空")
    sheets = []
    for i, card in enumerate(cards, 1):
        try:
            sheets.append(sheet_for(spec, card, i, len(cards)))
        except (ValueError, KeyError, TypeError) as ex:
            raise ValueError(f"第 {i} 张：{ex}") from ex
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        paths = [Path(tmp) / f"{i:02d}.png" for i in range(1,len(cards)+1)]
        try:
            for sheet,path in zip(sheets,paths):
                save_pillow(sheet,width,height,path)
            mode = "editorial-pillow"
        except (ImportError, OSError):
            pages = [browser_page(sheet,width,height) for sheet in sheets]
            browser_render(pages,tmp)
            mode = "editorial-browser"
        for path in paths:
            path.replace(Path(out)/path.name)
    return [str(Path(out)/p.name) for p in paths], mode
