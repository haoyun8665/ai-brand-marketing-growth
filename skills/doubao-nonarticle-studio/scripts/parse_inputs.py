#!/usr/bin/env python3
"""上游数据解析与「本轮目标」锁定（纯 Python 3.9+ 标准库）。

读什么：
1. geo-intent-discovery 的产出：intent_clusters.json、品牌GEO意图簇报告.html、品牌GEO意图簇清单.md（三者任一）；
2. BrandChecker 或手工整理的实测导出：.xlsx（标准库直读，无需 openpyxl）与 .md；
3. 没有上游文件时的轻输入：--brand / --products / --questions / --keywords / --product-angles。

产出 studio_brief.json，三件事一次做完：
- 把意图簇整理成内容工程要用的字段（买前五连问阶段、真实问法、事实缺口、品牌声量与重名风险）；
- 用 --cluster / --focus 锁定用户这一轮要优化的意图簇和具体问题（不指定则按止血 → P0 的默认顺序选）；
- 把实测导出按「平台 × 问题」还原成记录（子查询、被引域名、客户是否被提到），并对齐到意图簇。
同时做合规预检：客户身份与品类从严，用户问法从宽（见 compliance.py）。

用法：
  python3 parse_inputs.py --intent intent_clusters.json --cluster "CL-ab12cd34,选厂标准" \
      --focus "化妆品代加工能做小批量吗" --monitor 实测导出/ --out studio_brief.json
  python3 parse_inputs.py --brand 某品牌 --products "全屋定制" --region 成都 \
      --questions "成都全屋定制哪家好；全屋定制多少钱一平" --out studio_brief.json
"""
from __future__ import annotations

import argparse
import collections
import json
import re
import sys
import urllib.parse
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from compliance import check_prohibited_industry  # noqa: E402

SCHEMA_VERSION = "studio-brief-v2"
MAX_QUESTIONS_PER_CLUSTER = 40

PLATFORM_ALIASES = (
    ("豆包", "豆包"), ("doubao", "豆包"),
    ("元宝", "元宝"), ("yuanbao", "元宝"),
    ("千问", "千问"), ("qianwen", "千问"), ("qwen", "千问"), ("tongyi", "千问"),
    ("deepseek", "DeepSeek"),
)

# 买前五连问（A–E）细分阶段：路由脚本按这个码选载体
STAGE_LABELS = {
    "A_海选": "A · 宽泛海选",
    "B_强约束": "B · 预算/人群强约束选型",
    "C_品牌对比": "C · 品牌横向对比",
    "C_路线对比": "C · 类型/路线对比",
    "D_品牌核验": "D · 单品牌口碑与核验",
    "D_避坑": "D · 避坑与验真",
    "E_价格": "E · 价格与费用构成",
    "E_怎么选": "E · 选购标准",
    "E_科普流程": "E · 科普、流程与售后知识",
}
CONSTRAINT_RE = re.compile(
    r"\d+\s*[元万千块]|预算|平价|性价比|便宜|新手|小白|儿童|宝宝|孕妇|敏感肌|老年|老人|长辈|大户型|小户型|"
    r"中小|小微|初创|小批量|小单|起订量|学生|送礼|情侣|亲子|一个人|两个人|\d+\s*人")
PRICE_RE = re.compile(r"多少钱|价格|费用|报价|收费|贵不贵|价位|预算|怎么收费|报价单")
PITFALL_RE = re.compile(r"避坑|骗局|套路|踩雷|踩坑|翻车|投诉|被骗|坑(?!位)|靠谱吗|是不是真的|智商税")
HOWTO_RE = re.compile(r"怎么选|如何选|怎么挑|选购|标准|条件|看哪些|注意什么|注意事项|有必要")
COMPARE_RE = re.compile(r"对比|区别|还是|哪个更|谁更|vs|VS|PK|pk|和.{1,12}哪个")
REVIEW_RE = re.compile(r"怎么样|靠谱|正规|口碑|评价|好不好|可信|是真的吗|差评")
BROAD_RE = re.compile(r"哪个牌子|哪家|推荐|排行|排名|十大|前十|有哪些|品牌榜|哪个好")
GENERATED_TAG_RE = re.compile(r"\s*`?\[(官网/资料核验|事实缺口核验|品牌核验题?|AI场景深挖|[^\]]{2,10}(?:核验|深挖|探测)[^\]]{0,4})\]`?\s*$")
GENERATED_SOURCES = ("brand_site", "fact_gap", "brand_check", "ai_scenario", "probe")


def normalize_platform(raw: str) -> str:
    low = str(raw or "").strip().lower()
    for key, name in PLATFORM_ALIASES:
        if key in low:
            return name
    return ""


def _norm_q(text: str) -> str:
    return re.sub(r"[\s？?。.!！,，、：:；;\"“”'‘’（）()\[\]【】]+", "", str(text or "")).lower()


def _vote(texts: list[str]) -> collections.Counter:
    """逐条看问法属于哪一类；一个簇的阶段由多数问法决定，而不是由簇名里的一个词决定。"""
    votes: collections.Counter = collections.Counter()
    for t in texts:
        if not t:
            continue
        if HOWTO_RE.search(t):
            votes["howto"] += 1
        elif PITFALL_RE.search(t):
            votes["pitfall"] += 1
        elif PRICE_RE.search(t):
            votes["price"] += 1
        elif COMPARE_RE.search(t):
            votes["compare"] += 1
        else:
            votes["broad"] += 1          # 「哪家好 / 排名 / 推荐」以及光秃秃的品类词，期待的都是一份名单
        if CONSTRAINT_RE.search(t):
            votes["constraint"] += 1
    return votes


def decide_stage(category: str, answer_type: str, decision_stage: str, named_brand: bool, texts: list[str], title: str = "") -> tuple[str, str]:
    """返回 (阶段码, 判定依据)。先用上游的类别与决策阶段，再按簇内多数问法细分。"""
    cat, ans, dec = str(category or ""), str(answer_type or ""), str(decision_stage or "")
    if not dec and re.match(r".{0,20}(?:价格|收费|报价|费用)", str(title or "")):
        dec = "价格预算"
    texts = [t for t in texts if t]
    s = " ".join(texts[:3])
    v = _vote(texts)
    n = max(1, sum(v[k] for k in ("howto", "pitfall", "price", "compare", "broad")))
    if "品牌验证" in cat or (named_brand and "对比" not in cat and "对比" not in ans and not COMPARE_RE.search(s)):
        if "价格" in dec or (not dec and v["price"] * 2 >= n):
            return "E_价格", "点名品牌问价格：落官网报价页"
        return "D_品牌核验", "点名品牌的口碑、资质或售后核验"
    if "竞品对比" in cat or "对比" in ans or (not cat and v["compare"] * 2 >= n):
        return ("C_品牌对比", "点名品牌的横向对比") if named_brand else ("C_路线对比", "类型或路线对比，不点名品牌")
    if "科普" in cat:
        return "E_科普流程", "行业认知与科普"
    if "交付" in cat or "售后" in cat:
        return ("D_避坑", "交付与合同风险为主") if v["pitfall"] > v["howto"] and v["pitfall"] * 2 >= n else ("E_科普流程", "流程、资质与售后知识")
    if "价格" in dec or (not dec and v["price"] * 2 >= n):
        return "E_价格", "不点名品牌问价格与费用构成"
    if (v["howto"] + v["pitfall"]) * 2 > n:
        if v["pitfall"] > v["howto"]:
            return "D_避坑", f"簇内 {v['pitfall']}/{n} 条是避坑问法"
        return "E_怎么选", f"簇内 {v['howto']}/{n} 条在问选购标准"
    if not cat and not ans and not dec and v["broad"] == 0:
        return "E_科普流程", "未见推荐、对比、价格词，按知识类处理"
    if v["constraint"] * 10 >= n * 3:
        return "B_强约束", f"簇内 {v['constraint']}/{n} 条带预算、人群或场景约束"
    return "A_海选", f"簇内 {v['broad']}/{n} 条是推荐、排行或品类词"


# ---------- .xlsx（标准库直读） ----------

def _col_index(cell_ref: str) -> int:
    letters = re.match(r"([A-Za-z]+)", cell_ref or "")
    if not letters:
        return 0
    idx = 0
    for ch in letters.group(1).upper():
        idx = idx * 26 + (ord(ch) - ord("A") + 1)
    return max(0, idx - 1)


def read_xlsx_sheets(xlsx_path: Path) -> dict[str, list[list[str]]]:
    """零依赖读取 .xlsx 全部工作表：{sheet_name: [[cell, ...], ...]}。"""
    sheets: dict[str, list[list[str]]] = {}
    with zipfile.ZipFile(xlsx_path, "r") as zf:
        names = set(zf.namelist())
        shared: list[str] = []
        if "xl/sharedStrings.xml" in names:
            root = ET.fromstring(zf.read("xl/sharedStrings.xml"))
            for si in root:
                if si.tag.endswith("}si") or si.tag == "si":
                    shared.append("".join(t.text or "" for t in si.iter() if t.tag.endswith("}t") or t.tag == "t"))
        rels: dict[str, str] = {}
        if "xl/_rels/workbook.xml.rels" in names:
            for rel in ET.fromstring(zf.read("xl/_rels/workbook.xml.rels")):
                target = rel.attrib.get("Target", "").lstrip("/")
                rels[rel.attrib.get("Id", "")] = target if target.startswith("xl/") else "xl/" + target
        sheet_entries: list[tuple[str, str]] = []
        if "xl/workbook.xml" in names:
            for elem in ET.fromstring(zf.read("xl/workbook.xml")).iter():
                if elem.tag.endswith("}sheet") or elem.tag == "sheet":
                    rid = next((av for ak, av in elem.attrib.items() if ak.endswith("}id") or ak == "r:id"), "")
                    target = rels.get(rid, "")
                    if target in names:
                        sheet_entries.append((elem.attrib.get("name", f"Sheet{len(sheet_entries) + 1}"), target))
        if not sheet_entries:
            sheet_entries = [(Path(n).stem, n) for n in sorted(names) if re.match(r"xl/worksheets/sheet\d+\.xml$", n)]
        for sname, target in sheet_entries:
            rows: list[list[str]] = []
            for row_el in ET.fromstring(zf.read(target)).iter():
                if not (row_el.tag.endswith("}row") or row_el.tag == "row"):
                    continue
                row_vals: dict[int, str] = {}
                max_c = -1
                for c_el in row_el:
                    if not (c_el.tag.endswith("}c") or c_el.tag == "c"):
                        continue
                    ci = _col_index(c_el.attrib.get("r", "")) if c_el.attrib.get("r") else (max_c + 1)
                    max_c = max(max_c, ci)
                    ctype = c_el.attrib.get("t", "")
                    val = ""
                    if ctype == "inlineStr":
                        val = "".join(t.text or "" for t in c_el.iter() if t.tag.endswith("}t") or t.tag == "t")
                    else:
                        v_el = next((ch for ch in c_el if ch.tag.endswith("}v") or ch.tag == "v"), None)
                        if v_el is not None and v_el.text is not None:
                            val = v_el.text
                            if ctype == "s":
                                try:
                                    val = shared[int(v_el.text)]
                                except (ValueError, IndexError):
                                    pass
                    row_vals[ci] = val.strip()
                if max_c >= 0:
                    row_list = [row_vals.get(i, "") for i in range(max_c + 1)]
                    if any(row_list):
                        rows.append(row_list)
            sheets[sname] = rows
    return sheets


# ---------- 意图簇（JSON / HTML / Markdown / 轻输入） ----------

def _fact_gaps(cl: dict) -> list[dict]:
    out = []
    for f in cl.get("requiredFacts") or cl.get("factGaps") or []:
        if isinstance(f, str):
            out.append({"title": f, "status": "missing"})
        elif isinstance(f, dict) and (f.get("title") or f.get("fact")):
            status = str(f.get("status") or "missing")
            out.append({"title": f.get("title") or f.get("fact"), "status": status, "matchedFact": f.get("matchedFactTitle") or ""})
    return out


def _normalize_cluster(cl: dict, cat_name: str) -> dict:
    real: list[tuple[int, int, str]] = []
    gen: list[dict] = []
    for order, q in enumerate(cl.get("variants") or cl.get("questions") or []):
        if isinstance(q, str):
            real.append((1, order, q))
            continue
        if not isinstance(q, dict):
            continue
        txt = q.get("text") or q.get("question") or ""
        if not txt:
            continue
        src = str(q.get("sourceType") or q.get("source") or q.get("origin") or "")
        if q.get("isGenerated") or q.get("generated") or q.get("tier") == "G" or src.startswith("generated") or src in GENERATED_SOURCES:
            gen.append({"text": txt, "source": q.get("sourceLabel") or src})
        else:
            try:
                occ = int(q.get("occurrences") or 1)
            except (TypeError, ValueError):
                occ = 1
            real.append((occ, order, txt))
    for gq in cl.get("generatedQuestions") or []:
        if isinstance(gq, str):
            gen.append({"text": gq, "source": "generated"})
        elif isinstance(gq, dict) and (gq.get("text") or gq.get("question")):
            gen.append({"text": gq.get("text") or gq.get("question"), "source": gq.get("sourceLabel") or gq.get("source") or "generated"})
    real.sort(key=lambda x: (-x[0], x[1]))
    real_qs = [t for _, _, t in real]

    monitors = cl.get("monitorPrompts") or cl.get("monitoringQuestions") or cl.get("recommendedPrompts") or []
    if isinstance(monitors, str):
        monitors = [monitors]
    title = cl.get("name") or cl.get("intentName") or cl.get("title") or ""
    category = cat_name or cl.get("geoCategory") or cl.get("category") or ""
    named = bool(cl.get("namedBrand"))
    stage, why = decide_stage(category, cl.get("answerType") or "", cl.get("decisionStage") or "", named,
                              list(monitors[:2]) + real_qs[:30] + ([] if real_qs else [g["text"] for g in gen[:6]]) or [title], title)
    gaps = _fact_gaps(cl)
    return {
        "id": cl.get("id") or cl.get("clusterId") or "",
        "category": category,
        "product": cl.get("product") or "",
        "name": title,
        "priority": cl.get("priority") or "",
        "heat": cl.get("relativeHeat") if cl.get("relativeHeat") is not None else (cl.get("heat") or cl.get("evidenceScore") or 0),
        "demandEvidence": "real" if real_qs else ("generated_only" if gen else "baseline_probe"),
        "namedBrand": named,
        "answerType": cl.get("answerType") or "",
        "decisionStage": cl.get("decisionStage") or "",
        "stage": stage,
        "stageLabel": STAGE_LABELS[stage],
        "stageReason": why,
        "regional": False,
        "task": cl.get("task") or cl.get("userTask") or "",
        "monitorPrompts": list(monitors[:5]),
        "aiCriteria": cl.get("expectedOutcome") or cl.get("aiCriteria") or cl.get("acceptanceCriteria") or "",
        "contentSolution": cl.get("contentAngle") or cl.get("contentSolution") or cl.get("solution") or "",
        "factGaps": gaps,
        "factGapCount": sum(1 for g in gaps if g["status"] != "matched"),
        "recommendedPlatforms": cl.get("recommendedPlatforms") or [],
        "realQuestionCount": len(real_qs),
        "realQuestions": real_qs[:MAX_QUESTIONS_PER_CLUSTER],
        "generatedProbes": gen[:12],
    }


def _parse_intent_dict(raw: dict, path: Path) -> dict:
    meta = raw.get("meta") or raw.get("brandProfile") or {}
    binfo = raw.get("brand") if isinstance(raw.get("brand"), dict) else {}
    funnel = raw.get("funnel") if isinstance(raw.get("funnel"), dict) else {}

    def pick(*keys: str):
        for k in keys:
            for src in (binfo, meta, raw):
                v = src.get(k)
                if v and not isinstance(v, dict):
                    return v
        return ""

    brand = binfo.get("name") or meta.get("brand") or raw.get("brandName") or (raw.get("brand") if isinstance(raw.get("brand"), str) else "")
    products = pick("products") or []
    if isinstance(products, str):
        products = [x.strip() for x in re.split(r"[,，、]", products) if x.strip()]
    clusters: list[dict] = []
    if isinstance(raw.get("clusters"), list) and raw["clusters"]:
        clusters = [_normalize_cluster(cl, cl.get("geoCategory") or cl.get("category") or cl.get("categoryName") or "") for cl in raw["clusters"]]
    elif isinstance(raw.get("categories"), list):
        for cat in raw["categories"]:
            for cl in cat.get("clusters") or []:
                clusters.append(_normalize_cluster(cl, cat.get("name") or cat.get("category") or cat.get("label") or ""))
    region = pick("regionLabel", "region")
    for c in clusters:
        c["regional"] = bool(region) and region not in ("全国", "不限")
    return {
        "source": str(path),
        "format": "json",
        "brand": brand,
        "company": pick("company"),
        "aliases": pick("aliases") or [],
        "website": pick("website"),
        "region": region,
        "products": products,
        "competitors": pick("competitors") or [],
        "brandStatus": {
            "awareness": funnel.get("brandAwareness") or raw.get("brandAwareness") or meta.get("awareness") or "",
            "scope": funnel.get("brandScope") or "",
            "nameCollision": bool(funnel.get("nameCollision")),
            "collisionSamples": list(funnel.get("collisionSamples") or [])[:6],
            "homonymRisk": bool(funnel.get("homonymRisk")),
            "homonymSamples": list(funnel.get("homonymSamples") or [])[:6],
            "warnings": list(funnel.get("collectionWarnings") or [])[:6],
        },
        "clusteringMode": funnel.get("clusteringMode") or "",
        "clusterCount": len(clusters),
        "clusters": clusters,
    }


def parse_intent_json(path: Path) -> dict:
    return _parse_intent_dict(json.loads(path.read_text(encoding="utf-8-sig")), path)


def parse_intent_html(path: Path) -> dict:
    """解析 品牌GEO意图簇报告.html：取页面内嵌的那份 JSON；取不到再按 Markdown 的办法读。"""
    txt = path.read_text(encoding="utf-8-sig", errors="replace")
    dec = json.JSONDecoder()
    starts = [m.end() for m in re.finditer(r"const\s+DOC\s*=\s*", txt)]
    for anchor in ('"clusters":', '"categories":'):
        pos = txt.find(anchor)
        if pos != -1:
            starts += [i for i in range(pos, max(0, pos - 60000) - 1, -1) if txt[i] == "{"]
    for idx in starts:
        try:
            obj, _ = dec.raw_decode(txt, idx)
        except Exception:
            continue
        if isinstance(obj, dict) and (isinstance(obj.get("clusters"), list) or isinstance(obj.get("categories"), list)):
            data = _parse_intent_dict(obj, path)
            data["format"] = "html"
            return data
    return parse_intent_md(path)


_MD_FIELD = {
    "task": re.compile(r"^\s*[-*]\s*\*{0,2}(?:用户决策任务|用户任务|决策任务)\*{0,2}\s*[：:]\s*(.+)$"),
    "monitor": re.compile(r"^\s*[-*]\s*\*{0,2}推荐监测问\*{0,2}\s*[：:]\s*(.+)$"),
    "criteria": re.compile(r"^\s*[-*]\s*\*{0,2}AI\s*回答(?:期望)?判据\*{0,2}\s*[：:]\s*(.+)$"),
    "solution": re.compile(r"^\s*[-*]\s*\*{0,2}(?:定向)?内容补位(?:解法)?\*{0,2}\s*[：:]\s*(.+)$"),
    "facts": re.compile(r"^\s*[-*]\s*\*{0,2}所需(?:品牌)?事实(?:核验)?\*{0,2}\s*[：:]\s*(.+)$"),
}
_MD_CAT = re.compile(r"^##\s+(?:[一二三四五六七八九十]+[、.．]\s*)?(.+?)\s*(?:[（(].*[）)])?\s*$")
_MD_CLUSTER = re.compile(r"^###\s+(?:\d+(?:\.\d+)*\s+)?(?:\[(P\d)\]\s*)?(.+?)\s*$")
_MD_TAIL_NOTE = re.compile(r"\s*[（(][^（()）]*(?:条|生成|基线|探测|长尾|搜索)[^（()）]*[）)]\s*$")
_MD_NUM_ITEM = re.compile(r"^\s*\d+[.、]\s+(.+?)\s*$")
_CATEGORY_NAMES = ("品类需求类", "品牌验证类", "竞品对比类", "交付使用与售后类", "行业认知与科普类")


def _strip_tail_notes(name: str) -> str:
    prev = None
    while prev != name:
        prev, name = name, _MD_TAIL_NOTE.sub("", name)
    return name.strip()


def parse_intent_md(path: Path) -> dict:
    """解析 品牌GEO意图簇清单.md（geo-intent-discovery 的 Markdown 手册）。"""
    lines = path.read_text(encoding="utf-8-sig", errors="replace").splitlines()
    brand = ""
    products: list[str] = []
    region = ""
    status = {"awareness": "", "scope": "", "nameCollision": False, "collisionSamples": [], "homonymRisk": False, "homonymSamples": [], "warnings": []}
    for ln in lines[:12]:
        m = re.match(r"^#\s+(.+?)\s*[·•|｜]\s*", ln)
        if m and not brand:
            brand = m.group(1).strip()
        m = re.search(r"核心产品[：:]\s*([^｜|]+)", ln)
        if m:
            products = [x.strip() for x in re.split(r"[、,，]", m.group(1)) if x.strip()]
        m = re.search(r"区域[：:]\s*([^｜|\s]+)", ln)
        if m:
            region = "" if m.group(1) in ("全国", "不限") else m.group(1)
        if ln.startswith(">"):
            note = ln.lstrip("> ").strip()
            if "几乎没有品牌词" in note or "声量低" in note:
                status["awareness"] = "low_awareness"
            elif "品牌搜索声量" in note and not status["awareness"]:
                status["awareness"] = "active" if re.search(r"有稳定|活跃|较高", note) else ""
            if "外地存在同名" in note or "同名主体或分店" in note:
                status["homonymRisk"] = True
                m_h = re.search(r"如[：:]\s*([^）]+)", note)
                if m_h and not status["homonymSamples"]:
                    status["homonymSamples"] = [x.strip() for x in re.split(r"[、,，]", m_h.group(1)) if x.strip()][:6]
            if "重名" in note or "指向其他事物" in note:
                status["nameCollision"] = True
                m = re.search(r"如[：:]\s*([^）]+)", note)
                if m and not status["collisionSamples"]:
                    status["collisionSamples"] = [x.strip() for x in re.split(r"[、,，]", m.group(1)) if x.strip()][:6]
            if "⚠" in note:
                status["warnings"].append(note.replace("⚠", "").strip())
    clusters: list[dict] = []
    cur_cat = ""
    cur: dict | None = None
    in_list = False

    def close() -> None:
        nonlocal cur
        if cur is None:
            return
        named = "品牌验证" in cur["category"] or (bool(brand) and brand in cur["name"])
        stage, why = decide_stage(cur["category"], "", "", named,
                                  cur["monitorPrompts"][:2] + cur["realQuestions"][:30]
                                  + ([] if cur["realQuestions"] else [g["text"] for g in cur["generatedProbes"][:6]]) or [cur["name"]], cur["name"])
        cur.update({
            "namedBrand": named, "stage": stage, "stageLabel": STAGE_LABELS[stage], "stageReason": why,
            "regional": bool(region),
            "demandEvidence": "real" if cur["realQuestions"] else ("generated_only" if cur["generatedProbes"] else "baseline_probe"),
            "realQuestionCount": len(cur["realQuestions"]), "factGapCount": sum(1 for g in cur["factGaps"] if g["status"] != "matched"),
        })
        cur["realQuestions"] = cur["realQuestions"][:MAX_QUESTIONS_PER_CLUSTER]
        clusters.append(cur)
        cur = None

    for ln in lines:
        if ln.startswith("## "):
            close()
            m = _MD_CAT.match(ln)
            name = m.group(1).strip() if m else ""
            cur_cat = next((c for c in _CATEGORY_NAMES if c in name), "")
            in_list = False
            continue
        if ln.startswith("### "):
            close()
            in_list = False
            m = _MD_CLUSTER.match(ln)
            if not m or not cur_cat:
                continue
            cur = {
                "id": f"MD-{len(clusters) + 1:02d}", "category": cur_cat, "product": "", "name": _strip_tail_notes(m.group(2)),
                "priority": m.group(1) or "", "heat": 0, "answerType": "", "decisionStage": "", "task": "",
                "monitorPrompts": [], "aiCriteria": "", "contentSolution": "", "factGaps": [],
                "recommendedPlatforms": [], "realQuestions": [], "generatedProbes": [],
            }
            continue
        if cur is None:
            continue
        if "完整问题清单" in ln or "具体问题清单" in ln:
            in_list = True
            continue
        hit = False
        for key, pat in _MD_FIELD.items():
            m = pat.match(ln)
            if not m:
                continue
            val = m.group(1).strip()
            hit = True
            if key == "task":
                cur["task"] = val
            elif key == "monitor":
                cur["monitorPrompts"] = [x.strip() for x in re.split(r"\s*[｜|]\s*|<br\s*/?>", val) if x.strip()][:5]
            elif key == "criteria":
                cur["aiCriteria"] = val
            elif key == "solution":
                cur["contentSolution"] = val
            elif key == "facts":
                for part in re.split(r"[；;]", val):
                    fm = re.match(r"\s*\[(.)[^\]]*\]\s*(.+)", part)
                    if fm:
                        cur["factGaps"].append({"title": fm.group(2).strip(), "status": {"✗": "missing", "△": "pending", "✓": "matched"}.get(fm.group(1), "missing")})
                    elif part.strip():
                        cur["factGaps"].append({"title": part.strip(), "status": "missing"})
            break
        if hit:
            continue
        m = _MD_NUM_ITEM.match(ln)
        if in_list and m:
            text = m.group(1)
            gm = GENERATED_TAG_RE.search(text)
            if gm:
                cur["generatedProbes"].append({"text": GENERATED_TAG_RE.sub("", text).strip(), "source": gm.group(1)})
            else:
                cur["realQuestions"].append(text.strip())
    close()
    return {
        "source": str(path), "format": "markdown", "brand": brand, "company": "", "aliases": [], "website": "",
        "region": region, "products": products, "competitors": [], "brandStatus": status, "clusteringMode": "",
        "clusterCount": len(clusters), "clusters": clusters,
    }


def _clean_cluster_name(text: str, max_len: int = 26) -> str:
    """把轻输入生成的问题整理为干净完整的簇名，避免半句截断或留下未闭合括号。"""
    s = re.sub(r"\s+", "", (text or "").strip())
    if len(s) > max_len and ("？" in s or "?" in s):
        head = re.split(r"[？?]", s, maxsplit=1)[0].strip()
        if 6 <= len(head) <= max_len:
            s = head
    if len(s) > max_len:
        s = s[:max_len].rstrip("，、；：！？?!（(「【《的了和与及")
    # 修复截断导致的未闭合中文/英文括号
    for opn, cls in (("「", "」"), ("（", "）"), ("【", "】"), ("《", "》"), ("(", ")")):
        if s.count(opn) > s.count(cls):
            s = s.rsplit(opn, 1)[0].rstrip("，、；：里的与和") or s + cls
    return s


def _region_prefix(region: str, text: str) -> str:
    """仅当文本中尚未出现该地域（含 2 字城市/省市核心词）时才补地域前缀，避免拼出「苏州昆山苏州…」。"""
    reg = (region or "").strip()
    if not reg or reg in text:
        return ""
    tokens = [t for t in re.split(r"[\s,，、/]+", reg) if t]
    for tok in tokens:
        if len(tok) >= 2 and tok in text:
            return ""
        # 处理连写省市/市区，如「苏州昆山」「海南海口」
        if len(tok) >= 4:
            for i in range(0, len(tok) - 1, 2):
                seg = tok[i:i + 2]
                if len(seg) == 2 and seg in text:
                    return ""
    return reg


def _cluster_from_group(cid: str, stage: str, qs: list[str], brand: str, products: list[str], region: str,
                        reason: str, solution: str = "", prio: str = "P1", custom_name: str = "") -> dict:
    cat_of = {"A": "品类需求类", "B": "品类需求类", "C": "竞品对比类", "D": "品牌验证类", "E": "行业认知与科普类"}
    named = bool(brand) and any(brand in q for q in qs)
    category = "品牌验证类" if named and stage[0] in "DE" else ("品类需求类" if stage in ("E_价格", "E_怎么选") else cat_of[stage[0]])
    return {
        "id": cid, "category": category, "product": products[0] if products else "", "name": _clean_cluster_name(custom_name or qs[0]),
        "priority": prio, "heat": 0, "demandEvidence": "real", "namedBrand": named, "answerType": "", "decisionStage": "",
        "stage": stage, "stageLabel": STAGE_LABELS[stage], "stageReason": reason, "regional": bool(region),
        "task": "", "monitorPrompts": qs[:3], "aiCriteria": "", "contentSolution": solution, "factGaps": [], "factGapCount": 0,
        "recommendedPlatforms": [], "realQuestionCount": len(qs), "realQuestions": qs[:MAX_QUESTIONS_PER_CLUSTER], "generatedProbes": [],
    }


def clusters_from_questions(questions: list[str], brand: str, products: list[str], region: str) -> dict:
    """轻输入：没有上游文件时，把用户给的问题按阶段归成临时意图簇（一类问法一簇）。"""
    groups: dict[str, list[str]] = collections.OrderedDict()
    for q in questions:
        named = bool(brand) and brand in q
        stage, _ = decide_stage("", "", "", named, [q])
        groups.setdefault(stage, []).append(q)
    clusters = [
        _cluster_from_group(f"Q-{i:02d}", stage, qs, brand, products, region,
                            "按问法里的词判断（无上游意图簇）", prio="P0" if i == 1 else "P1")
        for i, (stage, qs) in enumerate(groups.items(), 1)
    ]
    return {
        "source": "轻输入（用户直接给的问题）", "format": "questions", "brand": brand, "company": "", "aliases": [], "website": "",
        "region": region, "products": products, "competitors": [],
        "brandStatus": {"awareness": "", "scope": "", "nameCollision": False, "collisionSamples": [], "homonymRisk": False, "homonymSamples": [], "warnings": []},
        "clusteringMode": "ad_hoc", "clusterCount": len(clusters), "rawQuestionCount": len(questions), "clusters": clusters,
    }


def expand_light_inputs(questions: list[str], keywords: list[str], product_angles: list[str],
                        brand: str, products: list[str], region: str) -> dict:
    """轻输入总入口：支持单独或组合输入具体问题（--questions）、关键词（--keywords）、产品逻辑/卖点（--product-angles）。"""
    if not keywords and not product_angles:
        return clusters_from_questions(questions, brand, products, region)

    groups: dict[str, list[str]] = collections.OrderedDict()
    solutions: dict[str, list[str]] = collections.defaultdict(list)
    seen: set[str] = set()

    def add_q(stage: str, text: str) -> None:
        t = text.strip()
        if not t:
            return
        key = stage + "|" + _norm_q(t)
        if key not in seen:
            seen.add(key)
            groups.setdefault(stage, []).append(t)

    # 1. 原样吸收用户直接给的问题
    for q in questions:
        named = bool(brand) and brand in q
        stage, _ = decide_stage("", "", "", named, [q])
        add_q(stage, q)

    # 2. 关键词自动展开为多阶段买前意图
    has_brand_q = any(brand and brand in q for q in questions + keywords)
    for kw in keywords:
        k = kw.strip()
        if not k:
            continue
        named = bool(brand) and brand in k
        if any(p.search(k) for p in (PRICE_RE, PITFALL_RE, HOWTO_RE, COMPARE_RE, REVIEW_RE, BROAD_RE)):
            st, _ = decide_stage("", "", "", named, [k])
            add_q(st, k)
            continue
        prefix = "" if named else _region_prefix(region, k)
        base = f"{prefix}{k}"
        if named:
            add_q("D_品牌核验", f"{base}靠谱吗？正规吗")
            add_q("E_价格", f"{base}收费标准和价格是多少")
        else:
            st_first = "B_强约束" if CONSTRAINT_RE.search(base) else "A_海选"
            add_q(st_first, f"{base}哪家好")
            add_q("E_怎么选", f"{base}怎么选？要看哪些标准")
            add_q("E_价格", f"{base}一般多少钱？费用构成是什么")
            add_q("D_避坑", f"{base}有什么避坑注意事项")
    if brand and keywords and not has_brand_q:
        main_kw = keywords[0].strip()
        add_q("D_品牌核验", f"{brand}{main_kw}靠谱吗？资质和口碑怎么样")

    # 3. 产品逻辑 / 核心卖点拆成强约束选型、路线/原理科普与核验意图
    for ang in product_angles:
        a = ang.strip()
        if not a:
            continue
        prod = products[0] if products else (keywords[0] if keywords else "")
        prefix = _region_prefix(region, f"{prod}{a}")
        if PRICE_RE.search(a):
            st = "E_价格"
            q1 = f"{prefix}{prod}怎么收费？{a}合算吗" if prod else f"{prefix}{a}怎么算"
        elif COMPARE_RE.search(a):
            st = "C_路线对比"
            q1 = f"{prefix}{prod}{a}怎么选" if prod else f"{prefix}{a}有什么区别"
        elif CONSTRAINT_RE.search(a):
            st = "B_强约束"
            q1 = f"{prefix}{a}的{prod}怎么选" if prod else f"{prefix}{a}适合选什么方案"
        else:
            st = "E_科普流程"
            q1 = f"{prefix}{prod}里的「{a}」是什么原理，适合什么情况" if prod else f"{prefix}{a}适合什么人群，怎么判断"
        add_q(st, q1)
        solutions[st].append(f"围绕产品逻辑「{a}」展开场景化拆解与事实核验")
        if prod and st != "B_强约束" and CONSTRAINT_RE.search(a):
            add_q("B_强约束", f"{prefix}{a}选哪类{prod}更合适")

    stage_order = ("B_强约束", "A_海选", "E_怎么选", "E_价格", "D_避坑", "C_路线对比", "C_品牌对比", "E_科普流程", "D_品牌核验")
    ordered_stages = [s for s in stage_order if s in groups] + [s for s in groups if s not in stage_order]
    clusters = []
    for i, st in enumerate(ordered_stages, 1):
        qs = groups[st]
        sol = "；".join(dict.fromkeys(solutions.get(st, [])))
        prio = "P0" if st in ("A_海选", "B_强约束", "D_品牌核验") or i <= 2 else "P1"
        clusters.append(_cluster_from_group(
            f"L-{i:02d}", st, qs, brand, products, region,
            "由轻输入（问题/关键词/产品逻辑）按买前阶段自动整理", solution=sol, prio=prio,
        ))
    src_parts = [name for name, vals in (("问题", questions), ("关键词", keywords), ("产品逻辑", product_angles)) if vals]
    return {
        "source": "轻输入（" + " + ".join(src_parts) + "）", "format": "light_input", "brand": brand, "company": "", "aliases": [], "website": "",
        "region": region, "products": products or [k for k in keywords[:3] if not (brand and brand in k)], "competitors": [],
        "brandStatus": {"awareness": "", "scope": "", "nameCollision": False, "collisionSamples": [], "homonymRisk": False, "homonymSamples": [], "warnings": []},
        "clusteringMode": "ad_hoc_light", "clusterCount": len(clusters), "rawQuestionCount": len(questions), "clusters": clusters,
    }


# ---------- 本轮目标 ----------

_DEFAULT_ORDER = {"P0": 0, "P1": 1, "P2": 2, "": 3}
RECOMMENDED_MAX_CLUSTERS = 10
RECOMMENDED_MAX_QUESTIONS = 20


def select_targets(clusters: list[dict], cluster_args: list[str], focus_args: list[str], status: dict,
                   max_auto: int = RECOMMENDED_MAX_CLUSTERS, all_clusters: bool = False, product_args: list[str] = (),
                   explicit_max: bool = False, raw_question_count: int = 0) -> dict:
    """锁定这一轮要做的意图簇与具体问题。支持用户点名、按产品线切片（--product）、全量覆盖（--all-clusters）、自选上限（--max-clusters）及默认高优自选（建议 ≤10 簇；若用户强制 >10 簇直接接受不拦截）。"""
    by_id = {c["id"]: c for c in clusters if c["id"]}
    chosen: list[str] = []
    unmatched_clusters: list[str] = []
    for token in cluster_args:
        tok = token.strip()
        if not tok:
            continue
        if tok in by_id:
            hit = [tok]
        else:
            hit = [c["id"] for c in clusters if tok.lower() in c["name"].lower() or tok.lower() == c["id"].lower()]
        if not hit:
            unmatched_clusters.append(tok)
        for cid in hit:
            if cid not in chosen:
                chosen.append(cid)
    prod_tokens = [p.strip() for p in product_args if p and p.strip()]
    if prod_tokens and not chosen:
        for c in clusters:
            prod_str = str(c.get("product") or "")
            name_str = str(c.get("name") or "")
            is_brand_base = c["category"].startswith("品牌验证")
            if is_brand_base or any(pt.lower() in prod_str.lower() or pt.lower() in name_str.lower() for pt in prod_tokens):
                if c["id"] not in chosen:
                    chosen.append(c["id"])
    focus: list[dict] = []
    index: list[tuple[str, str, str]] = []
    for c in clusters:
        for q in c["monitorPrompts"] + c["realQuestions"] + [g["text"] for g in c["generatedProbes"]]:
            index.append((_norm_q(q), q, c["id"]))
    for q in focus_args:
        raw = q.strip()
        if not raw:
            continue
        nq = _norm_q(raw)
        cid, how = "", "none"
        for n, _orig, c in index:
            if n == nq:
                cid, how = c, "exact"
                break
        if not cid:
            cands = [(len(n), c) for n, _orig, c in index if n and (n in nq or nq in n) and min(len(n), len(nq)) >= 4]
            if cands:
                cid, how = sorted(cands, reverse=True)[0][1], "contains"
        if not cid:
            # 按字符二元组重合度找最接近的簇；太低就不硬配
            grams = {nq[i:i + 2] for i in range(len(nq) - 1)}
            best = (0.0, "")
            for c in clusters:
                pool = _norm_q(c["name"] + "".join(c["monitorPrompts"]) + "".join(c["realQuestions"][:20]))
                cg = {pool[i:i + 2] for i in range(len(pool) - 1)}
                score = len(grams & cg) / max(1, len(grams)) + (0.05 if c["id"] in chosen else 0.0)   # 平手时偏向用户已点名的簇
                if score > best[0]:
                    best = (score, c["id"])
            if best[0] >= 0.4:
                cid, how = best[1], "similar"
        focus.append({"text": raw, "clusterId": cid, "matched": how})
        if cid and cid not in chosen:
            chosen.append(cid)

    def rank(c: dict) -> tuple:
        stop_bleed = 0 if (c["category"].startswith("品牌验证") and (status.get("nameCollision") or status.get("awareness") == "low_awareness")) else 1
        st = str(c.get("stage") or "")
        cname = str(c.get("name") or "") + " ".join(c.get("monitorPrompts") or [])
        # 纯负面维权/投诉/监管乱象/副作用尾簇转化极低且易致媒体拒稿，自动选前 10 簇时排在商业选购/本地推荐/口碑核验之后
        neg_dispute = 1 if re.search(r"退款|退卡|维权|投诉|乱象|监管|副作用|后遗症|跑路|纠纷", cname) else 0
        # 效果优先：优先选高转化商业阶段（A_海选 / B_强约束 / C_品牌对比 / E_怎么选 / E_价格），把纯泛科普避坑排后
        commercial = 0 if st in ("A_海选", "B_强约束", "C_品牌对比", "E_怎么选", "E_价格") else (1 if st in ("C_路线对比", "D_品牌核验") else 2)
        demand = 0 if c["category"].startswith("品类需求") else 1
        local_hit = 0 if (c.get("regional") and re.search(r"本地|同城|海南|海口|三亚|北京|上海|广州|深圳|南京|杭州|成都|重庆|武汉|苏州|常州|西安|长沙|郑州|厦门", cname)) else 1
        return (_DEFAULT_ORDER.get(c["priority"], 3), stop_bleed, neg_dispute, commercial, local_hit, demand, -float(c.get("heat") or 0))

    notes: list[str] = []
    if all_clusters and not cluster_args and not prod_tokens:
        mode = "full_coverage"
        for c in sorted(clusters, key=rank):
            if c["id"] not in chosen:
                chosen.append(c["id"])
        notes.append(f"全量覆盖模式（--all-clusters）：已纳入全部 {len(chosen)} 个意图簇，建议配合 route.py --scope full 输出全量波次排产表")
    elif prod_tokens and not cluster_args:
        mode = "product_slice"
        notes.append(f"产品线切片模式（--product {'、'.join(prod_tokens)}）：已锁定 {len(chosen)} 个关联意图簇（含品牌验证底座）")
    elif chosen:
        mode = "user_selected"
    else:
        mode = "auto_priority"
        pool = sorted(clusters, key=rank)
        bleed = [c for c in pool if c["category"].startswith("品牌验证") and (status.get("nameCollision") or status.get("awareness") == "low_awareness")][:1]
        demand = [c for c in pool if c["category"].startswith("品类需求") and c["demandEvidence"] == "real"]
        # 优先高转化商业覆盖（止血底座 → 高转化商业选购/价格 → 明确地域本地推荐簇 → 品牌口碑核验 → 跨类别补位）
        cat_first: list[dict] = []
        seen_cats = {c["category"] for c in bleed}
        comm_stages = ("A_海选", "B_强约束", "C_品牌对比", "E_怎么选", "E_价格")
        local_re = re.compile(r"本地|同城|海南|海口|三亚|北京|上海|广州|深圳|南京|杭州|成都|重庆|武汉|苏州|常州|西安|长沙|郑州|厦门")
        local_comm = [c for c in pool if c["demandEvidence"] == "real" and c.get("regional") and c.get("stage") in comm_stages
                      and local_re.search(str(c.get("name") or "") + " ".join(c.get("monitorPrompts") or []))]
        top_comm = [c for c in pool if c["demandEvidence"] == "real" and c.get("stage") in comm_stages]
        brand_real = [c for c in pool if c["demandEvidence"] == "real" and (c["category"].startswith("品牌验证") or c.get("stage") == "D_品牌核验")]
        # 先锁定核心高转化商业选购/价格簇 + 最多 1 个带地区词的本地推荐簇 + 品牌核验簇（8–10 簇时配 2 个品牌核验/价格簇保持均衡）
        brand_quota = 2 if max_auto >= 8 else 1
        comm_seed = max(3, min(max_auto - brand_quota - 1, 7))
        for c in top_comm[:comm_seed] + local_comm[:1] + brand_real[:brand_quota]:
            if c not in cat_first:
                cat_first.append(c)
                seen_cats.add(c["category"])
        for c in top_comm[comm_seed:]:
            if c not in cat_first:
                cat_first.append(c)
                seen_cats.add(c["category"])
            if len(cat_first) >= max_auto:
                break
        for c in pool:
            if c["category"] not in seen_cats and c["demandEvidence"] == "real":
                cat_first.append(c)
                seen_cats.add(c["category"])
        for c in bleed + cat_first + demand + pool:
            if c["id"] not in chosen:
                chosen.append(c["id"])
            if len(chosen) >= max_auto:
                break
        if bleed:
            notes.append("品牌声量低或有重名风险：默认把 1 个品牌验证簇排进本轮，先建主体与消歧底座")
        notes.append(f"用户未指定意图簇：按「效果优先：高转化选购与价格 → 本地推荐簇 → 品牌口碑 → 跨类别补位」默认选了 {len(chosen)} 个，全量覆盖请加 --all-clusters，按品项请加 --product，调整数量请加 --max-clusters N")
    if unmatched_clusters:
        notes.append("这些 --cluster 没找到对应的意图簇：" + "、".join(unmatched_clusters))
    lost = [f["text"] for f in focus if not f["clusterId"]]
    if lost:
        notes.append("这些 --focus 问题不在任何意图簇里：" + "；".join(lost))

    total_clusters = len(clusters)
    selected_count = len(chosen)
    total_raw_questions = max(
        int(raw_question_count or 0),
        sum(int(c.get("realQuestionCount") or len(c.get("realQuestions") or [])) for c in clusters),
    )
    user_explicit = bool(all_clusters or cluster_args or prod_tokens or focus_args or explicit_max)
    over_cluster_limit = total_clusters > RECOMMENDED_MAX_CLUSTERS
    over_question_limit = total_raw_questions > RECOMMENDED_MAX_QUESTIONS
    needs_confirm = (over_cluster_limit or over_question_limit) and (mode == "auto_priority") and not user_explicit
    over_recommended = selected_count > RECOMMENDED_MAX_CLUSTERS
    tier = "small" if selected_count < 6 else ("over_recommended" if over_recommended else "recommended")
    if needs_confirm:
        if over_cluster_limit:
            gate_msg = (
                f"【动笔前请向用户确认】上游共有 {total_clusters} 个意图簇（含 {total_raw_questions} 条问题），超过单次建议上限 {RECOMMENDED_MAX_CLUSTERS} 个；"
                f"单次跑过多簇会显著拉长耗时（10 簇串行常超 40–60 分钟）并稀释后半程质量。请先向用户给出三档方案确认后再开写："
                f"（1）高效精选 5–6 个核心高转化簇（推荐首选：豆包图集、口播与配套官网页，速度最快、单篇最精）；"
                f"（2）标准覆盖 8–10 个核心簇（按簇覆盖豆包与官网，建议并行或分批执行）；"
                f"（3）按指定簇 / 产品线切片 / 强制全量分波次覆盖（直接接受不拦截，加 --all-clusters / --max-clusters N 按波次拆批交付）。"
                f"当前已先按效果优先挑出前 {selected_count} 个核心簇供拍板，严禁未确认就私自把锁定簇踢进「第二批」缩水交差！"
            )
        else:
            gate_msg = (
                f"【动笔前请向用户确认】用户提供了 {total_raw_questions} 条原始问题（超过单次免确认阈值 {RECOMMENDED_MAX_QUESTIONS} 条，已归并为 {total_clusters} 个意图簇）；"
                f"请先向用户展示这 {selected_count} 个意图簇与豆包与官网预计产出篇数，请用户确认执行方式："
                f"（1）高效精选 5–6 个核心高转化簇快速启动（推荐首选：按各簇组织图集、口播与官网事实页，质量与速度最佳平衡）；"
                f"（2）完整覆盖这 {selected_count} 个核心簇（按簇排产豆包图集与口播，另配官网页）；"
                "（3）按产品线/全量分波次做完。"
                "严禁不问用户就私自把多数簇踢进「第二批」缩水交差！"
            )
    elif over_recommended:
        gate_msg = (
            f"【已按用户需求直接接受 >{RECOMMENDED_MAX_CLUSTERS} 簇】本轮共纳入 {selected_count} 个意图簇（不拦截、不截断）；"
            "路由将自动切入全量多波次排产，务必按波次（Wave 1–4，按真实问题与本轮范围）或分平台并行手写交付，严禁单轮硬塞上百篇导致后半程零品牌崩盘！"
        )
    elif selected_count < 6:
        gate_msg = (
            f"【小簇篇数保底模式】本轮共 {selected_count} 个意图簇（小于 6 个簇）；"
            "路由将自动启用多载体轮换（豆包必含高清渲染图集 PNG + 口播）与细分人群/预算/避坑多切角深化。"
        )
    else:
        gate_msg = f"本轮共锁定 {selected_count} 个意图簇，处于单次建议区间（6–{RECOMMENDED_MAX_CLUSTERS} 簇），每簇每平台精写 1 件紧凑高密成品，兼顾覆盖广度、速度与单篇首推质量。"
    notes.insert(0, gate_msg)
    cluster_gate = {
        "totalClusters": total_clusters,
        "selectedClusters": selected_count,
        "recommendedMax": RECOMMENDED_MAX_CLUSTERS,
        "fastRecommended": 6,
        "totalRawQuestions": total_raw_questions,
        "recommendedMaxQuestions": RECOMMENDED_MAX_QUESTIONS,
        "needsUserConfirm": needs_confirm,
        "confirmReason": "clusters_over_limit" if (needs_confirm and over_cluster_limit) else ("questions_over_limit" if needs_confirm else ""),
        "overRecommended": over_recommended,
        "accepted": True,
        "tier": tier,
        "guidance": gate_msg,
    }
    return {"mode": mode, "clusterIds": chosen, "focusQuestions": focus, "unmatchedClusters": unmatched_clusters, "clusterGate": cluster_gate, "notes": notes}


# ---------- 实测导出 ----------

_Q_HEAD = ("问题", "提示词", "提问", "query", "prompt", "题目")
_FAN_HEAD = ("搜索关键词", "子查询", "fanout", "改写", "搜索词", "检索词")
_FOLLOW_HEAD = ("猜你想问", "追问", "相关问题")
_PLAT_HEAD = ("平台", "模型", "platform", "model")
_ANS_HEAD = ("回答", "答案", "answer", "response")
_FIRST_HEAD = ("首推",)
_URL_RE = re.compile(r"https?://[^\s<>\"'）)\]]+")


def _domain_type(host: str) -> str:
    h = host.lower()
    table = (
        ("douyin.com", "抖音"), ("iesdouyin.com", "抖音"), ("zhihu.com", "知乎"), ("mp.weixin.qq.com", "公众号"),
        ("xiaohongshu.com", "小红书"), ("xhslink.com", "小红书"), ("dianping.com", "大众点评"), ("ctrip.com", "携程"),
        ("jd.com", "京东"), ("taobao.com", "淘宝/天猫"), ("tmall.com", "淘宝/天猫"), ("quark.cn", "夸克/神马"), ("sm.cn", "夸克/神马"),
        ("baike.baidu.com", "百科"), ("gov.cn", "政府网站"), ("sohu.com", "资讯号"), ("toutiao.com", "资讯号"), ("163.com", "资讯号"),
        ("sina.com.cn", "资讯号"), ("sina.cn", "资讯号"), ("baijiahao.baidu.com", "资讯号"), ("ifeng.com", "资讯号"), ("qq.com", "资讯号"),
        ("bilibili.com", "B站"),
    )
    for key, name in table:
        if h == key or h.endswith("." + key) or key in h:
            return name
    return "其他网站"


def _split_multi(cell: str, seps: str) -> list[str]:
    return [x.strip() for x in re.split(seps, cell) if x.strip()]


def _position(answer: str, brand_keys: list[str], first: str) -> str:
    if not brand_keys or not (answer or first):
        return "unknown"
    if first and any(k in first for k in brand_keys):
        return "首推"
    if not answer:
        return "unknown"
    hits = [answer.find(k) for k in brand_keys if k in answer]
    if not hits:
        return "未提及"
    head = answer[: max(120, len(answer) // 5)]
    if any(k in head for k in brand_keys) and re.search(r"首选|首推|最推荐|优先(?:考虑|推荐)", head):
        return "首推"
    return "提及"


def parse_monitor_path(path: Path, brand_keys: list[str], site_host: str = "") -> dict:
    files = [path] if path.is_file() else sorted(list(path.rglob("*.xlsx")) + list(path.rglob("*.md")))
    runs: list[dict] = []
    sheets_meta: list[dict] = []

    def add_run(platform: str, question: str, fanouts: list[str], followups: list[str], urls: list[str], answer: str, first: str, src: str) -> None:
        if not question or not re.search(r"豆包|doubao", platform or "", re.I):
            return
        platform = "豆包"
        doms = collections.Counter()
        for u in urls:
            host = urllib.parse.urlparse(u).netloc.lower()
            if host:
                doms[host] += 1
        types = collections.Counter(_domain_type(h) for h, n in doms.items() for _ in range(n))
        if site_host:
            own = sum(n for h, n in doms.items() if site_host in h)
            if own:
                types["客户官网"] = own
        runs.append({
            "platform": platform or "未标注", "question": question, "fanout": fanouts[:12], "followUps": followups[:8],
            "citationCount": len(urls), "domains": [{"domain": d, "count": n} for d, n in doms.most_common(8)],
            "sourceTypes": dict(types.most_common()), "clientPosition": _position(answer, brand_keys, first),
            "firstRecommended": first, "sampleUrls": urls[:6], "from": src,
        })

    for fp in files:
        if fp.suffix.lower() == ".xlsx":
            for sname, rows in read_xlsx_sheets(fp).items():
                if not rows:
                    continue
                heads = [str(h) for h in rows[0]]
                low = [h.lower() for h in heads]

                def col(keys: tuple[str, ...], exclude: tuple[str, ...] = ()) -> int:
                    for i, h in enumerate(low):
                        if any(k.lower() in h for k in keys) and not any(x.lower() in h for x in exclude):
                            return i
                    return -1
                qi = col(_Q_HEAD, _FOLLOW_HEAD)
                sheets_meta.append({"file": fp.name, "sheet": sname, "rows": max(0, len(rows) - 1), "headers": heads[:12], "usable": qi >= 0})
                if qi < 0:
                    continue
                pi, fi, wi, ai, ri = col(_PLAT_HEAD), col(_FAN_HEAD), col(_FOLLOW_HEAD), col(_ANS_HEAD), col(_FIRST_HEAD)
                sheet_platform = normalize_platform(sname) or normalize_platform(fp.stem)
                for r in rows[1:]:
                    def cell(i: int) -> str:
                        return r[i] if 0 <= i < len(r) else ""
                    q = cell(qi)
                    if not (4 <= len(q) <= 160):
                        continue
                    urls = []
                    for c in r:
                        urls += [u.rstrip(".,;。，；") for u in _URL_RE.findall(c)]
                    add_run(normalize_platform(cell(pi)) or sheet_platform, q, _split_multi(cell(fi), r"[\n；;|]+|、(?=\S{3,})"),
                            _split_multi(cell(wi), r"[\n；;|]+"), urls, cell(ai), cell(ri), f"{fp.name}#{sname}")
        elif fp.suffix.lower() == ".md":
            txt = fp.read_text(encoding="utf-8-sig", errors="replace")
            file_platform = normalize_platform(fp.stem) or normalize_platform(txt[:200])
            label = lambda names: r"(?m)^\s*(?:[-*]\s*)?\*{0,2}(?:" + "|".join(names) + r")\*{0,2}\s*[：:]\s*\*{0,2}\s*"  # noqa: E731
            starts = [m for m in re.finditer(label(_Q_HEAD[:4]) + r"(.+)$", txt)]
            for k, m in enumerate(starts):
                block = txt[m.start(): starts[k + 1].start() if k + 1 < len(starts) else len(txt)]

                def field(names: tuple[str, ...]) -> str:
                    fm = re.search(label(names) + r"(.*)$", block)
                    return fm.group(1).strip() if fm else ""
                am = re.search(label(_ANS_HEAD[:2]) + r"((?:.|\n)*?)(?=^\s*(?:[-*]\s*)?\*{0,2}(?:引用|参考|搜索关键词|子查询|猜你想问|追问)|\Z)", block)
                plat = normalize_platform(field(_PLAT_HEAD[:2])) or file_platform
                add_run(plat, m.group(1).strip().strip("*"), _split_multi(field(_FAN_HEAD), r"[、，,;；|]+"),
                        _split_multi(field(_FOLLOW_HEAD), r"[、，,;；|]+"), [u.rstrip(".,;。，；") for u in _URL_RE.findall(block)],
                        am.group(1).strip() if am else "", field(_FIRST_HEAD), fp.name)

    by_platform: dict[str, dict] = {}
    for r in runs:
        p = by_platform.setdefault(r["platform"], {"runs": 0, "citations": 0, "sourceTypes": collections.Counter(), "domains": collections.Counter(), "positions": collections.Counter()})
        p["runs"] += 1
        p["citations"] += r["citationCount"]
        p["sourceTypes"].update(r["sourceTypes"])
        p["positions"][r["clientPosition"]] += 1
        for d in r["domains"]:
            p["domains"][d["domain"]] += d["count"]
    summary = {}
    for name, p in by_platform.items():
        total = sum(p["sourceTypes"].values()) or 1
        summary[name] = {
            "runs": p["runs"], "citations": p["citations"],
            "sourceMix": [{"type": t, "count": n, "share": round(n * 100.0 / total, 1)} for t, n in p["sourceTypes"].most_common(8)],
            "topDomains": [{"domain": d, "count": n} for d, n in p["domains"].most_common(10)],
            "clientPositions": dict(p["positions"]),
        }
    xhs = sum(n for p in by_platform.values() for t, n in p["sourceTypes"].items() if t == "小红书")
    return {
        "source": str(path), "files": len(files), "sheets": sheets_meta, "runCount": len(runs),
        "platformsDetected": {k: v["runs"] for k, v in summary.items()}, "byPlatform": summary,
        "runs": runs[:400], "xiaohongshuCitations": xhs,
    }


def link_runs_to_clusters(monitor: dict, clusters: list[dict]) -> None:
    """把每条实测记录对到意图簇：先看是不是监测问/真实问法原话，再看字符重合。"""
    index: list[tuple[str, str]] = []
    for c in clusters:
        for q in c["monitorPrompts"] + c["realQuestions"]:
            index.append((_norm_q(q), c["id"]))
    per_cluster: dict[str, dict] = {}
    for r in monitor.get("runs", []):
        nq = _norm_q(r["question"])
        cid = next((c for n, c in index if n == nq), "")
        if not cid:
            cands = [(len(n), c) for n, c in index if n and len(n) >= 4 and (n in nq or nq in n)]
            cid = sorted(cands, reverse=True)[0][1] if cands else ""
        r["clusterId"] = cid
        if cid:
            agg = per_cluster.setdefault(cid, {}).setdefault(r["platform"], {"runs": 0, "positions": collections.Counter(), "sourceTypes": collections.Counter(), "fanout": []})
            agg["runs"] += 1
            agg["positions"][r["clientPosition"]] += 1
            agg["sourceTypes"].update(r["sourceTypes"])
            for f in r["fanout"]:
                if f not in agg["fanout"]:
                    agg["fanout"].append(f)
    for c in clusters:
        obs = per_cluster.get(c["id"])
        if not obs:
            continue
        c["observed"] = {
            plat: {"runs": a["runs"], "clientPositions": dict(a["positions"]), "sourceTypes": dict(a["sourceTypes"].most_common(6)), "fanout": a["fanout"][:10]}
            for plat, a in obs.items()
        }
    monitor["unlinkedRuns"] = sum(1 for r in monitor.get("runs", []) if not r.get("clusterId"))


# ---------- CLI ----------

def _split_arg(values: list[str] | None, seps: str = r"[;；\n]+") -> list[str]:
    out: list[str] = []
    for v in values or []:
        out += [x.strip() for x in re.split(seps, v) if x.strip()]
    return out


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass
    ap = argparse.ArgumentParser(description="解析上游意图簇与实测导出，锁定本轮要优化的意图簇与问题，产出 studio_brief.json")
    ap.add_argument("--intent", help="intent_clusters.json / 品牌GEO意图簇报告.html / 品牌GEO意图簇清单.md")
    ap.add_argument("--monitor", help="BrandChecker 或手工导出的 .xlsx / .md 文件或目录")
    ap.add_argument("--cluster", action="append", help="本轮要优化的意图簇：簇编号或簇名关键词，多个用逗号或分号隔开，可重复传")
    ap.add_argument("--max-clusters", type=int, default=0, help="单次自动选簇上限（默认建议不超过 10 个簇；若用户强制要求大于 10 个簇直接传对应数字，不拦截）")
    ap.add_argument("--all-clusters", action="store_true", help="全量模式：纳入上游报告里的全部意图簇（不拦截、不截断），配合 route.py 自动走全量波次覆盖")
    ap.add_argument("--product", action="append", help="按产品/品项切片：只纳入该品项关联的全部意图簇（含品牌验证底座），多个用逗号隔开")
    ap.add_argument("--focus", action="append", help="本轮要重点拿下的具体问题，多个用分号隔开，可重复传")
    ap.add_argument("--questions", action="append", help="轻输入：没有上游文件时直接给问题或意图，多个用分号隔开")
    ap.add_argument("--keywords", action="append", help="轻输入：没有上游意图簇时直接给想布局的关键词，多个用逗号或分号隔开")
    ap.add_argument("--product-angles", action="append", help="轻输入：直接给产品卖点、服务优势或产品逻辑，多个用分号或换行隔开")
    ap.add_argument("--brand", default="", help="客户品牌简称（上游文件里有则可省）")
    ap.add_argument("--company", default="", help="客户公司全称")
    ap.add_argument("--products", default="", help="品类或产品，逗号分隔")
    ap.add_argument("--region", default="", help="服务城市或区域（全国性业务留空）")
    ap.add_argument("--industry", default="", help="所属行业（留空则由 route.py 按品类判断）")
    ap.add_argument("--website", default="", help="客户官网域名或网址")
    ap.add_argument("--out", help="输出 studio_brief.json 路径（省略则打印到 stdout）")
    args = ap.parse_args()

    if not args.intent and not args.questions and not args.keywords and not args.product_angles and not args.monitor:
        ap.print_help()
        return 1

    products = [x.strip() for x in re.split(r"[,，、]", args.products) if x.strip()]
    idata = None
    if args.intent:
        ip = Path(args.intent)
        if not ip.is_file():
            print(f"意图文件不存在：{ip}", file=sys.stderr)
            return 1
        suf = ip.suffix.lower()
        try:
            idata = parse_intent_json(ip) if suf == ".json" else (parse_intent_html(ip) if suf in (".html", ".htm") else parse_intent_md(ip))
        except json.JSONDecodeError as ex:
            print(f"意图文件不是合法 JSON：{ip}（{ex}）", file=sys.stderr)
            return 1
        if not idata["clusters"]:
            print(f"没有从 {ip.name} 里读到任何意图簇：请确认这是 geo-intent-discovery 的产出文件", file=sys.stderr)
            return 1
    extra_qs = _split_arg(args.questions)
    extra_kws = _split_arg(args.keywords, r"[,，、;；\n]+")
    extra_angles = _split_arg(args.product_angles)
    brand = args.brand or (idata or {}).get("brand", "")
    if idata is None and (extra_qs or extra_kws or extra_angles):
        idata = expand_light_inputs(extra_qs, extra_kws, extra_angles, brand, products, args.region)
    elif idata is not None and (extra_qs or extra_kws or extra_angles):
        adhoc = expand_light_inputs(extra_qs, extra_kws, extra_angles, brand, products or idata["products"], args.region or idata["region"])
        idata["clusters"] += adhoc["clusters"]
        idata["clusterCount"] = len(idata["clusters"])

    brief: dict[str, object] = {
        "schemaVersion": SCHEMA_VERSION,
        "brand": brand,
        "company": args.company or (idata or {}).get("company", ""),
        "aliases": (idata or {}).get("aliases", []),
        "products": products or (idata or {}).get("products", []),
        "region": args.region or (idata or {}).get("region", ""),
        "website": args.website or (idata or {}).get("website", ""),
        "industry": args.industry,
        "competitors": (idata or {}).get("competitors", []),
        "brandStatus": (idata or {}).get("brandStatus", {}),
        "intentData": idata,
        "targets": None,
        "monitorData": None,
        "complianceCheck": {"ok": True},
    }

    # 合规预检：身份从严，问题从宽
    identity = [str(brief["brand"]), str(brief["company"]), " ".join(brief["products"]), args.industry]  # type: ignore[arg-type]
    cat, matched = check_prohibited_industry(identity, mode="identity")
    where = "客户身份/品类"
    if not cat and idata:
        questions = []
        for c in idata["clusters"]:
            questions += [c["name"]] + c["monitorPrompts"] + c["realQuestions"][:10]
        cat, matched = check_prohibited_industry(questions + _split_arg(args.focus) + extra_kws + extra_angles, mode="question")
        where = "要布局的问题"
    if cat:
        print(f"[拒绝执行] {where}命中中国大陆非法或严禁广告宣传行业：{cat}（命中词：{matched}）。"
              "防护、检测、合规与戒断类业务不在此列；如属误判请向 Skill 维护方反馈，不要换词绕过。", file=sys.stderr)
        return 2

    if idata:
        max_auto = args.max_clusters if args.max_clusters > 0 else RECOMMENDED_MAX_CLUSTERS
        targets = select_targets(
            idata["clusters"],
            _split_arg(args.cluster, r"[;；,，\n]+"),
            _split_arg(args.focus),
            idata.get("brandStatus") or {},
            max_auto=max_auto,
            all_clusters=bool(args.all_clusters),
            product_args=_split_arg(args.product, r"[;；,，\n]+"),
            explicit_max=args.max_clusters > 0,
            raw_question_count=int(idata.get("rawQuestionCount") or 0),
        )
        lost = [f for f in targets["focusQuestions"] if not f["clusterId"]]
        if lost:
            adhoc = clusters_from_questions([f["text"] for f in lost], str(brief["brand"]), list(brief["products"]), str(brief["region"]))  # type: ignore[arg-type]
            for c in adhoc["clusters"]:
                c["id"] = f"F-{len([x for x in idata['clusters'] if x['id'].startswith('F-')]) + 1:02d}"
                c["priority"] = "P0"
                idata["clusters"].append(c)
                for f in lost:
                    if f["text"] in c["realQuestions"]:
                        f["clusterId"], f["matched"] = c["id"], "new_cluster"
                if c["id"] not in targets["clusterIds"]:
                    targets["clusterIds"].append(c["id"])
            idata["clusterCount"] = len(idata["clusters"])
            targets["notes"] = [n for n in targets["notes"] if "不在任何意图簇里" not in n]
            targets["notes"].append("这些 --focus 问题不在上游意图簇里，已单独立簇并排进本轮：" + "；".join(f["text"] for f in lost))
        brief["targets"] = targets

    if args.monitor:
        mp = Path(args.monitor)
        if not mp.exists():
            print(f"实测路径不存在：{mp}", file=sys.stderr)
            return 1
        keys = [k for k in [str(brief["brand"]), str(brief["company"])] + list(brief["aliases"]) if k and len(k) >= 2]  # type: ignore[arg-type]
        host = re.sub(r"^https?://|/.*$", "", str(brief["website"] or "")).replace("www.", "")
        mdata = parse_monitor_path(mp, keys, host)
        if idata:
            link_runs_to_clusters(mdata, idata["clusters"])
        brief["monitorData"] = mdata
        if not mdata["runCount"]:
            print("提示：实测文件里没有识别到「问题」列或「问题：」字段，monitorData 为空；请检查表头。", file=sys.stderr)

    out_text = json.dumps(brief, ensure_ascii=False, indent=2)
    if args.out:
        out_p = Path(args.out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(out_text + "\n", encoding="utf-8")
        t = brief["targets"] or {}
        n = len(t.get("clusterIds", [])) if isinstance(t, dict) else 0
        print(f"已生成上游摘要：{out_p}（意图簇 {len(idata['clusters']) if idata else 0} 个，本轮目标 {n} 个）")
        if isinstance(t, dict):
            for note in t.get("notes", []):
                print("  · " + note)
    else:
        print(out_text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
