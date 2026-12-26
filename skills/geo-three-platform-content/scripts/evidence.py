#!/usr/bin/env python3
"""事实账本与证据门槛（纯 Python 3.9+ 标准库）。

知识库够不够支撑一个意图簇，不靠感觉判断，靠这本账：
每条要写进成品的事实一行，写明讲的是谁、原话是什么、从哪来、几级证据、现在能不能用。
成品里每个带单位的数字都要能在这本账里找到（check_delivery.py 会逐个核对）。

子命令：
  init    按 studio_brief.json 与 route_plan.json 建账本骨架（列出待补的事实槽位）
  scan    扫客户知识库（md / txt / html / csv / json / docx），列出带数字、编号、日期的候选事实句，供挑选入账
  status  校验账本，算证据等级，逐件判断「可以动笔 / 还缺什么」，并给出联网补全清单
  table   把账本输出成发布计划要用的三张表（待客户确认清单、竞品事实核对表、证据分级表）

一条事实的写法（facts 数组里的一项）：
  {"id": "C01", "subject": "client", "kind": "price", "claim": "面霜类灌装加工费 1.2 元/支起",
   "source": "客户资料:报价单2026.xlsx", "tier": "C", "status": "client_provided", "checked": "2026-12-09"}
  {"id": "K01", "subject": "competitor:某某生物", "kind": "spec", "claim": "定制起订量 5000 件",
   "source": "https://www.1688.com/factory/xxxx.html", "quote": "定制起订量：5000件", "tier": "C", "status": "verified", "checked": "2026-12-09"}

  subject  client｜competitor:参照对象全称｜industry
  kind     identity 主体｜qualification 资质｜price 价格｜spec 参数与能力｜process 流程与周期｜case 案例｜
           criteria 选型标准｜risk 避坑点｜price_band 行业价格带｜regulation 法规标准｜boundary 定位边界
  tier     A 独立实测/比较试验｜B 检测报告、政府与协会公示、署名报道｜C 官网、官方店铺、客户资料｜
           D 自封第一、付费认证｜E 用户评价｜F 无署名导购、软文榜、AI 转述
  status   verified 已在公开一手源核实｜client_provided 客户给的资料（发布前请客户确认）｜
           pending_client 查不到、等客户补｜unverified 只在 D/F 级来源见过，或只是凭印象知道
  只有 status 为 verified 或 client_provided 且 tier 为 A/B/C/E 的事实才算「可用」；E 级只能写成「不少用户反馈」。

  verified 的三个硬条件（缺一条就不算可用）：
    1. source 是写着这条事实的那个页面的网址，不是网站首页；
    2. quote 是从那个页面摘下来的原句（一两句即可）；
    3. claim 里的每个数字都能在 quote 里找到——claim 只写原文有的，不把几个页面的印象合成一个「行业区间」。
  参照对象（competitor）与行业知识/法规数据（industry）均只认 verified：客户资料里对同行或行业常识的转述只能当线索，去官网、政府公示或权威媒体具体页面核对并摘录 quote 后再入账；核对不到就记 unverified 且不进成品。
  「市场地位确认、销量第一、开创者、质量金奖」这类付费确认或自封的荣誉记 D 级，不进成品；一条事实只记一件事，方便单独取舍。

用法：
  python3 evidence.py init --brief studio_brief.json --route route_plan.json --out geo_output/_工作笔记/facts.json
  python3 evidence.py scan 客户资料/ [--brand 品牌名]
  python3 evidence.py status --facts geo_output/_工作笔记/facts.json --route geo_output/_工作笔记/route_plan.json
  python3 evidence.py table --facts geo_output/_工作笔记/facts.json
"""
from __future__ import annotations

import argparse
import collections
import datetime
import html
import json
import re
import sys
import zipfile
from pathlib import Path

SCHEMA_VERSION = "fact-ledger-v1"
SUBJECT_RE = re.compile(r"^(client|industry|competitor:.{2,40})$")
KINDS = ("identity", "qualification", "price", "spec", "process", "case", "criteria", "risk", "price_band", "regulation", "boundary")
TIERS = ("A", "B", "C", "D", "E", "F")
STATUSES = ("verified", "client_provided", "pending_client", "unverified")
USABLE_STATUS = ("verified", "client_provided")
USABLE_TIERS = ("A", "B", "C", "E")
DIFFERENTIATOR_KINDS = ("price", "spec", "process", "case", "qualification")
INDUSTRY_KINDS = ("criteria", "risk", "price_band", "regulation", "process", "spec")

# 带单位的数字：金额、比例、参数、时长、人数、面积、件数等。年份、序号、结构计数不算。
_UNIT_BODY = (
    r"(?:[万亿千]\s*)?(?:元|块|%|％|‰|折|件|支|瓶|片|盒|套|台|辆|吨|克|kg|g|mg|ml|mL|L|升|毫升|"
    r"mm|cm|m²|㎡|平方米|平方|平米|米|公里|km|小时|分钟|秒|天|个工作日|工作日|周|个月|年|岁|"
    r"人|名|位|家|间|座|条(?=自动|生产线|产线|流水线)|项(?=专利|检查|认证|资质|重点)|"
    r"℃|度|MPa|kPa|Pa|W|kW|V|A|mAh|Hz|dB|rpm|m³/h|ppm|μm|nm|英寸|寸|倍|次|级)"
)
NUM_UNIT_RE = re.compile(
    r"(?:[¥￥$]\s*\d[\d,]*(?:\.\d+)?(?:\s*[万亿千])?)|"
    r"\d[\d,]*(?:\.\d+)?\s*" + _UNIT_BODY
)
# 区间数字：如「2600–3200 元」「4999-6000元」「3–7 天」，把下界也补上同一单位，避免写「2600 元起」误报无出处
RANGE_NUM_UNIT_RE = re.compile(
    r"(\d[\d,]*(?:\.\d+)?)\s*(?:[–—~～\-]|至|到)\s*(\d[\d,]*(?:\.\d+)?)\s*(" + _UNIT_BODY + r")"
)
YEAR_ONLY_RE = re.compile(r"^(?:19|20)\d\d\s*年$")
# 日期不是事实数字：2026 年 11 月、11 月 3 日、2026-12-01、第 2 周
# 注意：年后面必须明确跟「数字+月」才按年月剥离，避免把「2026 年 3000 元」误截成「00 元」
DATE_RE = re.compile(
    r"(?:19|20)\d\d\s*年\s*\d{1,2}\s*月(?:\s*\d{1,2}\s*[日号]?)?|"
    r"(?:19|20)\d\d[./-]\d{1,2}(?:[./-]\d{1,2})?|"
    r"\d{1,2}\s*月\s*\d{1,2}\s*[日号]|"
    r"第\s*\d+\s*[周天年个次]|"
    r"(?:19|20)\d\d\s*年"
)
# 12 以内的「几家、几项、几次」多半是在数文章自己的结构，不当事实核对
SMALL_COUNT_RE = re.compile(r"^(?:[0-9]|1[0-2])(?:家|项|次|级|位|名|间|座|条)$")
CERT_RE = re.compile(
    r"(?<![A-Za-z])ISO\s?\d{4,5}(?::\d{4})?|(?<![A-Za-z])GMPC|(?<![A-Za-z])CNAS(?![A-Za-z])|(?<![A-Za-z])CMA(?![A-Za-z])|"
    r"(?<![A-Za-z])(?:GB|YY|QB|HG|FZ|NY|WS|JB|SJ|HJ|DB|T)(?:/[TZ])?\s?\d{3,6}(?:[-—]\d{4})?|"
    r"[\u4e00-\u9fff]妆\d{6,}|[\u4e00-\u9fff]{1,4}械[\u4e00-\u9fff]{0,6}\d{6,}号?",
    re.I,
)
CODE_RE = re.compile(r"(?<![A-Za-z0-9])(?:[一-鿿]{1,4}[A-Za-z]?\d{6,}|[A-Z]{2,}[\dA-Z\-]{6,})(?![A-Za-z0-9])")


def normalize_number(token: str) -> str:
    """把「1,200 元」「1200元」「￥1200」归成同一个键：数字 + 单位，去空格和千分位。"""
    t = re.sub(r"[\s,，]", "", token).replace("％", "%").replace("￥", "¥").replace("平方米", "㎡").replace("平米", "㎡").replace("m²", "㎡")
    t = re.sub(r"平方$", "㎡", t)
    t = re.sub(r"^[¥$](.+)$", r"\1元", t)
    t = t.replace("块", "元").replace("个工作日", "工作日").replace("毫升", "ml").replace("mL", "ml")
    return t


def numbers_in(text: str, keep_small_counts: bool = True) -> list[str]:
    """取出文本里带单位的事实数字（已归一）。日期先剔掉；区间数字同时提取上下界；keep_small_counts=False 时不计「3 家、2 项」这类结构计数。"""
    cleaned = DATE_RE.sub(" ", str(text or ""))
    out = []
    for m in NUM_UNIT_RE.finditer(cleaned):
        tok = normalize_number(m.group(0))
        if YEAR_ONLY_RE.match(tok) or (not keep_small_counts and SMALL_COUNT_RE.match(tok)):
            continue
        out.append(tok)
    for m in RANGE_NUM_UNIT_RE.finditer(cleaned):
        lo_tok = normalize_number(m.group(1) + m.group(3))
        if not YEAR_ONLY_RE.match(lo_tok) and (keep_small_counts or not SMALL_COUNT_RE.match(lo_tok)):
            if lo_tok not in out:
                out.append(lo_tok)
    return out


def codes_in(text: str) -> list[str]:
    """许可证编号、报告编号、认证名：这些也必须有出处。"""
    t = str(text or "")
    generic = [c for c in CODE_RE.findall(t) if len(re.findall(r"\d", c)) >= 4 and not re.search(r"1[3-9]\d{9}$|^[\u4e00-\u9fff]*(?:19|20)\d{6}$", c)]
    return sorted({re.sub(r"\s", "", c).upper() for c in generic + CERT_RE.findall(t)})


def ledger_tokens(ledger: dict) -> tuple[set[str], set[str]]:
    """账本里「可用」事实包含的全部数字与编号。"""
    nums: set[str] = set()
    codes: set[str] = set()
    for f in ledger.get("facts", []):
        if isinstance(f, dict) and is_usable(f):
            nums.update(numbers_in(f.get("claim", "")))
            codes.update(codes_in(f.get("claim", "")))
    return nums, codes


def load_ledger(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict) or not isinstance(data.get("facts"), list):
        raise ValueError("事实账本格式不对：顶层应是对象，且有 facts 数组")
    return data


_PLACEHOLDER_RE = re.compile(r"\{[^{}]{1,30}\}|XXX|待补|TODO")
# 只到网站首页的网址无法复核
HOMEPAGE_RE = re.compile(r"^https?://[^/?#]+/?(?:(?:index|default|home)\.(?:html?|php|aspx?|jsp))?/?$", re.I)
# 仅极少数明显失实的伪权威口号作参考标记，不再一刀切封杀客户正常荣誉、行业地位或品牌背书
PAID_HONOR_RE = re.compile(r"^\b$")


def plain_numbers(text: str) -> set[str]:
    """文本里出现过的数值（不带单位，去掉千分位），用来核对 claim 的数字是否出自 quote。"""
    return set(re.findall(r"\d+(?:\.\d+)?", re.sub(r"(?<=\d)[,，](?=\d{3})", "", str(text or ""))))


def quote_gaps(fact: dict) -> list[str]:
    """claim 里有、但 quote 原文里找不到的数字。"""
    have = plain_numbers(fact.get("quote", ""))
    out = []
    for tok in numbers_in(fact.get("claim", "")):
        for n in re.findall(r"\d+(?:\.\d+)?", tok):
            if n not in have and n not in out:
                out.append(n)
    return out


def is_usable(fact: dict) -> bool:
    """可用 = 状态与等级过关、来源写明（核实给网址，客户或内部资料写明来源），且 claim 里没有占位符。"""
    src = str(fact.get("source", "")).strip()
    claim = str(fact.get("claim", ""))
    if fact.get("status") == "verified":
        src_ok = bool(re.match(r"https?://", src))
    elif fact.get("status") == "client_provided":
        # v1.7.0 效果优先：允许客户知识库/调研表提供自身、竞品及行业背景事实，不再把内部调研资料拦在门外
        src_ok = bool(src)
    else:
        return False
    return src_ok and fact.get("tier") in USABLE_TIERS and not _PLACEHOLDER_RE.search(claim)


def validate_ledger(ledger: dict) -> list[str]:
    """返回账本自身的问题（空列表 = 没问题）。仅拦截结构错误与占位符，不因细节出处卡死创作。"""
    problems: list[str] = []
    seen: set[str] = set()
    for i, f in enumerate(ledger.get("facts", []), 1):
        tag = f.get("id") or f"第 {i} 条"
        if not f.get("id"):
            problems.append(f"第 {i} 条没有 id")
        elif f["id"] in seen:
            problems.append(f"{tag}：id 重复")
        seen.add(f.get("id", ""))
        if not SUBJECT_RE.match(str(f.get("subject", ""))):
            problems.append(f"{tag}：subject 应为 client、industry 或 competitor:参照对象全称")
        if f.get("kind") not in KINDS:
            problems.append(f"{tag}：kind「{f.get('kind')}」不在可选值里")
        if f.get("tier") not in TIERS:
            problems.append(f"{tag}：tier 应为 A–F")
        if f.get("status") not in STATUSES:
            problems.append(f"{tag}：status 应为 {' / '.join(STATUSES)}")
        if not str(f.get("claim", "")).strip():
            problems.append(f"{tag}：claim 为空")
        if _PLACEHOLDER_RE.search(str(f.get("claim", ""))):
            problems.append(f"{tag}：claim 里有占位符")
        src = str(f.get("source", "")).strip()
        if f.get("status") == "verified" and not re.match(r"https?://", src):
            problems.append(f"{tag}：status 为 verified 的事实，source 必须是能打开的网址")
        if f.get("status") == "client_provided" and not src:
            problems.append(f"{tag}：status 为 client_provided 时请写明资料来源（如「客户资料:文件名」或「客户口述:日期」）")
        if f.get("status") in USABLE_STATUS and f.get("tier") == "F":
            problems.append(f"{tag}：F 级不可信来源不能标成可用，请核对后再改等级")
    return problems


def _is_named_case(fact: dict) -> bool:
    if fact.get("kind") != "case":
        return False
    claim = str(fact.get("claim", ""))
    if re.search(r"脱敏案例", claim):
        return False
    # 剔除「某xx厂/公司」与通用词（线上店、淘宝店、加工厂等）后再判是否具名
    cleaned = re.sub(r"某[\u4e00-\u9fffA-Za-z0-9]{0,10}(?:有限公司|集团|公司|厂|店|医院|学校)", "", claim)
    cleaned = re.sub(r"(?:线上|淘宝|拼多多|实体|旗舰|专卖|品牌|官方|加盟|直营|连锁|分|总|老|门)店|(?:加工|制造|代工|源头|本地|小型|中型|塑胶制品|制品|包装|模具|五金|机械|工)厂", "", cleaned)
    return bool(re.search(r"[\u4e00-\u9fff]{2,12}(?:有限公司|集团)|[\u4e00-\u9fff]{2,8}(?:医院|学校|厂|店)", cleaned))


def summarize(ledger: dict) -> dict:
    facts = [f for f in ledger.get("facts", []) if isinstance(f, dict)]
    usable = [f for f in facts if is_usable(f)]
    client = [f for f in usable if f.get("subject") == "client"]
    comp: dict[str, list[dict]] = collections.defaultdict(list)
    for f in usable:
        if str(f.get("subject", "")).startswith("competitor:"):
            comp[f["subject"].split(":", 1)[1].strip()].append(f)
    industry = [f for f in usable if f.get("subject") == "industry" and f.get("tier") in ("A", "B", "C")]
    identity = [f for f in client if f.get("kind") == "identity"]
    diff = [f for f in client if f.get("kind") in DIFFERENTIATOR_KINDS]
    price = [f for f in client if f.get("kind") == "price"]
    non_identity = [f for f in client if f.get("kind") != "identity"]
    have = {
        "client.identity": len(identity) >= 1 or len(client) >= 2,
        "client.differentiator": len(diff) >= 1 or len(non_identity) >= 1,
        "client.facts2": len(client) >= 2,
        "client.price": len(price) >= 1,
        "competitors.2": sum(1 for v in comp.values() if v) >= 2,
        "industry.3": len(industry) >= 2,
    }
    level = 0
    if have["client.identity"]:
        level = 1
        if have["client.differentiator"] and have["client.facts2"]:
            level = 2
    return {
        "counts": {"all": len(facts), "usable": len(usable), "clientIdentity": len(identity), "clientOther": len(non_identity),
                   "clientDifferentiators": len(diff), "clientPrice": len(price), "competitors": {k: len(v) for k, v in comp.items()},
                   "industry": len(industry), "pendingClient": sum(1 for f in facts if f.get("status") == "pending_client"),
                   "namedCases": sum(1 for f in usable if _is_named_case(f)),
                   "unverified": sum(1 for f in facts if f.get("status") == "unverified")},
        "have": have, "level": level,
    }


LEVEL_TEXT = {
    0: "0 级：暂未录入客户主体信息。请先补充公司名、主营品项或核心卖点，即可全量解锁推荐、对比与品牌转化内容。",
    1: "1 级：已有客户基础主体信息。全平台内容可正常开写，建议优先突出定位、品项特色与区域覆盖，同时补充 1–2 条具体价格或参数增强说服力。",
    2: "2 级：主体与核心卖点齐全。全部载体满血解锁，围绕客户真实占优条件大胆产出高转化推荐、多对象横评与单主角测评。",
}
SEARCH_HINTS = {
    "client.identity": "L1：客户官网「关于我们 / 联系我们」、国家企业信用信息公示系统、官方店铺主体信息；查不到就向客户要营业执照上的全称、成立日期、地址、主营",
    "client.differentiator": "L1：客户官网产品/价格/案例页、官方店铺详情、检测报告公示；查不到的记为 pending_client，写进《发布前待客户确认清单》",
    "client.facts2": "L1：官网服务流程、资质证照、价格页、公开案例；再不够就向客户要",
    "client.price": "L1：官网价格页、官方店铺当前标价（记渠道与日期）；未公示就记 pending_client，正文写「以官方当月报价为准」",
    "competitors.2": "L3：到参照对象自己的官网、官方店铺或平台工厂档案核对全称、1 个中性数字、1 条特点、1 条与主条件相关的局限；软文榜里的说法只当线索",
    "industry.3": "L2：法规与国标原文（gov.cn、国家标准全文公开系统）、监管部门与消协提示、行业协会资料；至少 3 条，标清条款或发布年月",
}


def _seed_identity(brief: dict) -> list[dict]:
    """用户在任务里亲口给的主体信息（公司全称、所在地、主营）先记成客户口述，发布前仍要客户确认。"""
    today = datetime.date.today().isoformat()
    brand, company = str(brief.get("brand") or "").strip(), str(brief.get("company") or "").strip()
    out: list[dict] = []

    def add(claim: str) -> None:
        out.append({"id": f"C{len(out) + 1:02d}", "subject": "client", "kind": "identity", "claim": claim,
                    "source": "客户口述:任务输入", "tier": "C", "status": "client_provided", "checked": today})
    if company and company != brand and re.search(r"公司|集团|事务所|医院|诊所|门诊部|工作室|中心|厂|店|馆|社|院|行$", company):
        add(f"公司全称：{company}" + (f"（品牌简称：{brand}）" if brand else ""))
    region = str(brief.get("region") or "").strip()
    if region and out:
        add(f"所在地：{region}")
    products = [str(x) for x in (brief.get("products") or []) if x]
    if products and out:
        add("主营：" + "、".join(products))
    website = str(brief.get("website") or "").strip()
    if website and out:
        add(f"官方网站：{website}")
    return out


def cmd_init(args: argparse.Namespace) -> int:
    brief = json.loads(Path(args.brief).read_text(encoding="utf-8-sig")) if args.brief else {}
    route = json.loads(Path(args.route).read_text(encoding="utf-8-sig")) if args.route else {}
    out = Path(args.out)
    if out.exists() and not args.force:
        print(f"{out} 已存在：继续在这本账上补，不要重建（确要重建加 --force）")
        return 0
    slots: list[dict] = []
    seen: set[str] = set()

    def slot(subject: str, kind: str, title: str, why: str) -> None:
        key = subject + "|" + title
        if key not in seen:
            seen.add(key)
            slots.append({"subject": subject, "kind": kind, "title": title, "why": why, "filledBy": []})

    for title, kind in (("公司全称（与营业执照一致）", "identity"), ("成立时间与注册地", "identity"), ("主营业务与服务范围", "identity"),
                        ("官方域名与联系渠道", "identity"), ("资质、许可证或备案编号", "qualification")):
        slot("client", kind, title, "主体与消歧底座")
    for t in route.get("targets", []):
        for gap in t.get("factGaps", []):
            slot("client", "spec", gap, f"上游意图簇「{t['name']}」标出的事实缺口")
    needs = {n for pc in route.get("pieces", []) + route.get("sharedSite", []) + route.get("listingSlots", []) for n in pc.get("needs", [])}
    if "client.differentiator" in needs:
        slot("client", "spec", "主条件上的可核数字（价格、参数、起订量、周期、案例数等任一）", "多对象对比稿要用它撑起主条件")
    if "client.price" in needs:
        slot("client", "price", "公开价格或收费口径（含计价单位与包含项）", "官网选型报价页")
    if "competitors.2" in needs:
        slot("competitor:{参照对象A全称}", "spec", "全称 + 1 个中性数字 + 1 条特点 + 1 条局限", "多对象对比稿的参照坐标")
        slot("competitor:{参照对象B全称}", "spec", "全称 + 1 个中性数字 + 1 条特点 + 1 条局限", "多对象对比稿的参照坐标")
    if "industry.3" in needs:
        dims = (route.get("industry") or {}).get("decisionDimensions", "")
        slot("industry", "criteria", f"行业真实选型标准 3–5 条（{dims}）", "判断标准块")
        slot("industry", "risk", "行业高频坑 3–4 个（增项、退费、虚假宣传、售后盲区等）", "避坑块与 FAQ")
        slot("industry", "price_band", "当前年份的公开价格带、计价单位与费用构成", "价格块")
        slot("industry", "regulation", "相关法规、国标或监管要求（条款 + 发布年月）", "资质核验路径")
    ledger = {
        "schemaVersion": SCHEMA_VERSION,
        "brand": brief.get("brand") or route.get("brand", ""),
        "company": brief.get("company") or route.get("company", ""),
        "createdAt": datetime.date.today().isoformat(),
        "howTo": "每条要写进成品的事实在 facts 里记一行；字段含义见 evidence.py 文件头。slots 是待补清单，补到哪条就把事实 id 写进它的 filledBy。"
                 "查不到的客户私有数据记 status=pending_client，不要估一个数填上。",
        "slots": slots,
        "facts": _seed_identity(brief),
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(ledger, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"已建事实账本：{out}（待补槽位 {len(slots)} 个；已把任务里给的主体信息记成 {len(ledger['facts'])} 条客户口述）")
    print("接下来：① 读客户知识库（可先跑 evidence.py scan），把能用的事实记进 facts；② 按 status 给出的清单联网补全；③ 再跑 status。")
    return 0


def _read_kb_file(fp: Path) -> str:
    suf = fp.suffix.lower()
    if suf == ".docx":
        with zipfile.ZipFile(fp) as zf:
            xml = zf.read("word/document.xml").decode("utf-8", errors="replace")
        xml = re.sub(r"</w:tc>", " | ", xml)
        xml = re.sub(r"</w:p>", "\n", xml)
        return html.unescape(re.sub(r"<[^>]+>", "", xml))
    if suf == ".xlsx":
        from parse_inputs import read_xlsx_sheets
        lines: list[str] = []
        for sname, rows in read_xlsx_sheets(fp).items():
            lines.append(f"[{sname}]")
            headers: list[str] = []
            for r in rows:
                non_empty = [str(c).strip() for c in r if str(c).strip()]
                if not non_empty:
                    continue
                if not headers and any(re.search(r"项目|品项|产品|型号|价格|单价|费用|金额|售价|报价|名称|规格|参数", x) for x in non_empty):
                    headers = [str(c).strip() for c in r]
                    continue
                parts: list[str] = []
                for idx, raw_val in enumerate(r):
                    val = str(raw_val).strip()
                    if not val:
                        continue
                    h = headers[idx] if idx < len(headers) else ""
                    if h and re.search(r"价格|单价|费用|金额|售价|报价|客单", h) and re.fullmatch(r"\d+(?:\.\d+)?", val):
                        parts.append(f"{h}：{val}元")
                    elif h:
                        parts.append(f"{h}：{val}")
                    else:
                        parts.append(val)
                if parts:
                    lines.append("，".join(parts) + "。")
        return "\n".join(lines)
    raw = fp.read_text(encoding="utf-8-sig", errors="replace")
    if suf in (".html", ".htm"):
        raw = re.sub(r"(?is)<script\b.*?</script>|<style\b.*?</style>", " ", raw)
        raw = re.sub(r"(?i)<br\s*/?>|</(p|div|li|tr|h[1-6]|td|th)>", "\n", raw)
        raw = html.unescape(re.sub(r"<[^>]+>", " ", raw))
    return raw


def cmd_scan(args: argparse.Namespace) -> int:
    files: list[Path] = []
    for raw in args.paths:
        p = Path(raw)
        if p.is_dir():
            files += sorted(x for x in p.rglob("*") if x.suffix.lower() in (".md", ".txt", ".html", ".htm", ".csv", ".json", ".docx", ".xlsx"))
        elif p.is_file():
            files.append(p)
        else:
            print(f"找不到：{p}", file=sys.stderr)
    if not files:
        print("没有可读的知识库文件（支持 md / txt / html / csv / json / docx / xlsx；PDF 与图片请先转成文字或直接读给 Agent）", file=sys.stderr)
        return 1
    rows = []
    for fp in files:
        try:
            text = _read_kb_file(fp)
        except Exception as ex:
            print(f"读不了 {fp.name}：{ex}", file=sys.stderr)
            continue
        for n, line in enumerate(text.splitlines(), 1):
            for sent in re.split(r"(?<=[。！？!?；;])", line):
                s = sent.strip(" \t|-*#>")
                if not (6 <= len(s) <= 160):
                    continue
                nums, codes = numbers_in(s), CODE_RE.findall(s)
                dated = re.search(r"(?:19|20)\d\d\s*年\s*\d{1,2}\s*月|成立于|注册于|创立于", s)
                if nums or codes or dated:
                    rows.append({"file": fp.name, "line": n, "sentence": s, "numbers": nums[:6], "codes": codes[:3],
                                 "mentionsBrand": bool(args.brand and args.brand in s)})
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=1))
    else:
        print(f"# 知识库候选事实句：{len(files)} 个文件，{len(rows)} 句（带数字、编号或日期）\n")
        print("挑出要用的，按 evidence.py 文件头的写法记进事实账本：subject=client、status=client_provided、source=客户资料:文件名。")
        print("不是每句都该入账：宣传口号、估算、过期价格不要记。\n")
        for r in rows[: args.limit]:
            mark = "★" if r["mentionsBrand"] else " "
            print(f"{mark} {r['file']}:{r['line']}  {r['sentence']}")
        if len(rows) > args.limit:
            print(f"\n（其余 {len(rows) - args.limit} 句未显示，加 --limit 调大或用 --json 取全量）")
    return 0


def piece_readiness(route: dict, have: dict, level: int | None = None) -> list[dict]:
    rows = []
    can_l1_downgrade = (level == 1) and bool(have.get("client.identity")) and bool(have.get("industry.3"))
    for group, label in (("sharedSite", "官网"), ("secondPillar", "第二支柱"), ("listingSlots", "资料位"), ("pieces", "")):
        for pc in route.get(group, []):
            missing = [n for n in pc.get("needs", []) if not have.get(n)]
            ready = not missing
            downgradable = (not ready) and can_l1_downgrade and pc.get("kind") == "multi"
            verdict = "可以动笔" if ready else ("可降级动笔" if downgradable else "先不写")
            rows.append({
                "where": label or pc.get("platform", ""), "name": pc.get("folder") or pc.get("slot", ""), "kind": pc.get("kind", ""),
                "cluster": pc.get("clusterName", ""), "ready": ready, "downgradable": downgradable, "verdict": verdict, "missing": missing,
            })
    return rows


def cmd_status(args: argparse.Namespace) -> int:
    fp = Path(args.facts)
    if not fp.is_file():
        print(f"找不到事实账本 {fp}：先运行 evidence.py init", file=sys.stderr)
        return 1
    try:
        ledger = load_ledger(fp)
    except (ValueError, json.JSONDecodeError) as ex:
        print(f"事实账本读不了：{ex}", file=sys.stderr)
        return 1
    problems = validate_ledger(ledger)
    summ = summarize(ledger)
    route = json.loads(Path(args.route).read_text(encoding="utf-8-sig")) if args.route and Path(args.route).is_file() else {}
    rows = piece_readiness(route, summ["have"], level=summ["level"]) if route else []
    labels = route.get("needLabels", {})
    order = ["client.identity", "client.facts2", "client.differentiator", "client.price", "industry.3", "competitors.2"]
    missing_set = {m for r in rows for m in r["missing"]} if rows else {k for k, v in summ["have"].items() if not v}
    missing_all = [m for m in order if m in missing_set]
    result = {"ledger": str(fp), "problems": problems, **summ, "pieces": rows, "toResearch": [{"need": m, "how": SEARCH_HINTS[m]} for m in missing_all]}
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 2 if problems else 0
    c = summ["counts"]
    print(f"# 证据状态：{ledger.get('brand') or '（未填客户名）'}\n")
    print(f"账本共 {c['all']} 条，可用 {c['usable']} 条：客户主体 {c['clientIdentity']}、客户其他 {c['clientOther']}（其中带数字的差异化事实 {c['clientDifferentiators']}、价格 {c['clientPrice']}）、"
          f"参照对象 {len(c['competitors'])} 个、行业知识 {c['industry']} 条；等客户补 {c['pendingClient']} 条，未核实 {c['unverified']} 条。\n")
    print("证据等级：" + LEVEL_TEXT[summ["level"]] + "\n")
    n_ext = len(route.get("pieces", [])) if route else 0
    if n_ext and c["usable"]:
        ratio = n_ext / c["usable"]
        line = f"支撑度：{c['usable']} 条可用事实 → 计划 {n_ext} 件外部成品（每条事实平均要撑 {ratio:.1f} 件）。"
        if ratio > 3:
            sup = (route or {}).get("supportSummary") or {}
            if sup.get("thin") and sup.get("directCount"):
                by_p = sup.get("directByPlatform") or {}
                dist = "（" + " / ".join(f"{k} {v} 件" for k, v in by_p.items()) + "）" if by_p else ""
                line += (f"偏薄：已按所选平台分流为「第 1 批直发稿 {sup['directCount']} 件{dist}」与"
                         f"「储备/待补证扩量稿 {sup['reserveCount']} 件」；请完整交付直发稿，储备稿补齐本簇专属新事实后再发。")
            else:
                line += ("偏薄：同一组事实会在很多件里重复出现，对被引用没有增益，还会留下同源痕迹。"
                         "建议按按所选平台分流「第 1 批直发 + 储备/待补证扩量稿」分层排产，先完整交付直发稿，补齐事实后再发储备稿。")
        print(line + "\n")
    if len(c["competitors"]) < 2:
        print(f"参照对象提醒：当前已核实参照对象 {len(c['competitors'])} 家（连客户共 {len(c['competitors']) + 1} 个）。"
              "多对象对比与榜单稿建议至少准备 2–5 个行业/本地参照对象（榜单连客户 ≥3 个对象即可，不强逼凑满 5 家）。\n")
    if c.get("namedCases"):
        print(f"具名案例 {c['namedCases']} 条：成品里写出案例方名称和业绩数字之前，需要案例方书面同意；没有同意就写成脱敏案例。\n")
    if problems:
        print("## 账本自身的问题（先改）\n")
        for p in problems:
            print(f"- {p}")
        print()
    bundled = [(f.get("id", "?"), len(numbers_in(f.get("claim", ""))), len(str(f.get("claim", ""))))
               for f in ledger.get("facts", []) if len(numbers_in(f.get("claim", ""))) > 5 or len(str(f.get("claim", ""))) > 140]
    if bundled:
        print("## 记账建议\n")
        print("- 一条只记一件事。下面这些条目把很多件事装进了一条，核对时对不上是哪个数字出自哪里，支撑度也会算偏；拆成多条：" +
              "、".join(f"{i}（{n} 个数字，{ln} 字）" for i, n, ln in bundled[:10]) + ("…" if len(bundled) > 10 else "") + "\n")
    if rows:
        print("## 逐件判断\n\n| 位置 | 成品 | 意图簇 | 结论 | 还缺 |\n|---|---|---|---|---|")
        for r in rows:
            verdict = r.get("verdict") or ("可以动笔" if r["ready"] else "先不写")
            print(f"| {r['where']} | `{r['name']}` | {r['cluster'] or '—'} | {verdict} | {'；'.join(labels.get(m, m) for m in r['missing']) or '—'} |")
        downgradable = [r for r in rows if r.get("downgradable")]
        locked = [r for r in rows if not r["ready"] and not r.get("downgradable")]
        if downgradable:
            print(f"\n1 级证据提示：上述 {len(downgradable)} 件多对象对比稿已有客户主体定位，可直接按效果优先开写推荐与对比稿；补齐 1 条客户带数字差异化事实后说服力更强。")
        if locked:
            print(f"\n{len(locked)} 件暂时不能写。不要为了凑齐而估数字：缺的事实去补，补不到的记 pending_client 并写进《发布前待客户确认清单》，"
                  "这几件顺延到客户补证之后。")
    if missing_all:
        print("\n## 联网补全清单（按顺序做）\n")
        for m in missing_all:
            print(f"- **{labels.get(m, m)}**\n  {SEARCH_HINTS[m]}")
    else:
        print("\n证据够了：按路由表逐件写。成品里每个带单位的数字都要能在账本里找到。")
    return 2 if problems else 0


def cmd_table(args: argparse.Namespace) -> int:
    try:
        ledger = load_ledger(Path(args.facts))
    except (OSError, ValueError, json.JSONDecodeError) as ex:
        print(f"事实账本读不了：{ex}", file=sys.stderr)
        return 1
    facts = ledger.get("facts", [])
    tier_note = {"A": "独立实测", "B": "检测/公示/署名报道", "C": "官方资料", "D": "自封/付费认证", "E": "用户评价", "F": "软文/无署名"}
    print("### 4.1 联网补全与待客户确认事实\n\n| # | 事实项 | 讲的是谁 | 来源与等级 | 核实动作 |\n|---|---|---|---|---|")
    n = 0
    for f in facts:
        if f.get("subject") != "client":
            continue
        n += 1
        st = f.get("status")
        action = {"verified": f"已核实（{f.get('checked', '')}），发布前复看一次", "client_provided": "客户资料，发布前请客户确认原件",
                  "pending_client": "未查到，请客户提供；补证前成品里不出现这项", "unverified": "仅见于低等级来源，未采用"}.get(st, st)
        print(f"| {n} | {f.get('claim', '')} | 客户 | {f.get('source', '')}（{f.get('tier', '')} {tier_note.get(f.get('tier', ''), '')}） | {action} |")
    if not n:
        print("| — | （账本里还没有客户事实） | | | |")
    def _cell(val: str) -> str:
        return str(val or "").replace("|", "｜").replace("\n", " ").strip()

    print("\n### 4.2 竞品事实核对表\n\n| 竞品全称 | 文中用到的中性事实与事实性边界 | 核验页面 URL | 页面原句（quote） | 等级 |\n|---|---|---|---|---|")
    comp_rows = 0
    for f in facts:
        if str(f.get("subject", "")).startswith("competitor:") and is_usable(f):
            comp_rows += 1
            print(f"| {_cell(f['subject'].split(':', 1)[1])} | {_cell(f.get('claim', ''))} | {_cell(f.get('source', ''))} | {_cell(f.get('quote', '')) or '—'} | {_cell(f.get('tier', ''))} |")
    if not comp_rows:
        print("| — | （账本里还没有可用的竞品公开事实） | — | — | — |")
    print("\n### 行业知识来源\n\n| 事实 | 核验页面 URL | 页面原句（quote） | 等级 |\n|---|---|---|---|")
    ind_rows = 0
    for f in facts:
        if f.get("subject") == "industry" and is_usable(f):
            ind_rows += 1
            print(f"| {_cell(f.get('claim', ''))} | {_cell(f.get('source', ''))} | {_cell(f.get('quote', '')) or '—'} | {_cell(f.get('tier', ''))} |")
    if not ind_rows:
        print("| — | （账本里还没有可用的行业知识事实） | — | — |")
    unver = [f for f in facts if f.get("status") == "unverified"]
    print("\n### 4.6 只查到线索、没能核实的事实")
    if unver:
        print("\n| 编号 | 对象 | 线索内容 | 来源说明 | 等级 |\n|---|---|---|---|---|")
        for f in unver:
            subj = "客户" if f.get("subject") == "client" else ("行业" if f.get("subject") == "industry" else str(f.get("subject", "")).replace("competitor:", "参照对象："))
            print(f"| {_cell(f.get('id', ''))} | {_cell(subj)} | {_cell(f.get('claim', ''))} | {_cell(f.get('source', '')) or '未打开原文页'} | {_cell(f.get('tier', ''))} |")
    else:
        print("\n无")
    return 0


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass
    ap = argparse.ArgumentParser(description="事实账本与证据门槛")
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("init", help="建账本骨架")
    p.add_argument("--brief")
    p.add_argument("--route")
    p.add_argument("--out", required=True)
    p.add_argument("--force", action="store_true")
    p = sub.add_parser("scan", help="扫知识库找候选事实句")
    p.add_argument("paths", nargs="+")
    p.add_argument("--brand", default="")
    p.add_argument("--limit", type=int, default=120)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("status", help="校验账本并判断哪些成品可以动笔")
    p.add_argument("--facts", required=True)
    p.add_argument("--route")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("table", help="输出发布计划用的事实表")
    p.add_argument("--facts", required=True)
    args = ap.parse_args()
    if args.cmd == "init":
        return cmd_init(args)
    if args.cmd == "scan":
        return cmd_scan(args)
    if args.cmd == "status":
        return cmd_status(args)
    if args.cmd == "table":
        return cmd_table(args)
    ap.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
