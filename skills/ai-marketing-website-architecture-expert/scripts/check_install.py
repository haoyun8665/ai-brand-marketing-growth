"""Check the installed skill files without invoking the website generator."""

from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent


def main():
    entry = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    front = entry.split("---", 2)
    if len(front) < 3 or not re.search(r"^name: ai-marketing-website-architecture-expert\s*$", front[1], re.M):
        raise SystemExit("技能入口缺少正确的 name")
    version = re.search(r'^\s+version: "([0-9.]+)"\s*$', front[1], re.M)
    if version is None:
        raise SystemExit("技能入口缺少版本号")
    files = [
        "assets/ui.css", "assets/ui.js", "assets/rich-page.css", "assets/brand-variants.css",
        "assets/apple-glass.css", "assets/atelier-architecture.css", "assets/poster-pop.css",
        "scripts/generate_website.py", "references/customer-site.md", "references/input-format.md",
    ]
    missing = [name for name in files if not (ROOT / name).is_file()]
    if missing:
        raise SystemExit("缺少技能文件：" + "、".join(missing))
    generator = ROOT / "scripts/generate_website.py"
    compile(generator.read_text(encoding="utf-8"), str(generator), "exec")
    print(f"PASS ai-marketing-website-architecture-expert {version[1]} · 技能文件与生成器语法已检查")


if __name__ == "__main__":
    main()
