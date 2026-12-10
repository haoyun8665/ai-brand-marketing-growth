#!/usr/bin/env python3
"""Check a Skill installation without creating a customer report or using the network."""
from __future__ import annotations

import argparse
import ast
from html import escape
import importlib.util
from pathlib import Path
import re
import sys
import tempfile

sys.dont_write_bytecode = True
TEST_BRAND = "安装结构测试品牌"
MARKER = "FORMAT_TEST_ONLY"


def build_fixture(root: Path) -> str:
    """Build obviously synthetic content solely for the contract check."""
    html = (root / "assets/report-template.html").read_text(encoding="utf-8-sig")
    match = re.search(r'        <article class="scenario-card">.*?\n        </article>', html, re.S)
    if not match:
        raise ValueError("template scenario block not found")
    card_template = match.group(0)
    cards = []
    for number in range(1, 3):
        def card_value(token):
            key = token.group(1)
            if key == "SCENARIO_ID":
                return f"G0{number}"
            if key == "SCENARIO_NAME":
                return f"临时结构测试{number}"
            if key == "WHY_BRAND_WITH_SOURCE":
                return MARKER + '：合成承接事实，仅作格式测试。<a class="source-ref" href="#S01">[S01]</a>'
            return MARKER + "：仅用于安装格式检查的虚构文本，没有真实客户或市场含义。"
        cards.append(re.sub(r"\{\{([A-Z_]+)\}\}", card_value, card_template))
    html = html[:match.start()] + "\n".join(cards) + html[match.end():]
    values = {
        "BRAND_NAME": TEST_BRAND,
        "COMPETITOR_CHAPTER_CARD": "",
        "MARKET_CARD_CLASS": "wide",
        "MORE_SCENARIO_CARDS": "",
        "SCENARIO_COUNT": "2",
        "REPORT_DATE": "结构测试",
        "CLOSING_NOTE": MARKER + "：临时合成测试，不代表现实服务或分析质量。",
    }
    def page_value(token):
        key = token.group(1)
        if key == "SOURCE_RECORDS":
            return '<li id="S01">结构测试来源；来源日期：未标注；读取日期：2026-12-10；性质：合成测试；取得方式：程序生成；支持范围：格式测试；<a href="https://example.invalid/source?mode=test&amp;x=1">不可用的虚构来源链接</a>。为什么？仅用于测试问号与引用不会被误拦。</li>'
        return escape(values.get(key, MARKER + "：结构测试资料，不对应现实品牌、人口、价格或需求。"), quote=True)
    return re.sub(r"\{\{([A-Z_]+)\}\}", page_value, html)


def check(root: Path) -> list[str]:
    skill = (root / "SKILL.md").read_text(encoding="utf-8")
    front = re.match(r"^---\n(.*?)\n---", skill, re.S)
    if not front:
        raise ValueError("SKILL.md must start with YAML frontmatter")
    name_match = re.search(r"^name:\s*([a-z0-9-]+)\s*$", front.group(1), re.M)
    desc_match = re.search(r"^description:\s*(.+)$", front.group(1), re.M)
    if not name_match or not desc_match:
        raise ValueError("missing simple name or description metadata")
    name = name_match.group(1)
    if name != root.name or len(name) > 64:
        raise ValueError("skill name must match its installation directory")
    if not 0 < len(desc_match.group(1)) <= 1024:
        raise ValueError("description length outside supported range")
    required = ["VERSION", "agents/openai.yaml", "assets/report-template.html", "references/intake.md", "references/methodology.md", "references/report-contract.md", "scripts/validate_report.py"]
    for relative in required:
        if not (root / relative).is_file():
            raise ValueError(f"missing resource: {relative}")
    for relative in re.findall(r"\]\(((?:references|assets|scripts)/[^)]+)\)", skill):
        if not (root / relative).is_file():
            raise ValueError(f"broken resource reference: {relative}")
    interface = (root / "agents/openai.yaml").read_text(encoding="utf-8")
    if "$" + name not in interface:
        raise ValueError("default prompt does not invoke this skill")
    if (root / "examples/gold-standard-report.html").exists():
        raise ValueError("legacy customer example remains; back up and fully replace the old installation directory")
    for script in (root / "scripts").glob("*.py"):
        ast.parse(script.read_text(encoding="utf-8"), filename=str(script))
    messages = ["PASS: skill metadata, invocation and resources"]
    spec = importlib.util.spec_from_file_location("geo_report_validator", root / "scripts/validate_report.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    with tempfile.TemporaryDirectory(prefix="geo-installation-check-") as temporary:
        fixture = Path(temporary) / "temporary-structure-fixture.html"
        fixture.write_text(build_fixture(root), encoding="utf-8")
        errors = module.validate(fixture, TEST_BRAND, allow_test_fixture=True)
        if errors:
            raise ValueError("synthetic report check failed: " + "; ".join(errors))
        wrong_brand = module.validate(fixture, "其他品牌", allow_test_fixture=True)
        if not any("brand mismatch" in error for error in wrong_brand):
            raise ValueError("wrong-brand output was not rejected")
        no_brand = module.validate(fixture, "", allow_test_fixture=True)
        if not any("missing expected brand" in error for error in no_brand):
            raise ValueError("missing-brand validation was not rejected")
        customer_delivery = module.validate(fixture, TEST_BRAND)
        if not any("fixture cannot be delivered" in error for error in customer_delivery):
            raise ValueError("test fixture was accepted as a customer deliverable")
        original = fixture.read_text()
        mutations = [
            (original.replace('href="#S01"', 'href="#S99"'), 'unresolved source reference'),
            (original.replace('为什么是这个场景', '删除测试字段'), 'missing business rationale'),
            (original.replace('<body>', '<body><script src="https://example.invalid/test.js"></script>'), 'external resource element'),
        ]
        for modified, expected_error in mutations:
            fixture.write_text(modified)
            failures = module.validate(fixture, TEST_BRAND, allow_test_fixture=True)
            if not any(expected_error in item for item in failures):
                raise ValueError('negative contract check failed: '+expected_error)
    if fixture.exists():
        raise ValueError("temporary test output was not cleaned up")
    messages += ["PASS: temporary 2-card fixture; source URLs and questions allowed", "PASS: missing and mismatched brands rejected", "PASS: installation fixture rejected for customer delivery", "PASS: broken references, missing rationale and external scripts rejected", "PASS: installation checks completed; no customer report created"]
    return messages


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skill_root", nargs="?", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    try:
        for message in check(args.skill_root.resolve()):
            print(message)
    except (OSError, ValueError, SyntaxError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
