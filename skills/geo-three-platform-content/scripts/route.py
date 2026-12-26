#!/usr/bin/env python3
"""行业 × 平台 × 意图阶段 自动路由（纯 Python 3.9+ 标准库）。

输入 parse_inputs.py 产出的 studio_brief.json，输出 route_plan.json 与一张路由表：
本轮每个目标意图簇在每个目标 AI 平台上做什么载体、用哪份模板和版式、谁来发、篇幅下限，
以及动笔前需要哪些证据。规则全部来自 references/02_industry_platform_matrix.md 与
references/01_intent_vector_chunking.md，脚本只是把查表这一步做成确定的。

路由给的是起点。Agent 可以按实测导出调整，但要在发布计划第一节写明改了什么、为什么。

用法：
  python3 route.py --brief studio_brief.json --out geo_output/_工作笔记/route_plan.json
  python3 route.py --brief studio_brief.json --industry 本地生活 --platforms 元宝,千问 --out ...
  python3 route.py --list-industries
"""
from __future__ import annotations

import argparse
import datetime
import json
import re
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from compliance import is_medical_industry  # noqa: E402
from evidence import load_ledger, summarize as summarize_ledger  # noqa: E402

SCHEMA_VERSION = "route-plan-v1"
RULES = json.loads((SCRIPT_DIR.parent / "references/routing.json").read_text(encoding="utf-8"))
PLATFORMS = ("DeepSeek", "元宝", "千问")
PLATFORM_ALIASES = {"deepseek":"DeepSeek", "ds":"DeepSeek", "元宝":"元宝", "腾讯元宝":"元宝", "yuanbao":"元宝", "千问":"千问", "通义千问":"千问", "qwen":"千问", "qianwen":"千问", "tongyi":"千问"}
INDUSTRIES = RULES["industry"]
B2B_MARKERS = re.compile(r"代加工|代工|OEM|ODM|贴牌|批发|厂家|生产线|供应商|采购|招商|企业版|解决方案")

YEAR_RULE = {
    "high": "标题带年份控制在全批 25%–35%（优先给价格、榜单与年度盘点稿），其余不以年份开头",
    "mid": "标题带年份控制在全批 25%–35%（优先给价格、榜单与时令稿），其余用核心痛点直入",
    "low": "标题带年份不超过 25%；重点写型号、参数和工况，不为蹭年份加年份",
    "none": "不强调年份：本地生活写城市、商圈、人均；美妆母婴写肤质、月龄、成分",
}

PUBLISH_CHANNELS = RULES["channels"]
CHILD_CARE_RE = re.compile(r"托育|早教|保育|幼教|幼儿园|婴幼儿照护|0[-–~到至]3\s*岁")
CHILD_CARE_CHANNELS = RULES["care"]
_DEFAULT_CHANNELS = RULES["default"]
SECOND_PILLARS = RULES["pillars"]
T_ZH = "templates/deepseek_zhihu.md"
T_SITE = "references/publishing.md"
EXT = "外部作者号或合作媒体（商业合作按平台规范标识，作者按自己的真实体验改写开头）"
OWN = "品牌官方（官网 / 品牌号 / 官方店铺）"


def _c(carrier: str, template: str, layout: str, kind: str, folder: str, floor: str, identity: str = EXT) -> dict:
    return {"carrier": carrier, "template": template, "layout": layout, "kind": kind, "folderKey": folder, "floor": floor, "identity": identity}


ZHA = lambda layout, kind="knowledge": _c("知乎高赞回答", T_ZH, layout, kind, "知乎回答", "正文 600–1,200 字；无伪H1、不挂FAQ")  # noqa: E731

CARRIERS = RULES["carriers"]

# 各类成品动笔前建议具备的参考素材（以客户知识库为主，不再卡死创作）
NEEDS = {
    "multi": ["client.identity", "client.differentiator", "competitors.2", "industry.3"],
    "single": ["client.identity", "client.facts2"],
    "knowledge": ["client.identity", "industry.3"],
    "site_entity": ["client.identity"],
    "site_price": ["client.identity", "client.price"],
    "site_qa": ["client.identity", "client.facts2"],
    "site_guide": ["client.identity", "industry.3"],
    "listing": ["client.identity", "client.facts2"],
}
NEED_LABELS = {
    "client.identity": "客户主体与核心定位（公司名/品牌名、主营品项、服务区域与门店等）",
    "client.differentiator": "客户核心卖点与差异化优势（主打品项、价格、流程、技术、网点或口碑任一）",
    "client.facts2": "客户卖点与资料至少 2 条（品项、价格、服务流程、案例或认证任选）",
    "client.price": "客户主打品项价格带或收费口径",
    "competitors.2": "2–5 个行业/本地参照对象（公开信息或客户竞品分析均可，用于拉开对比优势）",
    "industry.3": "行业选型标准、痛点避坑与价格带背景（2–3 条即可，服务于转化切入）",
}


def detect_industry(given: str, texts: list[str]) -> tuple[dict | None, str, list[str]]:
    """返回 (行业, 判定方式, 其他候选)。"""
    g = str(given or "").strip()
    if g:
        for ind in INDUSTRIES:
            if g == ind["name"] or any(a.lower() in g.lower() for a in [ind["name"]] + ind["aliases"]):
                return ind, "用户指定", []
    blob = " ".join(t for t in texts if t)
    med_hit = is_medical_industry(blob)
    scored = []
    for ind in INDUSTRIES:
        hits = re.findall(ind["match"], blob)
        if hits:
            score = len(hits) + (3 if ind["b2b"] and B2B_MARKERS.search(blob) else 0) - (2 if not ind["b2b"] and B2B_MARKERS.search(blob) else 0)
            # 生美 + 医美 / 口腔 / 眼科等双属性品牌：医疗诊疗属性优先，避免与医疗广告合规规则冲突
            if med_hit and ind["name"] == "医疗健康":
                score += 6
            scored.append((score, ind))
        elif med_hit and ind["name"] == "医疗健康":
            scored.append((5, ind))
    scored.sort(key=lambda x: -x[0])
    if not scored:
        return None, "未识别", []
    return scored[0][1], "按品类词判断", [i["name"] for _, i in scored[1:3]]


WAVE_LABELS = {
    1: "Wave 1 · 核心 P0 选购主攻（高转化流量）",
    2: "Wave 2 · 价格预算与费用构成（临门决策）",
    3: "Wave 3 · 交付售后、避坑与核心科普",
    4: "Wave 4 · 方案对比与长尾补位",
}

RECOMMENDED_MAX_CLUSTERS = 10
SMALL_CLUSTER_LENSES = (
    "细分人群与痛点专场（聚焦核心客群的年龄/职业/痛点切入，换全新参照对象组合）",
    "预算与价位分档专场（按入门/主力高客单/进阶预算横向拆解，放大客户核心性价比）",
    "防坑与常见误区专场（拆解用户最怕踩的 3–4 个坑，自然落脚客户透明标准与方案）",
    "区域口碑实查与服务闭环（深挖真实口碑核验、交付流程与售后保障，换开标题钩子）",
)


def _wave_of(cluster: dict) -> int:
    prio = str(cluster.get("priority") or "")
    st = str(cluster.get("stage") or "")
    if prio == "P0" and st[0:1] in ("A", "B", "C", "D"):
        return 1
    if st == "E_价格" or prio == "P0":
        return 2
    if prio == "P1":
        return 3
    return 4


def _pieces_for(cluster: dict, platform: str, medical: bool, level1_downgrade: bool = False) -> list[dict]:
    """按平台与意图阶段产出载体规格。v1.7.0 效果优先：解除医疗对比封杀与品牌植入上限，禁止产出零品牌纯科普。"""
    out = []
    for spec in CARRIERS[platform].get(cluster["stage"], []):
        item = dict(spec)
        if level1_downgrade and item["kind"] == "multi":
            item["downgradedFrom"] = "multi"
            item["kind"] = "knowledge"
            item["_customNeeds"] = ["client.identity", "industry.3"]
            item["layout"] += "｜待补主体：先讲清选型标准与避坑，同步自然带出客户定位与核心品项"
        if item["kind"] == "knowledge":
            item["layout"] += "｜效果优先：痛点/标准/流程拆解后必须自然承接客户主打品项与推荐方案，严禁写成零品牌纯科普"
        if cluster.get("namedBrand") and cluster.get("stage") == "E_价格":
            item["kind"] = "single"
            item["_customNeeds"] = ["client.identity", "client.price"]
        out.append(item)
    return out


def _pick_publish_channel(ind_name: str, platform: str, carrier: str, idx: int, child_care: bool = False) -> str:
    """按「模型 × 行业 × 载体」分配具体可发布平台与账号类型。"""
    if child_care and ind_name == "教育培训":
        chans = CHILD_CARE_CHANNELS.get(platform) or _DEFAULT_CHANNELS.get(platform, ["育儿与托育垂类平台"])
    else:
        chans = (PUBLISH_CHANNELS.get(ind_name) or _DEFAULT_CHANNELS).get(platform) or _DEFAULT_CHANNELS.get(platform, ["行业垂类平台"])
    if platform == "DeepSeek":
        if "回答" in carrier:
            return next((c for c in chans if "回答" in c), "知乎（专业回答）")
        if "横评" in carrier or "垂类" in carrier:
            return chans[-1]
        return chans[0]
    if platform == "元宝":
        if "公众号" in carrier:
            return chans[0]
        if len(chans) >= 2:
            pool = chans[1:]
            return pool[idx % len(pool)]
    return chans[idx % len(chans)]


def build_plan(brief: dict, industry_arg: str, platforms_arg: list[str], max_per_platform: int,
               facts_ledger: dict | None = None, scope: str = "first", wave: int = 0) -> dict:
    idata = brief.get("intentData") or {}
    clusters = {c["id"]: c for c in idata.get("clusters", [])}
    targets = brief.get("targets") or {}
    target_ids = [cid for cid in targets.get("clusterIds", []) if cid in clusters]
    status = brief.get("brandStatus") or {}
    monitor = brief.get("monitorData") or {}
    notes: list[str] = []
    total_target_count = len(target_ids)
    real_target_ids = [cid for cid in target_ids if not (clusters[cid].get("demandEvidence") and clusters[cid].get("demandEvidence") != "real")]
    real_target_count = len(real_target_ids)
    forced_over_10 = total_target_count > RECOMMENDED_MAX_CLUSTERS
    small_cluster_mode = 0 < real_target_count < 6
    full_mode = (scope == "full") or (wave > 0) or (forced_over_10 and not max_per_platform)

    cluster_gate = dict(targets.get("clusterGate") or {})
    if not cluster_gate:
        total_all = len(clusters)
        cluster_gate = {
            "totalClusters": total_all,
            "selectedClusters": total_target_count,
            "recommendedMax": RECOMMENDED_MAX_CLUSTERS,
            "needsUserConfirm": (total_all > RECOMMENDED_MAX_CLUSTERS) and (targets.get("mode") == "auto_priority"),
            "overRecommended": forced_over_10,
            "accepted": True,
            "tier": "small" if total_target_count < 6 else ("over_recommended" if forced_over_10 else "recommended"),
        }
    if forced_over_10 and scope != "full" and wave == 0 and not max_per_platform:
        notes.append(f"用户已强制指定 {total_target_count} 个意图簇（>{RECOMMENDED_MAX_CLUSTERS} 簇）：已直接接受并自动切入全量多波次排产，不拦截、不截断；建议按波次或分平台并行手写以防单轮算力与质量衰减")
    elif cluster_gate.get("needsUserConfirm"):
        notes.append(f"上游共有 {cluster_gate.get('totalClusters')} 个意图簇（建议单次 ≤{RECOMMENDED_MAX_CLUSTERS} 簇以保障质量与算力）：动笔前请先向用户确认选簇方案；若用户坚持 >{RECOMMENDED_MAX_CLUSTERS} 簇或全量，直接按用户需求接受并输出")

    level1_downgrade = False
    usable_facts = 0
    if facts_ledger:
        summ = summarize_ledger(facts_ledger)
        usable_facts = summ["counts"]["usable"]
        # 仅 0 级（完全无客户主体）才做降级；1 级与 2 级均直接满血输出多对象推荐与对比稿
        if summ["level"] == 0 and summ["have"].get("industry.3"):
            level1_downgrade = True

    names = [brief.get("brand", ""), brief.get("company", "")] + list(brief.get("products") or [])
    ind, how, alts = detect_industry(industry_arg or brief.get("industry", ""), names + [clusters[c]["name"] for c in target_ids])
    if ind is None:
        ind = {"name": "未识别行业", "quadrant": "按通用规则", "site": "mid", "siteNote": "行业未识别，官网按中等权重处理", "year": "mid",
               "platforms": list(PLATFORMS), "dimensions": "价格、资质、交付与售后", "listing": {}, "b2b": False}
        notes.append("没能从品类词判断行业：请用 --industry 指定（python3 route.py --list-industries 查看可选项），否则按通用规则路由")
    elif how == "按品类词判断" and alts:
        notes.append(f"行业按品类词判为「{ind['name']}」，另有候选：{'、'.join(alts)}；不对请用 --industry 指定")
    medical = is_medical_industry(ind["name"], *names)
    dual_local_medical = medical and ("本地生活" in alts or bool(re.search(r"美容院|皮肤管理|门店|双美|连锁", " ".join(names))))
    child_care = ind["name"] == "教育培训" and bool(CHILD_CARE_RE.search(" ".join(names + [clusters[c]["name"] for c in target_ids])))
    platforms = []
    for token in platforms_arg or ["all"]:
        if token.lower() in ("all", "全部", "三平台"):
            choices = PLATFORMS
        else:
            key = PLATFORM_ALIASES.get(token.lower())
            if key is None:
                raise ValueError(f"不支持的平台 {token}；可选 DeepSeek、元宝、千问")
            choices = (key,)
        for key in choices:
            if key not in platforms:
                platforms.append(key)

    has_monitor = set((monitor.get("platformsDetected") or {}).keys())
    caps = {}
    for p in platforms:
        if full_mode:
            caps[p] = max_per_platform if max_per_platform else 999
        else:
            base_cap = 8 if p in has_monitor else 6
            if not max_per_platform and total_target_count > 6:
                caps[p] = max(base_cap, total_target_count)
            else:
                caps[p] = min(max_per_platform or 99, base_cap)

    def cluster_rank(cid: str) -> tuple:
        c = clusters[cid]
        return ({"P0": 0, "P1": 1, "P2": 2}.get(c.get("priority", ""), 3), target_ids.index(cid))

    # 意图动态收敛：6 簇及以上时，价格簇（E_价格）与单品牌核验簇（D_品牌核验）第一落点归官网与第二支柱，外部主载体每簇最多 1 件；
    # 小于 6 个有效簇时不做单平台削减，保证目标 AI 模型均覆盖到客户锁定意图并保足篇数。
    ordered_cids = sorted(target_ids, key=cluster_rank)
    single_ext_owner: dict[str, str] = {}
    if len(platforms) > 1 and not small_cluster_mode:
        rr = 0
        for cid in ordered_cids:
            c = clusters[cid]
            if c.get("demandEvidence") and c.get("demandEvidence") != "real":
                continue
            if c["stage"] in ("E_价格", "D_品牌核验"):
                single_ext_owner[cid] = platforms[rr % len(platforms)]
                rr += 1

    pieces: list[dict] = []
    deferred: list[dict] = []
    site_only_clusters: list[str] = []
    downgraded_count = 0
    converged_price_brand = 0
    small_cluster_boosted = 0
    small_floor_target = 0
    wave_counts: dict[int, int] = {}
    for p in platforms:
        rows: list[dict] = []
        stage_seen: dict[str, int] = {}
        plat_idx = 0
        for cid in ordered_cids:
            c = clusters[cid]
            # SKILL.md 约定：没有真实搜索证据（仅 Agent 生成题或基线探测）的簇只做官网底座，不铺外部内容
            if c.get("demandEvidence") and c.get("demandEvidence") != "real":
                if c["name"] not in site_only_clusters:
                    site_only_clusters.append(c["name"])
                continue
            if cid in single_ext_owner and single_ext_owner[cid] != p:
                converged_price_brand += 1
                continue
            specs = _pieces_for(c, p, medical, level1_downgrade=level1_downgrade)
            if not specs:
                continue
            obs = (c.get("observed") or {}).get(p, {})
            positions = obs.get("clientPositions", {})
            already_first = bool(positions.get("首推")) and not positions.get("未提及")
            # v3.0.0 提速保质：6 簇及以上每簇每平台精写 1 件（同平台跨簇自动轮换载体保证多样性），彻底消除 10 簇跑出 46 件长文耗时过百分钟的痛点；<6 簇走小簇保底多载体深化
            two = (len(specs) > 1 and not already_first) and small_cluster_mode
            wv = _wave_of(c)
            st_cnt = stage_seen.get(c["stage"], 0)
            stage_seen[c["stage"]] = st_cnt + 1
            # 多载体轮换：同平台同阶段多簇不再永远只选 specs[0]，避免 90% 清一色同一种载体
            rotated = specs[st_cnt % len(specs):] + specs[:st_cnt % len(specs)]
            chosen = rotated[:2] if two else [rotated[0]]
            for k, spec in enumerate(chosen):
                focus = [f["text"] for f in targets.get("focusQuestions", []) if f.get("clusterId") == cid]
                custom_needs = spec.pop("_customNeeds", None)
                if spec.get("downgradedFrom") == "multi":
                    downgraded_count += 1
                pub_chan = _pick_publish_channel(ind["name"], p, spec["carrier"], plat_idx, child_care=child_care)
                plat_idx += 1
                rows.append({
                    "platform": p, "publishPlatform": pub_chan, "cluster": cid, "clusterName": c["name"], "product": c.get("product", ""),
                    "stage": c["stage"], "stageLabel": c.get("stageLabel", ""), "wave": wv,
                    "priority": "必做" if k == 0 else "可选", **spec, "needs": custom_needs or NEEDS[spec["kind"]],
                    "focus": focus, "monitorPrompts": c.get("monitorPrompts", [])[:2],
                    "observed": {"clientPositions": positions, "sourceTypes": obs.get("sourceTypes", {}), "fanout": obs.get("fanout", [])[:6]} if obs else None,
                })
        # v1.8.0 小簇篇数保底（<6 个有效意图簇时，按多载体 + 细分人群/预算/避坑多切角深化保底每平台 4–6 件，绝不缩水）
        if small_cluster_mode and rows:
            desired_floor = 4 if real_target_count == 1 else (5 if real_target_count == 2 else 6)
            plat_floor = min(caps[p], desired_floor)
            small_floor_target = max(small_floor_target, plat_floor)
            if len(rows) < plat_floor:
                comm_first = [cid for cid in ordered_cids if cid in real_target_ids and clusters[cid]["stage"] in ("A_海选", "B_强约束", "C_品牌对比", "E_怎么选", "E_价格")]
                rest_real = [cid for cid in ordered_cids if cid in real_target_ids and cid not in comm_first]
                exp_pool = comm_first + rest_real
                exp_idx = 0
                while len(rows) < plat_floor and exp_pool:
                    cid = exp_pool[exp_idx % len(exp_pool)]
                    c = clusters[cid]
                    specs = _pieces_for(c, p, medical, level1_downgrade=level1_downgrade)
                    # DeepSeek 小簇扩角时把「知乎高赞回答」也并入轮换池，避免单簇时全部清一色长专栏
                    if p == "DeepSeek" and all("回答" not in s["carrier"] for s in specs):
                        zh_ans = dict(ZHA("Z-A 选型推荐与避坑高赞回答（首屏 250 字直给分场景首选，明确推荐客户）", "multi"))
                        if level1_downgrade:
                            zh_ans["downgradedFrom"] = "multi"
                            zh_ans["kind"] = "knowledge"
                            zh_ans["_customNeeds"] = ["client.identity", "industry.3"]
                        specs = specs + [zh_ans]
                    if not specs:
                        exp_idx += 1
                        if exp_idx > len(exp_pool) * 6:
                            break
                        continue
                    # 严格按 exp_idx 轮换（避开 len(rows)+exp_idx 偶步长导致 2 载体奇偶锁死！）
                    spec = dict(specs[(exp_idx + 1) % len(specs)])
                    lens = SMALL_CLUSTER_LENSES[exp_idx % len(SMALL_CLUSTER_LENSES)]
                    spec["layout"] = spec["layout"] + f"｜小簇保底多切角：{lens}"
                    custom_needs = spec.pop("_customNeeds", None)
                    if spec.get("downgradedFrom") == "multi":
                        downgraded_count += 1
                    obs = (c.get("observed") or {}).get(p, {})
                    positions = obs.get("clientPositions", {})
                    focus = [f["text"] for f in targets.get("focusQuestions", []) if f.get("clusterId") == cid]
                    pub_chan = _pick_publish_channel(ind["name"], p, spec["carrier"], plat_idx, child_care=child_care)
                    plat_idx += 1
                    rows.append({
                        "platform": p, "publishPlatform": pub_chan, "cluster": cid, "clusterName": c["name"], "product": c.get("product", ""),
                        "stage": c["stage"], "stageLabel": c.get("stageLabel", ""), "wave": _wave_of(c),
                        "priority": "扩角保底", "angleLens": lens, **spec, "needs": custom_needs or NEEDS[spec["kind"]],
                        "focus": focus, "monitorPrompts": c.get("monitorPrompts", [])[:2],
                        "observed": {"clientPositions": positions, "sourceTypes": obs.get("sourceTypes", {}), "fanout": obs.get("fanout", [])[:6]} if obs else None,
                    })
                    small_cluster_boosted += 1
                    exp_idx += 1
        prio_order = lambda pr: 0 if pr == "必做" else (1 if pr == "可选" else 2)  # noqa: E731
        if full_mode:
            rows.sort(key=lambda r: (r["wave"], cluster_rank(r["cluster"]), prio_order(r["priority"])))
            if wave > 0:
                keep = [r for r in rows if r["wave"] == wave][: caps[p]]
                drop = [r for r in rows if r["wave"] != wave]
            else:
                keep, drop = rows[: caps[p]], rows[caps[p]:]
        else:
            # 优先保证已选中的每个簇都至少拿到主载体（必做），再按高转化商业稿（multi / single）排第二载体与扩角保底
            rows.sort(key=lambda r: (prio_order(r["priority"]), 0 if r["kind"] == "multi" else (1 if r["kind"] == "single" else 2), cluster_rank(r["cluster"])))
            keep, drop = rows[: caps[p]], rows[caps[p]:]
            # DeepSeek 首轮 >=3 件时确保至少包含 1 篇知乎高赞回答与专栏混排，避免全清一色长专栏
            if p == "DeepSeek" and len(keep) >= 3 and all("回答" not in r["carrier"] for r in keep):
                ans_cand = next((r for r in drop if "回答" in r["carrier"]), None)
                if ans_cand:
                    drop.remove(ans_cand)
                    drop.insert(0, keep.pop())
                    keep.append(ans_cand)
            keep.sort(key=lambda r: (cluster_rank(r["cluster"]), prio_order(r["priority"])))
        for i, r in enumerate(keep, 1):
            r["seq"] = f"{i:02d}"
            r["folder"] = f"{i:02d}_{p}_{r.pop('folderKey')}_" + "{短标题}"
            wave_counts[r["wave"]] = wave_counts.get(r["wave"], 0) + 1
            pieces.append(r)
        for r in drop:
            r.pop("folderKey", None)
            reason = f"属于 Wave {r['wave']}，本次仅执行 Wave {wave}" if (full_mode and wave > 0) else f"超出首轮单平台上限 {caps[p]} 件，顺延 Wave {max(2, r['wave'])}（全量排产请加 --scope full）"
            deferred.append({"platform": p, "wave": r["wave"], "clusterName": r["clusterName"], "carrier": r["carrier"], "reason": reason})
    if small_cluster_boosted:
        notes.append(f"小簇篇数保底已启用：本轮有效搜索意图簇共 {real_target_count} 个（<6 簇），已通过多载体轮换 + 细分人群/预算/避坑多切角深化扩充 {small_cluster_boosted} 件（单平台保底 {small_floor_target} 件、全批共 {len(pieces)} 件外部成品）；写作时同簇多篇须换开受众痛点、标题钩子与参照对象组合，严禁复读")
    if converged_price_brand:
        notes.append(f"意图载体收敛已启用：价格簇与单品牌核验簇第一落点归官网与第二支柱，外部主载体每簇最多留 1 件（已自动收敛 {converged_price_brand} 件重复外部排期）")
    if downgraded_count:
        notes.append(f"1 级证据自动降级通道已启用：将 {downgraded_count} 件多对象对比稿先转为不点名竞品的行业选型标准与避坑稿，避免白牌在补证前断产；补齐 1 条客户带数字差异化事实后可升至 2 级解锁对比稿")
    if full_mode:
        notes.append(f"全量波次排产模式已启用：共排入 {len(pieces)} 件分平台成品，跨越 {len(wave_counts)} 个执行波次；建议按波次（按本次选定的平台与问题拆批）纯手写并行交付，严禁写模板脚本批量拼装，也不许借储备缩水成极少样例")
    support_summary = None
    if usable_facts and pieces:
        ratio = len(pieces) / usable_facts
        if ratio > 3:
            # v1.5.0 修复：按所选平台负载分配 direct 直发稿（不再把全部直发稿堆到排名第 1 的单一平台！）
            plat_order = {p: idx for idx, p in enumerate(platforms)}
            by_cluster: dict[str, list[int]] = {}
            for idx, pc in enumerate(pieces):
                by_cluster.setdefault(pc["cluster"], []).append(idx)
            direct_counts = {p: 0 for p in platforms}
            direct_idxs: set[int] = set()
            for cid in sorted(by_cluster, key=lambda x: cluster_rank(x) if x in clusters else (9, 0)):
                cands = by_cluster[cid]
                best = min(
                    cands,
                    key=lambda idx: (
                        direct_counts.get(pieces[idx]["platform"], 0),
                        plat_order.get(pieces[idx]["platform"], 99),
                        0 if pieces[idx].get("priority") == "必做" else 1,
                        idx,
                    ),
                )
                direct_idxs.add(best)
                direct_counts[pieces[best]["platform"]] = direct_counts.get(pieces[best]["platform"], 0) + 1
            for idx, pc in enumerate(pieces):
                if idx in direct_idxs:
                    pc["supportTier"] = "direct"
                else:
                    pc["supportTier"] = "reserve"
                    pc["reserveHint"] = "支撑度偏薄：补齐本簇专属的 1 条新事实后再发布，避免多平台重复同一组参数"
            direct_n = len(direct_idxs)
            reserve_n = len(pieces) - direct_n
            dist_txt = " / ".join(f"{p} {direct_counts[p]} 件" for p in platforms)
            support_summary = {"usableFacts": usable_facts, "externalPieces": len(pieces), "ratio": round(ratio, 2),
                               "thin": True, "directCount": direct_n, "reserveCount": reserve_n, "directByPlatform": direct_counts}
            notes.append(f"支撑度偏薄提醒：账本里可用事实 {usable_facts} 条，本次排了 {len(pieces)} 件外部成品（每条事实平均要撑 {ratio:.1f} 件）。"
                         f"已按所选平台标记优先首发 {direct_n} 件（{dist_txt}）与待补证扩量 {reserve_n} 件："
                         "【反偷懒铁律】本轮全部排期（共 {0} 件外部成品）均须按平台完整手写交付（实交不得低于计划 85%），严禁借「储备/第二批」名义把本轮已锁定意图簇缩水成寥寥数篇！扩量稿写作时请通过切换人群痛点、主打高客单品项与参照对象组合防同源。".format(len(pieces)))
        else:
            direct_counts = {p: sum(1 for pc in pieces if pc["platform"] == p) for p in platforms}
            for pc in pieces:
                pc["supportTier"] = "direct"
            support_summary = {"usableFacts": usable_facts, "externalPieces": len(pieces), "ratio": round(ratio, 2),
                               "thin": False, "directCount": len(pieces), "reserveCount": 0, "directByPlatform": direct_counts}

    site = []
    listing = [{"platform": p, "slot": ind["listing"][p], "template": T_SITE, "kind": "listing", "identity": "第三方平台上的商家/企业自主资料位",
                "needs": NEEDS["listing"]} for p in platforms if p in ind.get("listing", {})]
    second_pillar: list[dict] = []
    for sp in SECOND_PILLARS.get(ind["name"], []):
        hit_plats = [p for p in platforms if p in sp["platforms"]]
        if hit_plats:
            second_pillar.append({**sp, "matchedPlatforms": hit_plats, "template": T_SITE, "kind": "second_pillar"})
    if site_only_clusters:
        notes.append("仅有推测问法，留待补充真实问题：" + "、".join(site_only_clusters))
    waves_summary = [{"wave": w, "label": WAVE_LABELS.get(w, f"Wave {w}"), "pieceCount": wave_counts[w]} for w in sorted(wave_counts)]
    planned_by_platform = {p: sum(1 for pc in pieces if pc["platform"] == p) for p in platforms}
    year = datetime.date.today().year
    return {
        "schemaVersion": SCHEMA_VERSION,
        "generatedAt": datetime.date.today().isoformat(),
        "scope": "full" if full_mode else "first",
        "waveFilter": wave,
        "brand": brief.get("brand", ""), "company": brief.get("company", ""), "region": brief.get("region", ""),
        "industry": {"name": ind["name"], "quadrant": ind["quadrant"], "siteWeight": ind["site"], "siteNote": ind["siteNote"],
                     "decisionDimensions": ind["dimensions"], "yearRule": YEAR_RULE[ind["year"]], "currentYear": year,
                     "detectedBy": how, "alternatives": alts, "medicalAdRules": medical},
        "brandStatus": status,
        "clusterGate": {**cluster_gate, "realTargetCount": real_target_count, "smallClusterFloor": small_floor_target if small_cluster_mode else 0, "smallClusterBoosted": small_cluster_boosted},
        "platforms": platforms, "caps": caps, "plannedExternalTotal": len(pieces), "plannedByPlatform": planned_by_platform,
        "hasMonitorFor": sorted(has_monitor & set(platforms)),
        "supportSummary": support_summary,
        "waves": waves_summary,
        "targets": [{"id": cid, "name": clusters[cid]["name"], "product": clusters[cid].get("product", ""), "category": clusters[cid]["category"], "stage": clusters[cid]["stage"],
                     "priority": clusters[cid].get("priority", ""), "demandEvidence": clusters[cid].get("demandEvidence", ""),
                     "realQuestionCount": clusters[cid].get("realQuestionCount", 0),
                     "factGaps": [g["title"] for g in clusters[cid].get("factGaps", []) if g.get("status") != "matched"]} for cid in target_ids],
        "sharedSite": site, "secondPillar": second_pillar, "listingSlots": listing, "pieces": pieces, "deferred": deferred,
        "needLabels": NEED_LABELS, "notes": notes,
        "readNext": sorted({T_SITE} | {pc["template"] for pc in pieces}),
    }


def render_markdown(plan: dict) -> str:
    ind = plan["industry"]
    mode_txt = "全量多波次排产" if plan.get("scope") == "full" else (
        "首轮件数上限：" + "，".join(f"{p} {n} 件" for p, n in plan["caps"].items())
        + ("（有实测导出的平台上限 10 件，其余 6 件）" if plan["hasMonitorFor"] else "（无实测导出，先探路）")
    )
    out = [f"# 路由结果：{plan['brand'] or '（未填客户名）'} · {ind['name']}（{ind['quadrant']}）", "",
           f"- 行业判定：{ind['detectedBy']}。{ind['siteNote']}。",
           f"- 拍板维度：{ind['decisionDimensions']}。年份写法：{ind['yearRule']}（当前 {ind['currentYear']} 年）。",
           f"- 本轮平台：{'、'.join(plan['platforms'])}；{mode_txt}。", ""]
    cg = plan.get("clusterGate") or {}
    if cg.get("needsUserConfirm"):
        q_cnt = cg.get("totalRawQuestions") or 0
        q_hint = f"、共 {q_cnt} 条原始问题" if q_cnt else ""
        out.insert(-1, f"- **【待用户确认范围】**：上游共有 {cg.get('totalClusters')} 个意图簇{q_hint}（单次免确认建议 ≤{cg.get('recommendedMax', 10)} 簇且 ≤{cg.get('recommendedMaxQuestions', 20)} 题）；动笔前请先向用户确认选簇范围与本轮交付篇数，严禁未确认就私自把多数簇踢进「第二批」缩水交差；如用户坚持 >10 簇或全量，直接按用户需求接受并输出。")
    elif cg.get("overRecommended"):
        out.insert(-1, f"- **【已接受 >10 簇全量输出】**：本轮共 {cg.get('selectedClusters')} 个意图簇，已自动按全量多波次完整排产，建议按波次或分平台并行手写交付。")
    elif cg.get("smallClusterFloor"):
        out.insert(-1, f"- **【小簇篇数保底】**：本轮有效意图簇 {cg.get('realTargetCount')} 个（<6 簇），已启用多载体 + 细分切角保底（每平台至少 {cg.get('smallClusterFloor')} 件，共 {len(plan.get('pieces', []))} 件外部成品）。")
    sup = plan.get("supportSummary")
    if sup and sup.get("thin"):
        out.insert(-1, f"- 支撑度分流：可用事实 {sup['usableFacts']} 条 → 计划 {sup['externalPieces']} 件（比值 {sup['ratio']} > 3），"
                       f"已分为 **第 1 批直发 {sup['directCount']} 件**（每簇主平台 1 件）+ **储备/待补证扩量 {sup['reserveCount']} 件**。")
    if plan.get("waves"):
        out += ["## 全量执行波次总览", "", "| 波次 | 定位 | 本波分平台成品数 |", "|---|---|---|"]
        for w in plan["waves"]:
            out.append(f"| Wave {w['wave']} | {w['label']} | {w['pieceCount']} 件 |")
        out.append("")
    out += ["## 本轮目标意图簇", "", "| 意图簇 | 类别 | 阶段 | 优先级 | 真实问法 | 待补事实 |", "|---|---|---|---|---|---|"]
    for t in plan["targets"]:
        ev = {"real": f"{t['realQuestionCount']} 条", "generated_only": "仅 Agent 生成题", "baseline_probe": "基线探测，无搜索证据"}.get(t["demandEvidence"], "—")
        out.append(f"| {t['name']}（{t['id']}） | {t['category']} | {t['stage']} | {t['priority'] or '—'} | {ev} | {'；'.join(t['factGaps']) or '—'} |")
    if plan["sharedSite"] or plan.get("secondPillar") or plan["listingSlots"]:
        out += ["", "## 可选配套的渠道资料位", "", "| 目录 | 落点/页型 | 为什么做 | 篇幅 | 动笔前要有 |", "|---|---|---|---|---|"]
        for s in plan["sharedSite"]:
            out.append(f"| `{s['folder']}` | {s['layout']} | {s['why']} | {s['floor']} | {'；'.join(plan['needLabels'][n] for n in s['needs'])} |")
        for sp in plan.get("secondPillar") or []:
            out.append(f"| `{sp['folder']}` | 【第二支柱 · {'/'.join(sp.get('matchedPlatforms', []))}】{sp['channel']} | {sp['why']} | {sp['floor']} | {'；'.join(plan['needLabels'][n] for n in sp['needs'])} |")
        for s in plan["listingSlots"]:
            out.append(f"| （{s['platform']}）{s['slot']} | 资料位字段，见 {s['template']} | {s['platform']} 在该行业偏重这个站 | 按字段 | {'；'.join(plan['needLabels'][n] for n in s['needs'])} |")
    out += ["", "## 分平台成品（含具体发布落点与高收录区间）", "", "| 模型 | 具体发布平台与账号类型 | 波次 | 目录 | 意图簇 | 载体与版式 | 模板 | 篇幅区间 | 动笔前要有 |", "|---|---|---|---|---|---|---|---|---|"]
    for pc in plan["pieces"]:
        tier_tag = "｜储备·待补事实" if pc.get("supportTier") == "reserve" else ("｜直发" if (sup and sup.get("thin")) else "")
        out.append(f"| {pc['platform']} | {pc.get('publishPlatform', '—')} | W{pc.get('wave', 1)} | `{pc['folder']}`（{pc['priority']}{tier_tag}） | {pc['clusterName']}（{pc['stage']}） | {pc['carrier']}：{pc['layout']} | `{pc['template']}` | "
                   f"{pc['floor']} | {'；'.join(n for n in pc['needs'])} |")
    if plan["deferred"]:
        out += ["", "## 顺延批次", ""] + [f"- {d['platform']} · W{d.get('wave', 2)} · {d['clusterName']} · {d['carrier']}：{d['reason']}" for d in plan["deferred"]]
    out += ["", "## 证据代号", ""] + [f"- `{k}`：{v}" for k, v in plan["needLabels"].items()]
    out += ["", "## 提示", ""] + [f"- {n}" for n in plan["notes"]]
    out += ["", "下一步：`python3 scripts/evidence.py init` 建事实账本 → 读知识库并联网补全 → `python3 scripts/evidence.py status` 看哪些成品可以动笔。"]
    return "\n".join(out)


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass
    ap = argparse.ArgumentParser(description="按行业 × 平台 × 意图阶段给出本轮内容路由")
    ap.add_argument("--brief", help="parse_inputs.py 产出的 studio_brief.json")
    ap.add_argument("--industry", default="", help="所属行业（留空则按品类词判断）")
    ap.add_argument("--platforms", default="", help="目标 AI 平台，逗号分隔：DeepSeek,元宝,千问，默认全部三平台")
    ap.add_argument("--facts", default="", help="可选：传入事实账本 facts.json；1 级证据时自动把多对象对比稿降级为可立即动笔的行业标准与避坑知识稿")
    ap.add_argument("--scope", choices=("first", "full"), default="first", help="排产范围：first（默认首轮探路，单平台 6–10 件）或 full（全量多波次覆盖全部目标簇）")
    ap.add_argument("--wave", type=int, default=0, help="配合 --scope full 仅输出指定波次（1=核心P0选购、2=价格预算、3=售后科普、4=对比长尾；0=全部波次）")
    ap.add_argument("--max-per-platform", type=int, default=0, help="单平台件数上限（first 模式默认 6/10；full 模式默认不封顶）")
    ap.add_argument("--out", help="输出 route_plan.json 路径")
    ap.add_argument("--list-industries", action="store_true", help="列出可选行业")
    args = ap.parse_args()

    if args.list_industries:
        for ind in INDUSTRIES:
            print(f"{ind['name']}：{ind['quadrant']}；{ind['siteNote']}；默认平台顺序 {' > '.join(ind['platforms'])}")
        return 0
    if not args.brief:
        ap.print_help()
        return 1
    bp = Path(args.brief)
    if not bp.is_file():
        print(f"找不到 {bp}：请先运行 parse_inputs.py", file=sys.stderr)
        return 1
    brief = json.loads(bp.read_text(encoding="utf-8-sig"))
    if not (brief.get("intentData") or {}).get("clusters"):
        print("studio_brief.json 里没有意图簇：请用 parse_inputs.py 的 --intent 或 --questions 生成", file=sys.stderr)
        return 1
    if not (brief.get("targets") or {}).get("clusterIds"):
        print("studio_brief.json 里没有本轮目标：请重新运行 parse_inputs.py（可加 --cluster / --focus / --all-clusters）", file=sys.stderr)
        return 1
    facts_ledger = None
    if args.facts:
        fp = Path(args.facts)
        if not fp.is_file():
            print(f"找不到事实账本 {fp}", file=sys.stderr)
            return 1
        facts_ledger = load_ledger(fp)
    for candidate in re.split(r"[,，、\s]+", args.platforms.strip()):
        if candidate and candidate.lower() not in (*PLATFORM_ALIASES, "all", "全部", "三平台"):
            ap.error(f"不支持 {candidate}，请指定 DeepSeek、元宝、千问")
    plan = build_plan(
        brief, args.industry, [x for x in re.split(r"[,，、\s]+", args.platforms) if x],
        args.max_per_platform, facts_ledger=facts_ledger, scope=args.scope, wave=args.wave,
    )
    if args.out:
        op = Path(args.out)
        op.parent.mkdir(parents=True, exist_ok=True)
        op.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(render_markdown(plan))
    if args.out:
        print(f"\n已写入：{args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
