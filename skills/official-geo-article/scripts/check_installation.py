#!/usr/bin/env python3
"""核对独立技能目录的文件与本机审稿脚本入口。"""

from pathlib import Path
import subprocess
import sys


REQUIRED_FILES = (
    'SKILL.md',
    'VERSION',
    'README.md',
    'agents/openai.yaml',
    'assets/cover.png',
    'assets/guide-workflow.png',
    'profiles/baijiahao.md',
    'profiles/sohu.md',
    'profiles/toutiao.md',
    'profiles/wangyi.md',
    'references/decision-detail.md',
    'references/project-knowledge.md',
    'scripts/check_official_geo.py',
)


def main():
    root = Path(__file__).resolve().parents[1]
    missing = [name for name in REQUIRED_FILES if not (root / name).is_file()]
    if missing:
        print('安装包缺少文件：' + '、'.join(missing), file=sys.stderr)
        return 1

    result = subprocess.run(
        [sys.executable, str(root / 'scripts/check_official_geo.py'), '--help'],
        capture_output=True,
        text=True,
    )
    if result.returncode:
        print(result.stderr.rstrip(), file=sys.stderr)
        return result.returncode
    print('安装文件齐全，审稿脚本可启动。')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
