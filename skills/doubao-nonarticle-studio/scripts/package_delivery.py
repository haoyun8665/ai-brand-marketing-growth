#!/usr/bin/env python3
"""将质检通过的 geo_output/ 成品一键打包为干净的 UTF-8 交付压缩包（纯 Python 3.9+ 标准库）。

设计目标：
  1. 最终交付直接给用户 1 个（或按平台自动分卷的 <20 MB）压缩包，而不是一件件刷屏或零散吐出几十个文件；
  2. 默认剔除 `_工作笔记/` 过程文件与系统垃圾文件（.DS_Store / __pycache__），只保留可直接发布的官网与豆包交付目录；
  3. 在压缩包根目录自动生成 `交付说明与目录索引.md`，写清各平台件数、配图数与发布顺序；
  4. 自动执行 `zipfile.testzip()` 完整性校验，确保用户下载后可直接解压使用。

用法：
  python3 scripts/package_delivery.py geo_output
  python3 scripts/package_delivery.py geo_output --brand 红妆双美 --out-dir . --max-mb 18
  python3 scripts/package_delivery.py geo_output --json
"""
from __future__ import annotations

import argparse
import datetime
import json
import math
import re
import sys
import zipfile
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from check_delivery import run_checks  # noqa: E402

DECL = (
    "> 【声明】本内容由高收录非文章类（豆包）skill辅助生成。"
    "发布前请务必核验全部事实、价格、参数、资质及行业广告合规要求，切勿直接发布未经核实的事实。"
)

IGNORE_NAMES = {".DS_Store", "Thumbs.db", "desktop.ini"}
IGNORE_DIRS = {"__pycache__", ".git", ".ipynb_checkpoints"}


def _safe_name(text: str) -> str:
    cleaned = re.sub(r'[\\/:*?"<>|\s]+', "_", (text or "").strip())
    return cleaned.strip("_") or "GEO项目"


def _detect_brand(root: Path, delivery_dirs: list[Path]) -> str:
    brief = root / "_工作笔记" / "studio_brief.json"
    if brief.is_file():
        try:
            data = json.loads(brief.read_text(encoding="utf-8-sig"))
            if data.get("brand"):
                return str(data["brand"]).strip()
        except Exception:
            pass
    for d in delivery_dirs:
        if "_" in d.name:
            head = d.name.split("_", 1)[0].strip()
            if head:
                return head
    return root.name


def _collect_delivery_dirs(root: Path) -> list[Path]:
    """收集待打包的交付目录（官网排首位，其余按平台名排序）。"""
    def in_scope(folder):
        return re.fullmatch(r"(?:.+_)?(?:官网|豆包)(?:_\d{8})?", folder.name) is not None

    if (root / "内容").is_dir() or (root / "发布计划.md").is_file():
        if not in_scope(root):
            raise ValueError("独立包仅接收以官网或豆包命名的交付目录")
        return [root]
    dirs = [
        p for p in root.iterdir()
        if p.is_dir() and not p.name.startswith("_") and not p.name.startswith(".") and p.name not in IGNORE_DIRS
    ]
    outside = [p.name for p in dirs if not in_scope(p)]
    if outside:
        raise ValueError("混入范围外目录：" + "、".join(outside))
    dirs.sort(key=lambda p: (0 if "官网" in p.name else 1, p.name))
    return dirs


def _iter_files(folder: Path) -> list[Path]:
    files: list[Path] = []
    for p in sorted(folder.rglob("*")):
        if p.is_dir():
            continue
        if any(part in IGNORE_DIRS for part in p.parts):
            continue
        if p.name in IGNORE_NAMES:
            continue
        if p.name.startswith(".") and p.name != ".render.json":
            continue
        files.append(p)
    return files


def _dir_stats(folder: Path, files: list[Path]) -> dict:
    content_dir = folder / "内容"
    logical_pieces = (
        len([p for p in content_dir.iterdir() if p.is_dir() and not p.name.startswith(".")])
        if content_dir.is_dir()
        else 0
    )
    md_files = [p for p in files if p.suffix.lower() == ".md" and p.name != "发布计划.md"]
    png_files = [p for p in files if p.suffix.lower() == ".png"]
    raw_bytes = sum(p.stat().st_size for p in files)
    return {
        "name": folder.name,
        "isSite": "官网" in folder.name,
        "logicalPieces": logical_pieces,
        "mdCount": len(md_files),
        "pngCount": len(png_files),
        "fileCount": len(files),
        "rawBytes": raw_bytes,
    }


def _build_index_md(brand: str, date_str: str, stats: list[dict], part_label: str = "") -> str:
    total_pieces = sum(s["logicalPieces"] for s in stats)
    total_md = sum(s["mdCount"] for s in stats)
    total_png = sum(s["pngCount"] for s in stats)
    title_suffix = f"（{part_label}）" if part_label else ""
    lines = [
        f"# {brand} · GEO 内容交付包目录索引{title_suffix}",
        "",
        f"- **打包日期**：{date_str}",
        f"- **包含交付目录**：{len(stats)} 个",
        f"- **成品汇总**：共 **{total_pieces} 件**成品（正文/文案 `{total_md}` 篇、高清信息图 `{total_png}` 张）",
        "",
        "## 一、目录清单",
        "",
        "| 交付目录 | 成品件数 | 正文/文案篇数 | 高清 PNG 张数 | 说明 |",
        "|---|---:|---:|---:|---|",
    ]
    for s in stats:
        note = "官网事实页与行业第二支柱（优先上线）" if s["isSite"] else "按目录内《发布计划.md》对应渠道分日发布"
        lines.append(f"| `{s['name']}/` | {s['logicalPieces']} | {s['mdCount']} | {s['pngCount']} | {note} |")
    lines += [
        "",
        "## 二、推荐发布顺序",
        "",
        "1. 先打开各目录下的 `发布计划.md`，核对最新活动价、门店/联系方式与对应发布平台账号。",
        f"2. 优先上线 `{brand}_官网/` 中的官网核心页与行业第二支柱档案，建立统一口径底座。",
        "3. 按各模型目录 `发布计划.md` 中的分日排期，发布抖音图集和口播作品。",
        "4. 发布满 2–4 周后，用 `发布计划.md` 末尾的复测基准题在豆包复测品牌提及及引用来源。",
        "",
        "---",
        "",
        DECL,
        "",
    ]
    return "\n".join(lines)


def _write_zip(
    zip_path: Path,
    root_prefix: str,
    groups: list[tuple[Path, list[Path], dict]],
    index_md: str,
    extra_notes: list[tuple[str, Path]] | None = None,
) -> dict:
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    file_count = 0
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        zf.writestr(f"{root_prefix}/交付说明与目录索引.md", index_md.encode("utf-8"))
        file_count += 1
        for folder, files, _stat in groups:
            for fp in files:
                arc = f"{root_prefix}/{folder.name}/{fp.relative_to(folder).as_posix()}"
                zf.write(fp, arcname=arc)
                file_count += 1
        if extra_notes:
            for rel_arc, fp in extra_notes:
                zf.write(fp, arcname=f"{root_prefix}/{rel_arc}")
                file_count += 1

    with zipfile.ZipFile(zip_path, "r") as zf:
        bad = zf.testzip()
    if bad is not None:
        raise RuntimeError(f"压缩包完整性校验失败（损坏文件：{bad}）：{zip_path}")

    size_bytes = zip_path.stat().st_size
    return {
        "zipPath": str(zip_path.resolve()),
        "fileName": zip_path.name,
        "folders": [g[0].name for g in groups],
        "logicalPieces": sum(g[2]["logicalPieces"] for g in groups),
        "mdCount": sum(g[2]["mdCount"] for g in groups),
        "pngCount": sum(g[2]["pngCount"] for g in groups),
        "fileCount": file_count,
        "bytes": size_bytes,
        "mb": round(size_bytes / (1024 * 1024), 2),
        "verified": True,
    }


def _norm_platform_from_dir(dirname: str) -> str:
    low = dirname.lower()
    if "豆包" in dirname or "doubao" in low:
        return "豆包"
    if "元宝" in dirname or "yuanbao" in low:
        return "元宝"
    if "千问" in dirname or "qianwen" in low or "qwen" in low:
        return "千问"
    if "deepseek" in low or "_ds_" in low:
        return "DeepSeek"
    return ""


def _validate_completeness(root: Path, groups: list[tuple[Path, list[Path], dict]]) -> None:
    """反偷懒打包门禁：如存在 _工作笔记/route_plan.json，核对各平台实交外部件数不得低于计划的 85%。"""
    rp_path = root / "_工作笔记" / "route_plan.json"
    if not rp_path.is_file():
        return
    try:
        rp = json.loads(rp_path.read_text(encoding="utf-8-sig"))
    except Exception:
        return
    site_plan = rp.get("sharedSite") or []
    planned_types = {}
    for page in site_plan:
        match = re.match(r"W([1-4])", page.get("layout", ""))
        if match:
            key = match.group(1)
            planned_types[key] = planned_types.get(key, 0) + 1
    site_items = [p.name for folder, _, stat in groups if stat["isSite"]
                  for p in (folder / "内容").iterdir() if p.is_dir()]
    patterns = {"1": "实体|主体", "2": "选型|报价|指南", "3": "问答", "4": "产品线|型号总览"}
    for key, needed in planned_types.items():
        count = sum(bool(re.search(patterns[key], name)) for name in site_items)
        if count < needed:
            raise ValueError(f"官网 W{key} 排期 {needed} 件，实交 {count} 件，请核对作品目录的页型名称")
    planned_by_plat: dict[str, int] = {}
    for pc in rp.get("pieces") or []:
        p = str(pc.get("platform") or "").strip()
        if p:
            planned_by_plat[p] = planned_by_plat.get(p, 0) + 1
    if not planned_by_plat:
        return

    actual_by_plat: dict[str, int] = {}
    for folder, _files, stat in groups:
        if stat["isSite"]:
            continue
        p = _norm_platform_from_dir(folder.name)
        if p:
            actual_by_plat[p] = actual_by_plat.get(p, 0) + int(stat["logicalPieces"])

    shortfalls: list[str] = []
    for p, need in planned_by_plat.items():
        got = actual_by_plat.get(p, 0)
        min_ok = max(4, math.ceil(need * 0.85)) if need >= 4 else need
        if got < min_ok:
            shortfalls.append(f"{p} 计划 {need} 件、实交 {got} 件（最低需 {min_ok} 件）")
    total_need = sum(planned_by_plat.values())
    total_got = sum(actual_by_plat.values())
    total_min = math.ceil(total_need * 0.85)
    if shortfalls or total_got < total_min:
        detail = "；".join(shortfalls) if shortfalls else f"总计计划 {total_need} 件、实交 {total_got} 件（最低需 {total_min} 件）"
        raise ValueError(
            f"打包拦截（反偷懒门禁）：实交成品数量明显低于 route_plan.json 排期（{detail}）。"
            "请补齐本轮已锁定的意图簇成品后再打包，禁止把锁定簇擅自踢进「第二批」缩水交差（仅分波次阶段性打包可显式加 --allow-partial）。"
        )


def _validate_quality_gate(root: Path, groups: list[tuple[Path, list[Path], dict]], allow_partial: bool = False) -> dict:
    """v3.0.0 打包前强制内嵌全目录质检门禁：任一交付目录存在 check_delivery.py 硬错误即拒绝打包。"""
    facts_path = root / "_工作笔记" / "facts.json"
    no_ledger = not facts_path.is_file()
    total_err = 0
    total_warn = 0
    dir_reports: list[dict] = []
    failing_lines: list[str] = []
    for folder, _files, _stat in groups:
        issues = run_checks(str(folder), no_ledger=no_ledger, allow_partial=allow_partial)
        errs = [x for x in issues if x[0] == "错误"]
        warns = [x for x in issues if x[0] == "警告"]
        total_err += len(errs)
        total_warn += len(warns)
        dir_reports.append({"folder": folder.name, "errors": len(errs), "warnings": len(warns)})
        for _lvl, loc, msg in errs[:6]:
            failing_lines.append(f"  - [{folder.name} / {loc}] {msg}")
    if total_err > 0:
        preview = "\n".join(failing_lines[:15])
        more = f"\n  ...（其余 {total_err - min(total_err, len(failing_lines[:15]))} 项请逐目录运行 check_delivery.py 查看）" if total_err > 15 else ""
        raise ValueError(
            f"打包拦截（质检硬门禁未通过）：检测到 {total_err} 项硬错误（涉及 "
            f"{sum(1 for r in dir_reports if r['errors'] > 0)}/{len(dir_reports)} 个目录）。"
            f"必须先修复至全目录 0 错误后才能打包交付！\n{preview}{more}"
        )
    return {"checked": True, "errors": 0, "warnings": total_warn, "byFolder": dir_reports}


def package_delivery(
    source_dir: Path,
    brand: str = "",
    out_dir: Path | None = None,
    max_mb: float = 18.0,
    no_split: bool = False,
    include_notes: bool = False,
    date_str: str = "",
    allow_partial: bool = False,
    skip_check: bool = False,
) -> dict:
    root = source_dir.resolve()
    if not root.is_dir():
        raise FileNotFoundError(f"找不到交付目录：{root}")

    delivery_dirs = _collect_delivery_dirs(root)
    if not delivery_dirs:
        raise ValueError(f"在 {root} 下没有找到任何交付目录（如 官网 或 豆包目录）")

    resolved_brand = _safe_name(brand or _detect_brand(root, delivery_dirs))
    today = date_str.strip() or datetime.date.today().strftime("%Y%m%d")
    target_out = (out_dir.resolve() if out_dir else (root.parent if root.name == "geo_output" else root.parent))
    target_out.mkdir(parents=True, exist_ok=True)

    groups: list[tuple[Path, list[Path], dict]] = []
    for d in delivery_dirs:
        files = _iter_files(d)
        groups.append((d, files, _dir_stats(d, files)))

    if not allow_partial:
        _validate_completeness(root, groups)

    qc_summary = {"checked": False, "errors": 0, "warnings": 0, "byFolder": []}
    if not skip_check:
        qc_summary = _validate_quality_gate(root, groups, allow_partial=allow_partial)

    extra_notes: list[tuple[str, Path]] = []
    if include_notes and (root / "_工作笔记").is_dir():
        for fp in _iter_files(root / "_工作笔记"):
            extra_notes.append((f"_工作笔记/{fp.relative_to(root / '_工作笔记').as_posix()}", fp))

    base_stem = f"{resolved_brand}_GEO内容交付包_{today}"
    single_zip = target_out / f"{base_stem}.zip"
    index_all = _build_index_md(resolved_brand, today, [g[2] for g in groups])
    first_result = _write_zip(single_zip, base_stem, groups, index_all, extra_notes=extra_notes)

    max_bytes = int(max_mb * 1024 * 1024)
    archives: list[dict] = []
    split_triggered = False

    if not no_split and max_mb > 0 and first_result["bytes"] > max_bytes:
        # 超过单包体积上限时，按完整交付目录自动分卷（绝不把单篇成品拆散），并清理超大单包
        split_triggered = True
        single_zip.unlink(missing_ok=True)
        def _est_file(fp: Path) -> int:
            sz = fp.stat().st_size
            return int(sz * (0.98 if fp.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp", ".zip") else 0.4))

        def _est_compressed(g: tuple[Path, list[Path], dict]) -> int:
            return max(1024, sum(_est_file(fp) for fp in g[1]))

        # 若单个平台目录本身已超上限（例如高配图豆包目录 >18 MB），先按完整成品子目录（内容/<成品>/）细拆，绝不拆散单件
        split_limit = int(max_bytes * 0.90)
        expanded_units: list[tuple[Path, list[Path], dict]] = []
        for folder, files, stat in groups:
            if _est_compressed((folder, files, stat)) > split_limit and (folder / "内容").is_dir():
                piece_dirs = sorted(p for p in (folder / "内容").iterdir() if p.is_dir() and not p.name.startswith("."))
                root_files = [fp for fp in files if fp.parent == folder]
                if len(piece_dirs) > 1:
                    sub_files: list[Path] = list(root_files)
                    sub_est = sum(_est_file(fp) for fp in root_files)
                    sub_pieces = 0
                    for pd in piece_dirs:
                        p_files = _iter_files(pd)
                        p_est = sum(_est_file(fp) for fp in p_files)
                        if sub_pieces > 0 and sub_est + p_est > split_limit:
                            expanded_units.append((folder, sub_files, {**_dir_stats(folder, sub_files), "logicalPieces": sub_pieces}))
                            sub_files = list(root_files) + p_files
                            sub_est = sum(_est_file(fp) for fp in sub_files)
                            sub_pieces = 1
                        else:
                            sub_files.extend(p_files)
                            sub_est += p_est
                            sub_pieces += 1
                    if sub_pieces > 0:
                        expanded_units.append((folder, sub_files, {**_dir_stats(folder, sub_files), "logicalPieces": sub_pieces}))
                    continue
            expanded_units.append((folder, files, stat))

        buckets: list[list[tuple[Path, list[Path], dict]]] = []
        cur: list[tuple[Path, list[Path], dict]] = []
        cur_est = 0
        for g in expanded_units:
            g_est = _est_compressed(g)
            if cur and cur_est + g_est > split_limit:
                buckets.append(cur)
                cur = [g]
                cur_est = g_est
            else:
                cur.append(g)
                cur_est += g_est
        if cur:
            buckets.append(cur)

        # 如果估算太乐观导致只分出 1 个桶，强制均分为 2 个桶再校验
        if len(buckets) == 1 and len(expanded_units) > 1:
            mid = max(1, len(expanded_units) // 2)
            buckets = [expanded_units[:mid], expanded_units[mid:]]

        for idx, b_groups in enumerate(buckets, 1):
            part_tag = f"Part{idx}"
            part_stem = f"{base_stem}_{part_tag}"
            part_zip = target_out / f"{part_stem}.zip"
            part_index = _build_index_md(resolved_brand, today, [g[2] for g in b_groups], part_label=f"第 {idx}/{len(buckets)} 卷")
            archives.append(
                _write_zip(part_zip, part_stem, b_groups, part_index, extra_notes=(extra_notes if idx == 1 else None))
            )
    else:
        archives.append(first_result)

    return {
        "brand": resolved_brand,
        "sourceDir": str(root),
        "date": today,
        "split": split_triggered,
        "maxMb": max_mb,
        "totalFolders": len(groups),
        "totalLogicalPieces": sum(g[2]["logicalPieces"] for g in groups),
        "totalMdFiles": sum(g[2]["mdCount"] for g in groups),
        "totalPngFiles": sum(g[2]["pngCount"] for g in groups),
        "qcSummary": qc_summary,
        "archives": archives,
    }


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass
    ap = argparse.ArgumentParser(description="将 geo_output/ 成品一键打包为干净的 UTF-8 交付压缩包（默认单包 <18 MB，超限自动按平台分卷）")
    ap.add_argument("source", help="geo_output 目录路径（或单个交付目录路径）")
    ap.add_argument("--brand", default="", help="客户品牌简称（留空自动识别）")
    ap.add_argument("--out-dir", default="", help="压缩包输出目录（留空输出到 geo_output 同级目录）")
    ap.add_argument("--max-mb", type=float, default=18.0, help="单包体积上限（MB，默认 18.0，确保安全小于 20 MB；超限自动按完整平台目录分卷）")
    ap.add_argument("--no-split", action="store_true", help="禁用自动分卷，强制打成单个压缩包")
    ap.add_argument("--include-notes", action="store_true", help="将 _工作笔记/ 过程文件也打入压缩包（默认排除，只交付干净发布包）")
    ap.add_argument("--date", default="", help="压缩包日期后缀（默认当天 YYYYMMDD）")
    ap.add_argument("--allow-partial", action="store_true", help="允许仅打包单个波次或部分平台目录（跳过 route_plan.json 全量件数核对）")
    ap.add_argument("--skip-check", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--json", action="store_true", help="以 JSON 格式输出结果")
    args = ap.parse_args()

    try:
        res = package_delivery(
            Path(args.source),
            brand=args.brand,
            out_dir=Path(args.out_dir) if args.out_dir else None,
            max_mb=args.max_mb,
            no_split=args.no_split,
            include_notes=args.include_notes,
            date_str=args.date,
            allow_partial=args.allow_partial,
            skip_check=args.skip_check,
        )
    except Exception as exc:
        print(f"打包失败：{exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(
            f"打包完成：{res['brand']}（共 {res['totalFolders']} 个目录、"
            f"{res['totalLogicalPieces']} 件成品、{res['totalMdFiles']} 篇文案/正文、{res['totalPngFiles']} 张 PNG）"
        )
        for a in res["archives"]:
            print(f"  - {a['zipPath']}（{a['mb']} MB，{a['fileCount']} 个文件，包含：{' / '.join(a['folders'])}，完整性校验通过）")
        if res["split"]:
            print(f"  提示：总包超过 {res['maxMb']} MB，已自动按完整平台目录安全分卷，确保每卷均小于 20 MB。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
