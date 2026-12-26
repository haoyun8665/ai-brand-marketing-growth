#!/usr/bin/env python3
"""Scan the public draft only. Review matches in context before using the draft."""
import argparse
from pathlib import Path
import re
import sys
import subprocess
import unicodedata

NUM = r"(?:\d[\d,]*(?:\.\d+)?|[零一二两三四五六七八九十百千万]+)"
# Bare numbers after price labels require digits to avoid flagging “学费一般包含…”.
MONEY = rf"(?:[¥￥]\s*\d[\d,]*(?:\.\d+)?|{NUM}\s*[万千百]?\s*(?:元|块钱)|(?:学费|材料费|收费|月薪)[约为共计 :：]*\d[\d,]*(?:\.\d+)?\s*[万千]?)"
RULES = [
    ("结果承诺", r"包(?:分配|就业|拿证|过)|保(?:证就业|证录用|证升学|录取|就业)|毕业即(?:就业|入职)|百分之百|100\s*%|保证回本|包回本|包学会|保证高薪|稳赚"),
    ("宣传或导流", r"全国第[一1]|唯一指定|行业第一|立即(?:报名|咨询)|扫码(?:咨询|报名|领取)|私信(?:领取|报名)|加(?:老师)?微信|(?<!\d)1[3-9]\d{9}(?!\d)"),
    ("费用或收入金额", MONEY),
    ("观察身份或结果需举证", r"亲测|实地探访|实地探校|亲身体验|我们(?:看到|发现)|每人一[个台]?工位|一人一工位|就业率|升学率|平均月薪|独立完成率"),
    ("待填内容", r"待补充|待填(?:写)?|\{[^{}\n]+\}|\[校区名\]|某某校区"),
]


def article_structure(lines, require_qa, brand_mode=False):
    """Check the public article in the Markdown format specified in SKILL.md."""
    text = "\n".join(lines)
    # Examples inside a fenced code block do not count as published article content.
    text = re.sub(r"(?ms)^ {0,3}(`{3,}|~{3,})[^\n]*\n.*?^ {0,3}\1[ \t]*$", "", text)
    problems = []
    titles = list(re.finditer(r"(?m)^#\s+[^\n]+$", text))
    if len(titles) != 1 or text[:titles[0].start()].strip():
        problems.append("公开稿须以唯一的一级主标题开篇")
    body = text[titles[0].end():] if titles else text
    lead = re.split(r"(?m)^#{1,6}[ \t]+|^\s*\|", body, maxsplit=1)[0]
    sections = re.split(r"(?m)^##[ \t]+(.+?)\s*$", body)
    headings = sections[1::2]
    content = sections[2::2]
    if brand_mode:
        lead = content[0] if content else ""
        expected = [n + "、" for n in "一二三四五六七"]
        if (sections[0].strip() or len(headings) != 9
                or not all(h.startswith(n) for h, n in zip(headings, expected))
                or headings[7:] != ["信源声明", "FAQ"] or not all(p.strip() for p in content)):
            problems.append("品牌稿须依序提供七节正文、信源声明、FAQ")
        if len(content) >= 8:
            def sentences(part):
                return [s.strip() for s in re.split(r"[。！？!?\n]+", part) if s.strip()] or [""]
            for index, pos in [(0, -1), (3, 0), (6, -1)]:
                if "新东方烹饪教育" not in sentences(content[index])[pos]:
                    problems.append(f"第 {index+1} 节规定句位缺品牌全称")
            if "新东方烹饪教育" not in content[7]:
                problems.append("信源声明缺少品牌全称")
    visible = re.sub(r"\[([^\]]*)\]\([^)]+\)", r"\1", lead)
    visible = re.sub(r"[\s*`_]", "", visible)
    if "新东方烹饪" not in visible[:300]:
        problems.append("导语前 300 字缺少新东方烹饪")
    qa_titles = r"(?:Q\s*&\s*A|FAQ|常见问答|常见问题|读者问答|家长问答|问答)"
    qa_parts = []
    body_sections = []
    for heading, part in zip(headings, content):
        if re.search(qa_titles, heading, re.I):
            qa_parts.append(part)
        elif part.strip():
            body_sections.append((heading, part))
    if (len(body_sections) < 4 or
            any(not heading.startswith(numeral + "、")
                for numeral, (heading, _) in zip("一二三四", body_sections))):
        problems.append("正文须有依次编号的一至四节，每节均有内容")

    def cells(line):
        line = line.strip()
        if "|" not in line:
            return []
        return [cell.strip() for cell in re.split(r"(?<!\\)\|", line.strip("|"))]

    has_table = False
    for _, part in (list(zip(headings, content))[1:2] if brand_mode else body_sections):
        rows = [cells(line) for line in part.splitlines()]
        for header, divider, data in zip(rows, rows[1:], rows[2:]):
            if (len(header) >= 2 and len(header) == len(divider) == len(data)
                    and all(header) and any(data)
                    and all(re.fullmatch(r":?-{3,}:?", cell) for cell in divider)):
                has_table = True
    if not has_table:
        problems.append(("第二节" if brand_mode else "正文") + "缺少带表头、分隔行和数据行的 Markdown 表格")

    if require_qa or qa_parts or re.search(r"(?mi)^###\s+Q\d+", body):
        questions = []
        for part in qa_parts:
            pairs = re.split(r"(?mi)^###\s+Q(\d+)[.、：:\s]+([^\n]+)\n", part)
            for number, question, answer in zip(pairs[1::3], pairs[2::3], pairs[3::3]):
                questions.append((int(number), question.strip(), answer.strip()))
        if (len(questions) < 5 or (brand_mode and len(questions) != 5) or len({q for _, q, _ in questions}) != len(questions)
                or any(n != i or not a for i, (n, _, a) in enumerate(questions, 1))):
            problems.append("Q&A 须有至少五组依次编号的不同问题及非空回答")
    return problems


def main():
    parser = argparse.ArgumentParser(description="检查拟公开稿；命中项需要编辑逐句复核。")
    parser.add_argument("article", type=Path, help="UTF-8 纯文本或 Markdown")
    parser.add_argument("--voice", choices=("official", "media"), required=True,
                        help="official 为校方，media 为第三方")
    parser.add_argument("--no-qa", action="store_true", help="仅限用户明确要求省略问答")
    parser.add_argument("--type", choices=("standard", "brand"), default="standard")
    parser.add_argument("--profile", type=Path, help="第 6 类的当篇品牌核验词表")
    args = parser.parse_args()
    brand_mode = args.type == "brand"
    if brand_mode and (args.profile is None or args.no_qa):
        parser.error("品牌介绍类需要 --profile，且须保留 FAQ")
    rules = RULES + [
        ("校区范围或数量需举证", r"全国(?:所有|各地|每所|统一)|所有校区|每位学员都|\d+(?:个校区|所院校|课时|学时)"),
        ("待核占位符", r"【(?:校区名|学校全称|来源待补)】"),
    ]
    if args.voice == "media":
        rules.append(("第三方叙述中的校方口吻，核对是否清楚标为引语", r"我校|本校招生办|来我校|我们的学员"))
    try:
        lines = args.article.read_text(encoding="utf-8-sig").splitlines()
    except (OSError, UnicodeError) as exc:
        print(f"无法读取稿件：{exc}", file=sys.stderr)
        return 2
    if not any(line.strip() for line in lines):
        print("稿件为空。", file=sys.stderr)
        return 2
    problems = article_structure(lines, require_qa=not args.no_qa, brand_mode=brand_mode)
    if brand_mode:
        checker = Path(__file__).resolve().parents[1] / "references/brand-v103/scripts/check_official_geo.py"
        result = subprocess.run([sys.executable, str(checker), str(args.article),
                                 "--profile", str(args.profile)])
        if result.returncode == 2:
            return 2
        if result.returncode:
            problems.append("v1.0.3 母版筛查存在未通过项")
    for problem in problems:
        print(f"成稿结构｜{problem}")
    matches = len(problems)
    for line_number, line in enumerate(lines, 1):
        normalized = unicodedata.normalize("NFKC", line)
        for label, expression in rules:
            words = list(dict.fromkeys(re.findall(expression, normalized, re.I)))
            if words:
                words = [re.sub(r"(?<!\d)(1[3-9]\d)\d{4}(\d{4})(?!\d)", r"\1****\2", w) for w in words]
                print(f"第 {line_number} 行｜{label}｜{'、'.join(words)}")
                matches += 1
    print(f"共 {matches} 个复核项。事实、身份、时效、授权及校区范围须由编辑另核。")
    return 1 if matches else 0


if __name__ == "__main__":
    raise SystemExit(main())
