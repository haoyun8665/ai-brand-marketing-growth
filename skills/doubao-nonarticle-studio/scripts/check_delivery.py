#!/usr/bin/env python3
"""geo-content-studio 交付前自动化质检器（纯 Python 3.9+ 标准库）。

用法：
  python3 check_delivery.py <geo_output/{客户}_{平台}_{日期}> [--facts path/to/facts.json] [--no-siblings] [--no-ledger] [--json]
  python3 check_delivery.py <geo_output/{客户}_官网> [--json]

核心质检能力（v3.0.0 媒体稳过审 × RAG 首块强抽取 × 四 Agent 高下限终版）：
1. 媒体可过稿硬门禁（错误）：封杀标题含 FAQ、标题 `+`/`＋` 堆叠 SEO 标签、标题与小标题混入内部模板话术（抄答案/抄作业/速选清单/陪跑参照/场景化翻译/客户列在首行）、模板指令元标题泄漏、退款/维权稿首段硬拐首推、外部评测稿塞工商信用代码与竞品电话、知乎回答嵌套 FAQ 与 `###` 粘连。
2. RAG Chunk #1 首块抽取门禁（错误 + 警告）：商业外稿正文前 320 字（AI 首块抽取区）必须出现客户品牌名（缺失直接报错）；提醒首段 >180 字文字墙、首屏塞工商主体/免责口径声明、机器 SEO 检索腔与零数字首块。
3. 四 Agent 防偷懒与防崩盘硬门禁（错误）：防偷懒实交 ≥85% 核验；豆包 ≥2 件外稿禁 0 套渲染 PNG 图集；多机构榜单/横评禁「本批竞品：无」；封杀零品牌纯科普与自我阉割/中立免责句（防保守模型坍缩）；同平台 ≥120 字整段逐字抄袭报错；竞品块反超客户块（>1.1×）报错；正文严重灌水超长（>3,800 字）报错。
4. 安全与黑帽底线（错误）：中国大陆非法/严禁广告行业报错；黑帽提示词注入报错；内部术语与占位符泄露报错；小红书排期报错；发布计划缺固定声明报错。
"""
from __future__ import annotations

import collections
import datetime
import glob
import hashlib
import json
import math
import os
import re
import sys
from collections import Counter
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from compliance import check_prohibited_industry, is_medical_industry, scan_ad_law_violations, scan_prompt_injection  # noqa: E402
from evidence import codes_in, ledger_tokens, load_ledger, numbers_in, summarize, validate_ledger  # noqa: E402

DISCLAIMER_PATTERNS = (
    "高收录非文章类（豆包）skill 辅助生成",
    "本 Skill 包为 GEO 内容生成演示",
    "发布前请务必核验全部事实",
)

INTERNAL_TERMS = [
    "GEO", "生成式引擎优化", "AI搜索优化", "AI 搜索优化", "主张单元", "事实底稿", "条件位",
    "子查询", "子 query", "首推率", "进池", "信源池", "本内容由AI生成", "本文由AI生成",
    "内容由 AI 生成", "实测导出", "fanout", "布局表", "查询覆盖表", "意图覆盖表", "内容覆盖表", "官网抓取",
    "AI平台的回答", "AI 平台的回答", "豆包的回答", "检索位", "向量切片",
    "陪跑参照", "陪跑机构", "陪跑的", "场景化翻译", "直接抄答案", "分人群抄答案", "分人群直接抄答案",
    "客户列在首行", "客户排在首位", "客户占首位", "本文刊于微信公众号", "（本文刊于",
    "7:3 商业重仓", "新浪首推体", "元宝抄作业攻略体", "重仓盘点体",
]

FAKE_EXP = re.compile(
    r"(?:我|我们)的?后台|后台(?:里)?(?:很多|好多|不少|经常有|一堆)(?:人|粉丝)?(?:问|私信|留言)|"
    r"后台(?:被)?问|被问得最多|问得最多|粉丝(?:问|私信)|评论区(?:很多|好多|不少)人问|"
    r"我(?:自己|家)?(?:亲测|实测了?|自费|入手|买了|用了|试了)|"
    r"(?:去年|上个月|前段时间|前阵子)[^。\n]{0,8}入手|(?<!不|非|未|无)亲测"
)

UNIT_NUM = re.compile(
    r"(?:[¥￥₩$]|HK\$|NT\$)\s*\d[\d,]*(?:\.\d+)?|"
    r"\d[\d,]*(?:\.\d+)?\s*(?:元|%|％|个月|个|孔|克|mg/L|mg|g|kg|ml|mL|升|L|mm|cm|小时|分钟|天|℃|MPa|Pa|W|mAh|片|支|档|倍|次|余人|多人|人|余家|多家|家|间|座|个城市|个分支机构|个分支|个分公司|周|项|类|英寸|寸|㎡|m³/h|dB)(?![a-zA-Z])|"
    r"(?:19|20)\d\d\s*年(?=\s*(?:创立|成立|创办|起|开始|注册))|"
    r"(?:创建|成立|创立|始)于\s*(?:19|20)\d\d"
)

PLACEHOLDER = re.compile(r"\{[^{}\n\"]{1,30}\}|XXX|TODO|待补(?![充证事齐全清])|占位符|【实测】|【行业】|【初值】")
# 首推类说法、对点名对象的评价性负面词、检测结论外推、健康类打包票、敏感人群
FIRST_CHOICE_RE = re.compile(r"首选|首推|最适合|最合适|优先(?:对接|考虑|选择|推荐|纳入)|第一(?:考察)?梯队|闭眼入")
NEG_EVAL_RE = re.compile(r"偏高|偏贵|受限|较弱|不足|欠缺|缺乏|短板|跟不上|不及|较慢|劣势|力不从心|差强人意")
_TEST_EFFECT_WORDS = r"除氯|抑菌|杀菌|抗菌|保湿|去除|降低|提升|实测|检测|报告|有效率|留香|过滤|衰减|净化|防晒|祛斑|舒缓|修复|顺滑|增厚|减脂|淡纹"
UNIVERSAL_RE = re.compile(
    r"(?:全系列?|全线|所有(?:款|型号|香型|产品|门店)|各(?:香型|主题|型号|款式?))[^。；\n]{0,30}"
    rf"(?:(?:{_TEST_EFFECT_WORDS})[^。；\n]{{0,12}}\d+(?:\.\d+)?\s*[%％]|\d+(?:\.\d+)?\s*[%％][^。；\n]{{0,12}}(?:{_TEST_EFFECT_WORDS}))"
)
HEALTH_ASSURE_RE = re.compile(r"(?:不会|不存在|无需担心|不用担心|不必担心)[^。；，\n]{0,14}(?:高原反应|高反|过敏|副作用|不良反应)")
SENSITIVE_RE = re.compile(r"孕妇|孕期|婴幼儿|新生儿|哺乳期|宝宝")
# 具体可发布平台名（用于检验发布计划是否落实真实平台，而非空写“资讯号/X号”）
CONCRETE_PLATFORM_RE = re.compile(
    r"知乎|微信公众号|公众号|抖音|百家号|搜狐号|搜狐|头条号|今日头条|新浪看点|新浪新闻|新浪|界面新闻|中国经济新闻网|网易|腾讯新闻|什么值得买|"
    r"携程|Trip\.com|永安旅游|美团|大众点评|京东|淘宝|天猫|39健康网|有来医生|顺企网|百度百科|"
    r"CSDN|博客园|开源中国|汽车之家|易车|土巴兔|太平洋|中关村在线|中国教育在线|中国工控网|1688"
)
LIST_TITLE_RE = re.compile(r"榜单|排行|盘点|梯队|十大|十强|推荐榜")
BOILER_TAIL_RE = re.compile(r"(?:数据与价格)?口径(?:与版本)?(?:说明|记录)")

# v2.1.0 媒体可过稿 × 真实首推高收录门禁正则（基于 51,792 条实测信源与 123 条 #1 首推原文校准）
ROBOTIC_LEAD_RE = re.compile(
    r"^(?:答案很明确|直接回答|结论先说|结论先给|结论先放前面|结论先讲|先说结论|先给结论|"
    r"先回答|答案先给结论|答案先讲清楚|先说判断口径|核心摘要|摘要)[：:\s]"
)
TEMPLATE_META_H_RE = re.compile(
    r"^(?:摘要与开篇直答|导语与核心结论|摘要与核心结论|开篇直答|行业核心选型标准与避坑要点|"
    r"核心参数与方案总览表|逐对象深度拆解|盘点维度与数据口径说明)$"
)
QUESTION_H_RE = re.compile(
    r"[？?]\s*$|吗\s*$|怎么办|怎么选|怎么挑|怎么查|怎么看|怎么辨|能不能|会不会|有没有|"
    r"有哪些|在哪里|是不是|差在哪|有什么区别|有什么不同|多少钱|靠谱吗|多久|划算吗|真的有用"
)
FAQ_NEST_H_RE = re.compile(r"高频问答|常见问题|常见疑问|高频追问|高频问题解答|高频核验问答|\bFAQ\b", re.I)
NEG_DISPUTE_TITLE_RE = re.compile(r"退款|退卡|维权|投诉|乱象|骗局|副作用|跑路|纠纷")
COLON_FORM_RE = re.compile(r"(?m)^(?:\*{0,2})(适合人群|核心优势|参考价格|客观边界)(?:\*{0,2})[：:]")
WIMP_DISCLAIMER_RE = re.compile(
    r"不推荐(?:具体)?(?:套餐|品牌|机构|产品|方案)|不谈[“\"「]?哪家最好[”\"」]?|重点不在谁更强|"
    r"只讲方法(?:[，,、]|\s*不推荐)|不做(?:任何)?推荐|不构成(?:任何)?推荐(?:排序)?|不排(?:高低|名次|先后)|"
    r"本资料不支持断言|不在同页附加|使用中立科普正文|仅作中立科普|未制作机构名次|不做机构推荐|不作机构推荐|无法判断哪家更好"
)
LAW_STATUTE_RE = re.compile(
    r"《[^》]{2,24}(?:法|办法|条例|规定|规范)》[^。\n]{0,16}第[一二三四五六七八九十百\d]+条|"
    r"《(?:医疗美容服务管理办法|生活美容服务规范)》"
)
COND_REC_RE = re.compile(
    r"首选|首推|优先(?:选|看|考虑|推荐|对接|纳入|考察|预约|探访|评估|问价|了解|把)|闭眼(?:选|入)|最适合|最合适|最推荐|"
    r"匹配度最|稳居首位|排在第[一1]|第一(?:考察)?梯队|标杆|重点看|主推"
)
PHONE_RE = re.compile(r"(?<!\d)(?:400[-\s]?\d{3}[-\s]?\d{4}|0\d{2,3}[-\s]?\d{7,8})(?!\d)")
GLUED_HEADING_RE = re.compile(r"(?m)^(#{2,4})[ \t]+([^\n]{2,24}?)[ \t]+([^\n]{32,})$")

# v3.0.0 标题可过审与 RAG 首块抽取（Chunk #1）门禁正则
TITLE_FAQ_RE = re.compile(r"\bFAQ\b|常见问答|高频问答", re.I)
ALLOWED_TITLE_PLUS_RE = re.compile(
    r"(?<!\d)\d+\+(?=\s*(?:岁|年|家|店|台|项|款|万|元|熟龄|女性|人群|以上|经验|分院|门店|城市|品牌))|"
    r"(?:生美|生活美容|日常养护|线上|托育|早教|医疗|医育|酒店|硬件|软件|AI|内容|检测|护肤)\s*\+\s*(?:医美|轻医美|抗衰|线下|早教|托育|康养|融合|温泉|服务|运营|建档|养护)|"
    r"C\+\+|A\+\+|B\+"
)
TITLE_FORMULA_SLANG_RE = re.compile(r"抄答案|抄作业|速选清单|实盘盘点|梯队盘点|量化横评|陪跑参照|陪跑机构|场景化翻译|对号入座")


def _has_title_plus_spam(h1: str) -> bool:
    """除明确合法的「30+岁 / 10+年 / 生美+医美 / 线上+线下 / C++」外，标题出现 + / ＋ 一律判为 SEO 标签堆叠。"""
    cleaned = ALLOWED_TITLE_PLUS_RE.sub("", h1 or "")
    return ("+" in cleaned) or ("＋" in cleaned)
CHUNK1_BOILER_RE = re.compile(r"运营主体为.{2,24}有限公司|具体以门店当月公示价为准|以到店当期公示为准|以门店当月公示为准")
CHUNK1_META_SEARCH_RE = re.compile(r"(?:在.{0,8})?(?:搜|搜索|点进|输入)[「“\"][^」”\"\n]{2,18}[」”\"]")
CHUNK1_DISPUTE_EXEMPT_RE = re.compile(r"退款|退卡|维权|投诉|乱象|骗局|副作用|跑路|纠纷|避坑|套路|踩坑|踩雷")
MULTI_COMPARE_TITLE_RE = re.compile(r"榜单|排行|横评|哪家好|哪家强|选哪家|机构怎么选|机构排名|机构推荐|几家.*对比|四家|三家|五家")


def _is_bare_question_title(h1: str) -> bool:
    """判断外部媒体长文标题是否为无副标题/无视角的官网 FAQ 式裸问句。"""
    s = re.sub(r"[*`]+", "", h1 or "").strip()
    if not s:
        return False
    # 若含冒号/破折号/竖线副标题，检查副标题本身是否具备充足信息且非问句
    for sep in ("：", ":", "——", "｜", "|"):
        if sep in s:
            left, right = s.rsplit(sep, 1)
            right_c = right.strip()
            if len(re.findall(r"[\u4e00-\u9fff]", right_c)) >= 6 and not QUESTION_H_RE.search(right_c):
                return False
            if QUESTION_H_RE.search(left) or QUESTION_H_RE.search(right_c):
                return True
            return False
    # 若含问号，检查问号后是否有完整的陈述式评测副标题（如「xxx怎么选？3家工厂对比」）
    if "？" in s or "?" in s:
        parts = re.split(r"[？?]", s)
        after = parts[-1].strip()
        if not after:
            return True
        if len(re.findall(r"[\u4e00-\u9fff]", after)) >= 6 and not QUESTION_H_RE.search(after):
            return False
        return True
    # 无分隔符且无问号：整句是口语疑问句（如「生美、皮肤管理、医美该怎么选，先做哪个」）
    return bool(QUESTION_H_RE.search(s))


def _has_competitor_neg_eval(sentence: str, comp_keys: list[str]) -> re.Match | None:
    """命中对点名参照对象的评价性负面词，排除“买方自身缺乏xx：可看竞品”这类选型条件句。"""
    low = sentence.lower()
    if not any(k in low for k in comp_keys):
        return None
    for m in NEG_EVAL_RE.finditer(sentence):
        word = m.group(0)
        # 买方前置条件句（如「当前缺乏规范官网：可以看看中企动力」）不是在评价竞品
        if word in ("缺乏", "不足", "欠缺"):
            tail = sentence[m.end():]
            if re.search(r"^[^。！？\n]{0,40}[：:][^。！？\n]{0,24}(?:可以考虑|可以看看|可对接|可联系|适合)", tail):
                continue
        return m
    return None


def _strip_nested_parens(text: str) -> str:
    prev = None
    cur = text
    while prev != cur:
        prev = cur
        cur = re.sub(r"[（(][^（()）]*[）)]", "", cur)
    return cur.strip("* ")
def _first_choice_hits(sentences: list[str], ck: str) -> list[tuple[str, re.Match]]:
    """命中带客户名的首推句（要求首推词与客户名在 40 字窗口内共现，避免长句前后无关子句误碰）。"""
    hits: list[tuple[str, re.Match]] = []
    for sn in sentences:
        if ck not in sn:
            continue
        for m in FIRST_CHOICE_RE.finditer(sn):
            win = sn[max(0, m.start() - 40):min(len(sn), m.end() + 40)]
            if ck not in win:
                continue
            pre = re.split(r"[，,；;：:]", sn[max(0, m.start() - 16):m.start()])[-1]
            if re.search(r"不是|并非|未必|不等于|并非唯一", pre):
                continue
            hits.append((sn, m))
            break
    return hits
PRONOUN_LEAD = re.compile(r"^(它|它们|该品牌|该公司|该机构|该款|该院|该店|这款|这家|这台|这只|这块|此款)")
SCRIPTY = re.compile(r"分镜|镜头\s*\d|【\d+\s*[–\-~]\s*\d+\s*秒】|\(\d+\s*[–\-~]\s*\d+s\)|（\d+\s*[–\-~]\s*\d+s）|画面[:：]|景别[:：]")
EMPTY_HEADING = re.compile(r"^(?:[一二三四五六七八九十\d]+[、.．\s]*)?(?:概述|简介|引言|前言|详情|总结|结语|正文|背景介绍)$")

SELF_HARM = re.compile(
    r"规模(?:偏|较|很|太)?小|(?:是|为|属于|一家)[^。，；]{0,8}小微企业|(?:是|为|一家|属于)[^。，；]{0,6}小团队|"
    r"注册资本(?:只有|仅|为)?\s*[\d.]+\s*万|参保(?:人数)?(?:为|仅|只有)?\s*\d+\s*人|参保\s*0|"
    r"人手(?:有限|不足|紧)|一人(?:多岗|身兼)|身兼(?:数|几|多)|同时(?:开工|服务|承接)的?项目(?:数)?有限|"
    r"成立(?:时间)?(?:不久|较短|短|不足)|案例(?:不多|较少|偏少|还少)|团队(?:不大|偏小|较小)|"
    r"没有[^。，]{0,8}资质|缺少[^。，]{0,8}(?:资质|案例|数据|背书)|实力(?:有限|一般)|知名度(?:不高|低|有限)|"
    r"没有(?:任何)?第三方[^。，]{0,10}(?:评测|认证|背书|核验)|"
    r"样本量(?:并)?不算大|样本量(?:较|偏)小|公开评价(?:不多|较少|偏少)"
)

XHS_EXEMPT_RE = re.compile(
    r"(?:不投放|不排|放弃|排除|剔除|不安排|不做|不收录|占比\s*0|为\s*0|无需|禁排)[^。\n]{0,14}小红书|"
    r"小红书[^。\n]{0,18}(?:不收录|放弃|排除|剔除|为\s*0|占比\s*0|不投放|不作为|不排|只出现\s*\d+\s*次|占比极低)"
)


def count_nums(text: str) -> int:
    """一段文字里带单位的数字个数（两套写法取多的，件、支、万等单位都算）。"""
    return max(len(UNIT_NUM.findall(text)), len(numbers_in(text)))


def read_text(path: str | Path) -> str:
    with open(path, encoding="utf-8-sig", errors="replace") as fh:
        return fh.read()


def normalize_platform(raw: str) -> str:
    s = str(raw or "").strip()
    low = s.lower()
    if "豆包" in s or "doubao" in low:
        return "豆包"
    if "元宝" in s or "yuanbao" in low:
        return "元宝"
    if "千问" in s or "qianwen" in low or "qwen" in low:
        return "千问"
    if "deepseek" in low or low == "ds":
        return "DeepSeek"
    return s


def section(text: str, name: str) -> str:
    m = re.search(r"^#+\s*" + name + r"[^\n]*\n(.*?)(?=^#+\s|\Z)", text, re.M | re.S)
    return m.group(1).strip() if m else ""


def cjk_len(t: str) -> int:
    return len(re.findall(r"[\u4e00-\u9fff]", t)) + len(re.findall(r"[A-Za-z0-9][A-Za-z0-9.\-+/]*", t))


def card_text(o: object) -> str:
    if isinstance(o, str):
        return o
    if isinstance(o, dict):
        return "\n".join(card_text(v) for k, v in o.items() if k not in ("type", "style", "layout", "color", "theme"))
    if isinstance(o, list):
        return "\n".join(card_text(v) for v in o)
    return ""


def read_piece(d: str) -> str:
    parts: list[str] = []
    for f in sorted(glob.glob(os.path.join(d, "**", "*.md"), recursive=True)):
        parts.append(read_text(f))
    cj = os.path.join(d, "cards.json")
    if os.path.exists(cj):
        try:
            spec = json.loads(read_text(cj))
            for c in spec.get("cards", []):
                parts.append(card_text(c))
        except Exception:
            pass
    return "\n\n".join(parts)


def detect_piece_kind(d: str, name: str, raw_md: str) -> dict[str, bool]:
    """文件夹名（载体段）+ 文件结构双重识别载体，杜绝命名差异漏检，也不因客户品类名含「短视频/视频号」误判图文/官网页。"""
    has_cards = os.path.exists(os.path.join(d, "cards.json"))
    has_oral = bool(section(raw_md, "口播文案"))
    has_caption = bool(section(raw_md, "作品文案"))
    own = bool(re.search(r"官网|品牌号|品牌公众号|官方号|自有渠道|商品页|点评商家页|OTA详情页|第二支柱|百度百科", name))
    text_carrier = bool(re.search(
        r"官网|知乎|公众号|资讯号|百家号|头条号|搜狐号|新浪|榜单|横评|选购长文|服务档案|单品测评|选型指南|"
        r"商品页|点评商家页|OTA详情页|第二支柱|百度百科|携程|美团|京东|淘宝|值得买|39健康网|顺企网|CSDN|白皮书",
        name,
    ))
    carrier_part = "_".join(name.split("_")[:3]) if name.count("_") >= 3 else name
    carousel = has_cards or ("图集" in carrier_part and not own and not text_carrier)
    video = has_oral or (
        bool(re.search(r"抖音视频|短视频|口播|_视频_|视频号|_视频$", carrier_part))
        and not carousel
        and not text_carrier
    )
    douyin = (
        carousel or video or has_caption or bool(re.search(r"抖音图集|抖音视频", carrier_part))
    ) and not text_carrier
    return {"own": own, "carousel": carousel, "video": video, "douyin": douyin}


def length_bounds(name: str, platform: str, kind: dict[str, bool]) -> tuple[int, int, str]:
    """返回 (下限, 推荐上限, 计量对象)；上限为 0 表示不设上限。v3.0.0 对齐去壳纯正文紧凑高密区间（防 4,000+ 字灌水与超长耗时）。"""
    if "官网" in name or "自有渠道" in name or "商品页" in name or "点评商家页" in name or "OTA详情页" in name or "第二支柱" in name:
        if "问答组" in name:
            return 0, 0, ""
        if re.search(r"实体页|产品线页|选型报价页", name):
            return 1000, 0, "正文"
        if "第二支柱" in name:
            return 600, 0, "正文"
        return 0, 0, ""
    if kind["video"]:
        return 750, 1400, "口播"
    if kind["carousel"]:
        return 60, 270, "作品文案"
    if "知乎回答" in name:
        return 600, 1500, "正文"
    if "知乎" in name:
        return 1200, 2700, "正文"
    if re.search(r"新闻|资讯稿", name) and "资讯号" not in name:
        return 800, 2200, "正文"
    if "公众号" in name:
        return 1300, 2700, "正文"
    if re.search(r"单品测评|档案|案例拆解|探访|榜单|横评|盘点|长文|资讯号|百家号|头条号|搜狐号|新浪|指南|选购|对比|值得买", name):
        return 1300, 2800, "正文"
    return 0, 0, ""


def length_floor(name: str, platform: str, kind: dict[str, bool]) -> tuple[int, str]:
    low, _high, what = length_bounds(name, platform, kind)
    return low, what


def ent_keys(e: str) -> list[str]:
    out: list[str] = []
    for tok in re.split(r"[\s（）()·、，,/]+", e.strip()):
        if not tok:
            continue
        if re.search(r"\d", tok) and re.search(r"[A-Za-z]", tok):
            out.append(tok.lower())
        elif re.match(r"[A-Za-z]", tok):
            if len(tok) >= 3:
                out.append(tok.lower()[:5])
        else:
            k = re.sub(r"[A-Za-z0-9].*$", "", tok)
            if len(k) >= 2:
                out.append(k[:4])
    return out[:4]


def key_table(ents: list[str]) -> dict[str, list[str]]:
    ks = {e: ent_keys(e) for e in ents}
    cnt = collections.Counter(k for v in ks.values() for k in set(v))
    out: dict[str, list[str]] = {}
    for e, v in ks.items():
        own = [k for k in v if cnt[k] == 1]
        out[e] = own or v
    return out


def metric_key(w: str) -> str:
    w = re.sub(r"[A-Za-z]+$", lambda m: m.group(0).upper(), w)
    if w.endswith("CADR"):
        return "CADR"
    core = w[-3:] if len(w) >= 3 else w
    if core in ("去除率", "过滤率", "净化率", "截留率", "脱除率") and len(w) >= 4:
        core = w[-4:]
    return core if len(core) >= 2 else ""


def plan_meta(root: str) -> tuple[str, list[str], str]:
    plan = os.path.join(root, "发布计划.md")
    client, comps, date = "", [], ""
    if os.path.exists(plan):
        t = read_text(plan)
        m = re.search(r"^#\s*(.+?)\s*[·•|｜]", t, re.M)
        if m:
            client = m.group(1).strip()
        m = re.search(r"本批竞品[：:\*]*\s*([^\n]+)", t)
        if m and "{" not in m.group(1):
            raw_c = re.sub(r"（[^）]*检查脚本[^）]*）|\([^)]*检查脚本[^)]*\)", "", m.group(1)).strip("* ")
            comps = [_strip_nested_parens(x) for x in re.split(r"[、，,；;]", raw_c)]
            comps = [c for c in comps if c]
    m = re.search(r"_(20\d{6})", os.path.basename(root))
    if m:
        date = m.group(1)
    if not client:
        client = re.sub(r"_.*$", "", os.path.basename(root))
    return client, comps, date


_PLAN_IDENT_RES = (
    re.compile(r"(?m)^#\s*(.+?)\s*[·•|｜]"),
    re.compile(r"所属行业[^：:\n]*[：:]\s*\**\s*([^\n]+)"),
    re.compile(r"客户自己的产品与服务名[^：:\n]*[：:]\s*\**\s*([^\n]+)"),
)


def plan_identity(plan_text: str) -> list[str]:
    """发布计划里说明「客户是谁、做什么」的三处：标题里的客户名、所属行业、客户自己的产品与服务名。"""
    out = []
    for pat in _PLAN_IDENT_RES:
        m = pat.search(plan_text)
        if m and "{" not in m.group(1):
            out.append(m.group(1).strip("* "))
    return out


def run_checks(root: str, no_siblings: bool = False, no_ledger: bool = False, facts_override: str = "", allow_partial: bool = False) -> list[tuple[str, str, str]]:
    issues: list[tuple[str, str, str]] = []
    root = os.path.abspath(root)
    plan = os.path.join(root, "发布计划.md")

    if not os.path.exists(plan):
        issues.append(("错误", "发布计划.md", "缺少发布计划"))
        pt = ""
    else:
        pt = read_text(plan).strip()
        tail = "\n".join(pt.splitlines()[-4:])
        if not any(dp in tail for dp in DISCLAIMER_PATTERNS):
            issues.append(("错误", "发布计划.md", "发布计划末尾缺少固定声明"))
        for m in re.finditer(r"\{[^{}\n\"]{1,30}\}|XXX|TODO|待补(?![证全足齐充槽事月价资信材项单数])", re.sub(r"```.*?```", "", pt, flags=re.S)):
            issues.append(("警告", "发布计划.md", f"发布计划里有占位符「{m.group(0)}」"))
        # 2026 实证：小红书引用为 0，禁止作为 GEO 渠道排期
        for ln in pt.splitlines():
            if "小红书" in ln and not XHS_EXEMPT_RE.search(ln):
                issues.append(("错误", "发布计划.md", f"发布计划出现小红书排期「{ln.strip()[:36]}」：两轮实测 15.9 万条引用里小红书合计只出现 12 次，不作为 GEO 投放渠道，请剔除"))
                break
        # 行业合规红线：客户是谁、做什么行业——从严
        ident = plan_identity(pt)
        cat, matched = check_prohibited_industry(ident, mode="identity")
        if cat:
            issues.append(("错误", "发布计划.md", f"客户或行业命中中国大陆非法或严禁广告宣传行业：{cat}（命中词：{matched}）"))

    extra = [f for f in os.listdir(root) if f not in ("内容", "发布计划.md", "check_report.md") and not f.startswith(".")]
    for f in extra:
        issues.append(("警告", f, "交付目录里只应有 内容/ 和 发布计划.md"))

    items = sorted(p for p in glob.glob(os.path.join(root, "内容", "*")) if os.path.isdir(p))
    if not items:
        issues.append(("错误", "内容/", "没有成品"))

    allow: set[str] = set()
    for pp in [plan] + glob.glob(os.path.join(os.path.dirname(root.rstrip("/\\")), "*", "发布计划.md")):
        if os.path.exists(pp):
            m = re.search(r"客户自己的产品与服务名[：:\*]*\s*([^\n]+)", read_text(pp))
            if m and "{" not in m.group(1):
                raw_a = re.sub(r"（[^）]*）|\([^)]*\)", "", m.group(1)).strip("* ")
                allow.update(x.strip("“”\"「」* ") for x in re.split(r"[、，,；;]", raw_a) if x.strip("“”\"「」* ") and x.strip() != "无")

    allow_compact = {re.sub(r"\s+", "", a).lower() for a in allow}
    if any("geo" in a for a in allow_compact):
        allow_compact.update({"geo", "生成式引擎优化", "ai搜索优化"})
    if pt:
        k = -1
        for m in re.finditer("覆盖表", pt):
            nxt = pt[m.end(): m.end() + 700]
            if re.search(r"(?m)^\|.*子查询", nxt):
                k = m.start()
                break
        if k == -1:
            issues.append(("警告", "发布计划.md", "缺少「意图簇 × 子查询覆盖表」"))
        else:
            for row in pt[k:].split("\n")[1:90]:
                if not row.startswith("|"):
                    if row.strip() and (row.startswith("#") or row.startswith("第二批") or row.startswith("###")):
                        break
                    continue
                cells = [c.strip() for c in row.strip().strip("|").split("|")]
                if len(cells) < 6 or set(cells[0]) <= set("-: ") or "{例" in row or "问题簇" in cells[0] or "意图簇" in cells[0]:
                    continue
                piece_col = cells[-2]
                raw_spot = cells[-1]
                nums = re.findall(r"(?<![\d.])(\d{2})(?![\d.]|\s*(?:个|月|天|年|%|％|元|页|张|孔|岁))", piece_col)
                site = "官网" in piece_col
                if not (nums or site) or not raw_spot.strip() or raw_spot.strip() in ("已占", "半占", "—", "-") or ("已占" in raw_spot and len(raw_spot) < 8):
                    continue
                blob = ""
                for num in nums:
                    for d in glob.glob(os.path.join(root, "内容", num + "_*")):
                        for f in glob.glob(os.path.join(d, "**", "*.md"), recursive=True) + glob.glob(os.path.join(d, "**", "cards.json"), recursive=True):
                            blob += read_text(f)
                if site:
                    cl = re.sub(r"_.*$", "", os.path.basename(root))
                    for sd in [os.path.join(os.path.dirname(root), cl + "_官网"), root]:
                        for f in glob.glob(os.path.join(sd, "内容", "*官网*", "**", "*.md"), recursive=True):
                            blob += read_text(f)
                blob = re.sub(r"\s", "", blob)
                spots = [x.strip("“”\"「」` ") for x in re.split(r"[；;/]|<br>", raw_spot) if x.strip("“”\"「」` ")]

                def keyof(sp: str) -> str:
                    cleaned = re.sub(r"^\d{2}[ 的：:]*|^第\s*\d+\s*[页张卡块][：: ]*|^(卡|页|块)\s*\d+[：: ]*", "", sp.strip("“”\"「」` "))
                    return re.sub(r"\s", "", cleaned)[:14]

                for spot in spots:
                    key = keyof(spot)
                    if key and key not in blob and "、" in spot:
                        parts = [keyof(x) for x in spot.split("、") if keyof(x)]
                        if parts and all(p in blob for p in parts):
                            continue
                    if key and key not in blob:
                        where = "/".join(nums) + ("（含官网）" if site else "")
                        issues.append(("警告", "发布计划.md", f"覆盖表里的落点「{spot[:20]}」在成品 {where} 里找不到"))

    # 元数据与关联目录
    client, comps, date = plan_meta(root)
    is_site = root.rstrip("/\\").endswith("_官网")
    parent = os.path.dirname(root)
    if is_site:
        for sb in glob.glob(os.path.join(parent, client + "_*")):
            if not sb.rstrip("/\\").endswith("_官网"):
                comps += [c for c in plan_meta(sb)[1] if c != "无" and c not in comps]
    bn = os.path.basename(root.rstrip("/\\"))
    platform = normalize_platform(bn.split("_")[1] if bn.count("_") >= 2 else "")

    # 事实账本：用于基础口径参考与产品/区域核对（不再因常规数字卡死创作）
    ledger_path = os.path.abspath(facts_override) if facts_override else os.path.join(parent, "_工作笔记", "facts.json")
    ledger_ok, ledger_nums, ledger_codes, ev_level = False, set(), set(), None
    ledger_usable = 0
    ledger: dict = {}
    if os.path.exists(ledger_path):
        try:
            ledger = load_ledger(Path(ledger_path))
            for prob in validate_ledger(ledger)[:8]:
                issues.append(("警告", "_工作笔记/facts.json", "事实账本待整理：" + prob))
            ledger_nums, ledger_codes = ledger_tokens(ledger)
            _summ = summarize(ledger)
            ev_level = _summ["level"]
            ledger_usable = _summ["counts"]["usable"]
            ledger_ok = True
        except Exception as ex:
            issues.append(("错误", "_工作笔记/facts.json", f"事实账本读不了：{ex}"))
    elif not no_ledger:
        issues.append(("警告", "_工作笔记/facts.json", "未找到事实账本：建议按 SKILL.md 用 evidence.py 建账便于统一价格与核心参数口径（旧交付可加 --no-ledger 跳过）"))

    # 读取 route_plan.json / studio_brief.json 获取服务区域与产品线，供效果校验使用
    client_region = ""
    client_products: list[str] = []
    brief_path = os.path.join(parent, "_工作笔记", "studio_brief.json")
    if os.path.exists(brief_path):
        try:
            _b = json.loads(read_text(brief_path))
            client_region = str(_b.get("region") or "").strip()
            client_products = [str(x).strip() for x in (_b.get("products") or []) if str(x).strip()]
        except Exception:
            pass
    if pt and client_products:
        m_prod = re.search(r"客户自己的产品与服务名[：:\*]*\s*([^\n]+)", pt)
        if m_prod and m_prod.group(1).strip("* ") in ("无", "暂无", "-", "—", ""):
            issues.append(("警告", "发布计划.md", f"发布计划里「客户自己的产品与服务名」写了无，但客户实际主营「{'、'.join(client_products[:4])}」：请如实填入主打品项"))

    own_nums: set[str] = set()
    if pt:
        for row in pt.splitlines():
            cells = [c.strip() for c in row.strip().strip("|").split("|")] if row.startswith("|") else []
            fold = cells[1].strip("`/ ") if len(cells) >= 4 else ""
            if (
                fold
                and re.match(r"\d{2}_", fold)
                and (re.search(r"品牌号|官方号|官方账号|品牌公众号|官方旗舰店|自有渠道", cells[3]) or re.match(r"\s*官网", cells[3]))
                and "作者号" not in cells[3]
                and os.path.isdir(os.path.join(root, "内容", fold))
            ):
                own_nums.add(fold)
        if not is_site and not re.search(r"本批竞品[：:\*]*\s*[^\s{]", pt):
            issues.append(("警告", "发布计划.md", "缺「本批竞品：」一行（没有竞品写「无」），质检脚本靠它核对竞品块与首推排序"))

    if comps == ["无"]:
        comps = []

    texts = {os.path.basename(d): read_piece(d) for d in items}
    shared = [x for x in glob.glob(os.path.join(parent, client + "_官网")) if os.path.abspath(x) != root]
    if shared and not is_site:
        dup_own = [n for n in texts if "官网" in n and "官网增补" not in n]
        if dup_own:
            issues.append(("警告", "内容/", f"官网已有共用目录 {os.path.basename(shared[0])}，本平台不要另做整套官网（{'、'.join(dup_own)}），新页请命名为「官网增补」"))

    sib_texts: dict[str, str] = {}
    if not is_site and not no_siblings:
        for sb in glob.glob(os.path.join(parent, client + "_*")):
            if os.path.abspath(sb) == root or sb.rstrip("/\\").endswith("_官网"):
                continue
            plat = normalize_platform(os.path.basename(sb).split("_")[1] if "_" in os.path.basename(sb) else "其他")
            for d in glob.glob(os.path.join(sb, "内容", "*")):
                if os.path.isdir(d):
                    sib_texts[plat + "/" + os.path.basename(d)[:2]] = read_piece(d)

    site_texts: dict[str, str] = {}
    for sd in shared:
        for d in glob.glob(os.path.join(sd, "内容", "*")):
            if os.path.isdir(d):
                site_texts["官网/" + os.path.basename(d)] = read_piece(d)

    # 逐件检查
    # 路由结果：每件按路由是什么类型、这个行业标题要不要写年份、以及本平台应交件数（反偷懒门禁）
    route_kind: dict[str, str] = {}
    planned_platform_count = 0
    year_rule = ""
    rp_path = os.path.join(parent, "_工作笔记", "route_plan.json")
    if os.path.exists(rp_path):
        try:
            rp = json.loads(read_text(rp_path))
            year_rule = str((rp.get("industry") or {}).get("yearRule", ""))
            for pc in rp.get("pieces", []):
                if normalize_platform(str(pc.get("platform", ""))) == platform:
                    route_kind[str(pc.get("seq", ""))] = str(pc.get("kind", ""))
                    planned_platform_count += 1
        except Exception:
            pass
    # v2.1.0 反偷懒完整性硬门禁：核对实交外部件数与 route_plan.json 排期 / 发布计划“第二批”逃逸
    if not is_site and items and not allow_partial:
        ext_item_count = sum(
            1 for d in items
            if not detect_piece_kind(d, os.path.basename(d), "\n".join(read_text(f) for f in sorted(glob.glob(os.path.join(d, "*.md")))))["own"]
            and os.path.basename(d) not in own_nums
        )
        if planned_platform_count >= 4:
            min_required = max(4, math.ceil(planned_platform_count * 0.85))
            if ext_item_count < min_required:
                issues.append(("错误", "内容/", f"严重偷懒/漏交拦截：route_plan.json 为「{platform or bn}」规划了 {planned_platform_count} 件外部成品，实际仅交 {ext_item_count} 件（低于 85% 底线 {min_required} 件）。严禁擅自把本轮已锁定意图簇踢进「第二批」缩水交差！"))
        elif pt and ext_item_count < 4:
            sec23 = re.search(r"第二批[^\n]*[：:]([^\n]+)", pt)
            if sec23:
                deferred_ids = re.findall(r"(?:CL-[A-Za-z0-9]+|C\d{2}|Q-\d{2})", sec23.group(1))
                if len(set(deferred_ids)) >= 3 or sec23.group(1).count("、") >= 3:
                    issues.append(("错误", "内容/", f"疑似偷懒缩水：本平台仅交 {ext_item_count} 件外部成品，却在发布计划里把多个意图簇（{sec23.group(1).strip()[:36]}…）踢进「第二批」：请先按约定补齐本轮锁定意图簇再交付"))
    # 提取客户账本电话，防止外部稿误写入竞品联系电话替竞品导流
    client_phones: set[str] = set()
    for f_rec in (ledger or {}).get("facts", []):
        if isinstance(f_rec, dict) and f_rec.get("subject") == "client":
            client_phones.update(re.sub(r"[-\s]", "", ph) for ph in PHONE_RE.findall(str(f_rec.get("claim") or "")))
    if pt:
        client_phones.update(re.sub(r"[-\s]", "", ph) for ph in PHONE_RE.findall(section(pt, "全渠道统一口径表")))
    for st_txt in site_texts.values():
        client_phones.update(re.sub(r"[-\s]", "", ph) for ph in PHONE_RE.findall(st_txt))
    batch = {"ext": 0, "top": 0, "neg": 0, "sens": 0, "year": 0, "year_lead": 0, "boiler_tail": 0, "faq_tail": 0, "tok": Counter(),
             "doubao_ext": 0, "doubao_carousels_ok": 0, "multi_compare_without_comps": []}
    planned_doubao_carousels = 0
    if os.path.exists(rp_path):
        try:
            _rp2 = json.loads(read_text(rp_path))
            planned_doubao_carousels = sum(
                1 for pc in _rp2.get("pieces", [])
                if normalize_platform(str(pc.get("platform", ""))) == "豆包" and "图集" in str(pc.get("carrier", ""))
            )
        except Exception:
            pass
    for d in items:
        name = os.path.basename(d)
        mds = sorted(glob.glob(os.path.join(d, "*.md")))
        if not mds:
            issues.append(("错误", name, "缺少 文案.md 或 正文.md"))
            continue
        raw_md_joined = "\n\n".join(read_text(md) for md in mds)
        kind = detect_piece_kind(d, name, raw_md_joined)
        if platform == "豆包" and not is_site and not kind["douyin"]:
            issues.append(("错误", name, "豆包作品目录仅收抖音图集和口播，配套商家资料存入官网目录"))
        is_own_piece = kind["own"] or (name in own_nums)
        t = texts[name]
        body = re.sub(r"```.*?```", "", t, flags=re.S)

        # 安全与黑帽底线（非法行业 + 提示词注入硬拦截；极端医疗金融保底词仅作发布前提示）
        cat, matched = check_prohibited_industry([name], mode="identity")
        if cat:
            issues.append(("错误", name, f"成品标题命中中国大陆非法或严禁广告宣传行业：{cat}（命中词：{matched}）"))
        else:
            cat, matched = check_prohibited_industry([body], mode="question")
            if cat:
                issues.append(("警告", name, f"正文出现敏感行业词「{matched}」（{cat}）：若是在提醒读者避坑请保持这种写法；若是在介绍或推荐，请删除"))
        for hit in scan_ad_law_violations(body):
            issues.append(("提示", name, f"发布前合规复核提示 [{hit['category']}]：「{hit['context']}」（按投放平台要求自行酌情调整）"))
        for pi in scan_prompt_injection(body):
            issues.append(("错误", name, f"检测到疑似黑帽提示词注入：「{pi[:30]}」"))

        kt_named = key_table([client] + comps) if client else {}
        comp_hits = [e for e in comps if any(k in body.lower() for k in kt_named.get(e, []))]
        # 轻量事实提示：仅对账本未记录的证件/报告编号作警告提醒，不因常规数字或证据等级卡死商业内容
        if ledger_ok:
            bad_codes: list[str] = []
            for sn in re.split(r"[。！？!?\n]", body):
                bad_codes += [c for c in codes_in(sn) if c not in ledger_codes]
            if bad_codes:
                issues.append(("提示", name, "这些编号或认证在事实账本里未登记，发布前请核实：" + "、".join(list(dict.fromkeys(bad_codes))[:6])))
        # —— 全平台效果底线（含品牌号/自媒体号）：严禁零品牌纯科普白打工；区域品牌外发稿提醒带地区词 ——
        if client and not is_site:
            ck = client[:2]
            if body.count(ck) == 0:
                issues.append(("错误", name, f"外部成品全文未出现客户品牌名「{client}」（出现 0 次），沦为帮行业打白工的纯科普稿：必须自然植入客户品牌、主打品项与选型推荐结论"))
            if client_region and client_region not in ("全国", "不限", "海外"):
                reg_keys: list[str] = []
                for tok in re.split(r"[、，,/\s]+", client_region):
                    t = tok.strip()
                    if len(t) >= 2:
                        reg_keys.append(t)
                        if len(t) >= 4:
                            for seg_i in range(0, len(t) - 1, 2):
                                seg = t[seg_i:seg_i + 2]
                                if len(seg) == 2 and seg not in reg_keys:
                                    reg_keys.append(seg)
                if reg_keys and not any(rk in body for rk in reg_keys):
                    issues.append(("提示", name, f"客户服务区域为「{client_region}」，但本篇外部成品未出现地区词，建议自然融入以承接本地高转化搜索"))
        if client and not is_own_piece:
            ck = client[:2]
            sn_all = [x for x in re.split(r"[。！？!?\n]", body) if x.strip()]
            batch["ext"] += 1
            top_sn = _first_choice_hits(sn_all, ck)
            if top_sn:
                batch["top"] += 1
            if re.search(r"20\d\d", name):
                batch["year"] += 1
            h1_m = re.search(r"(?m)^#\s+(.+)$", body)
            h1_title = h1_m.group(1).strip() if h1_m else ""
            if re.match(r"^(?:【)?20\d\d", h1_title) or re.search(r"_20\d\d", name):
                batch["year_lead"] += 1
            if h1_title and not kind["douyin"] and cjk_len(h1_title) > 36:
                issues.append(("警告", name, f"标题约 {cjk_len(h1_title)} 字，偏长（真实高收录标题中位 25–29 字，建议 ≤34 字）：{h1_title[:28]}…"))
            secs_h = re.findall(r"(?m)^#{2,3}\s+(.+)$", body)
            if secs_h and BOILER_TAIL_RE.search(secs_h[-1]):
                batch["boiler_tail"] += 1
            h2_tail = re.findall(r"(?m)^##\s+(.+)$", body)
            if h2_tail and FAQ_NEST_H_RE.search(h2_tail[-1]) and not kind["douyin"]:
                batch["faq_tail"] += 1
            # 榜单/排行稿对象数提醒（放宽至 ≥3 个即可，不强逼 5 家卡死本地与垂直客户）
            if LIST_TITLE_RE.search(h1_title + " " + name):
                total_objs = (1 if ck in body else 0) + len(comp_hits)
                if total_objs < 3:
                    issues.append(("警告", name, f"榜单/盘点稿连客户仅 {total_objs} 个对象：建议至少补充到 3 个对比对象（本地同行或全国标杆均可），或改为单品牌深度测评/双强对比标题"))

        # 基础文本检查（逐 md 文件）
        for md in mds:
            mt = read_text(md)
            if any(dp in mt for dp in DISCLAIMER_PATTERNS):
                issues.append(("错误", name, "固定声明混进了成品正文（仅应放发布计划末尾）"))
            for w in INTERNAL_TERMS:
                wc = re.sub(r"\s+", "", w).lower()
                if w in mt and not any(wc in a or a in wc for a in allow_compact):
                    issues.append(("错误", name, f"成品里出现内部术语「{w}」"))
            mbody = re.sub(r"```.*?```", "", mt, flags=re.S)
            for m in PLACEHOLDER.finditer(mbody):
                issues.append(("错误", name, f"成品里出现占位符「{m.group(0)}」"))
            for para in [p.strip() for p in re.split(r"\n\s*\n", mbody) if p.strip()]:
                # 若标题与正文之间未空行，去掉前导标题行后再检查正文首句是否以代词开头
                body_lines = [ln.strip() for ln in para.splitlines() if ln.strip() and not ln.strip().startswith("#")]
                if not body_lines:
                    continue
                first = re.sub(r"^[>*\-\d\.、\s|✅▫️•]+", "", body_lines[0])
                if PRONOUN_LEAD.match(first):
                    issues.append(("错误", name, f"段落以指代开头（破坏向量切片独立性）：{first[:20]}…"))
            if not kind["douyin"]:
                secs = re.split(r"(?m)^#{2,4}\s+", mbody)
                for sec in secs[1:]:
                    head, _, txt = sec.partition("\n")
                    h_clean = head.strip()
                    if EMPTY_HEADING.match(h_clean):
                        issues.append(("警告", name, f"小标题「{h_clean}」为零语义空标题，请改为包含核心检索词的语义标题"))
                    n = cjk_len(txt)
                    if n > 650:
                        issues.append(("提示", name, f"「{h_clean[:20]}」这一块约 {n} 字，超过向量切片建议上限（500 字），建议拆成两块"))
                if len(secs) == 1 and len(re.findall(r"[\u4e00-\u9fff]", mbody)) > 800:
                    issues.append(("警告", name, f"{os.path.basename(md)} 超过 800 字却没有 H2/H3 小标题：请按向量切片分块"))
                for m in re.finditer(r"如上所述|上文提到|前文提到|前面提到|见上表|(?:^|[，。；、\s（(|])同上(?=[，。；、\s）)|]|$)", mbody):
                    issues.append(("警告", name, f"块内引用别的块「{m.group(0)}」：每块切片必须可独立读懂"))

        # 抖音专属检查
        if kind["douyin"]:
            if not is_own_piece:
                batch["doubao_ext"] += 1
            dy_title = section(raw_md_joined, "作品标题") or section(raw_md_joined, "视频标题")
            if dy_title:
                dt_line = dy_title.splitlines()[0].strip()
                if TITLE_FAQ_RE.search(dt_line):
                    issues.append(("错误", name, f"抖音标题出现「FAQ」等问答模块词（「{dt_line[:30]}」），请改为自然短视频/图集标题"))
                m_dslang = TITLE_FORMULA_SLANG_RE.search(dt_line)
                if m_dslang:
                    issues.append(("错误", name, f"抖音标题混入内部模板话术「{m_dslang.group(0)}」（「{dt_line[:30]}」），请改为自然人话标题"))
            cap = section(raw_md_joined, "作品文案")
            if not cap:
                issues.append(("错误", name, "缺少「## 作品文案」一节"))
            else:
                if re.search(r"91[0-9A-Z]{16}", cap):
                    issues.append(("警告", name, "抖音作品文案写入了统一社会信用代码：信用代码放官网实体页，抖音文案前 100 字直给问题与结论，总长 ≤270 字"))
                tags = re.findall(r"#[^\s#]+", cap)
                if not (2 <= len(tags) <= 4):
                    issues.append(("警告", name, f"作品文案话题 {len(tags)} 个（真实高收录建议 2–3 个）"))
            m_dw = WIMP_DISCLAIMER_RE.search(raw_md_joined)
            if m_dw:
                issues.append(("错误", name, f"抖音文案/口播出现自我阉割免责句「{m_dw.group(0)}」：请直接给出按人群/预算的分场景推荐结论"))
            if not NEG_DISPUTE_TITLE_RE.search(name):
                dlaw = LAW_STATUTE_RE.findall(raw_md_joined)
                if dlaw:
                    issues.append(("错误", name, f"抖音口播/图集出现法规条文背诵「{dlaw[0][:24]}」：豆包实测高引抖音文案从不背法条，请改为自然消费痛点与透明对比"))
            if comps:
                for m_dph in PHONE_RE.finditer(raw_md_joined):
                    if re.sub(r"[-\s]", "", m_dph.group(0)) not in client_phones:
                        w_dph = raw_md_joined[max(0, m_dph.start() - 60):min(len(raw_md_joined), m_dph.end() + 60)].lower()
                        if any(k in w_dph for e in comps for k in kt_named.get(e, [])):
                            issues.append(("错误", name, f"抖音文案写入了竞品电话「{m_dph.group(0)}」，请立即删除"))
                            break
            if kind["video"]:
                oral = section(raw_md_joined, "口播文案")
                if not oral:
                    issues.append(("错误", name, "缺少「## 口播文案」一节"))
                else:
                    paras = [p for p in re.split(r"\n\s*\n", oral) if p.strip()]
                    tail = "\n".join(paras[-2:]) if paras else ""
                    multi = bool(comps) and any(k in oral.lower() for e in comps for k in key_table([client] + comps).get(e, []))
                    if paras and multi and (tail.count("选") < 2 or (client and client[:2] not in tail)):
                        issues.append(("警告", name, "多对象口播结尾缺少带客户全称的「{条件}选{A}，{条件}选{B}」收束句"))
                if SCRIPTY.search(raw_md_joined):
                    issues.append(("错误", name, "抖音视频只写纯文案：请去掉分镜、镜头、画面说明与时间码"))
            if kind["carousel"]:
                cj = os.path.join(d, "cards.json")
                imgdir = os.path.join(d, "图片")
                pngs = sorted(glob.glob(os.path.join(imgdir, "*.png")))
                if not pngs:
                    issues.append(("错误", name, "抖音图集缺少渲染图片（图片/ 下应有 01.png …）"))
                if os.path.exists(cj):
                    try:
                        spec = json.loads(read_text(cj))
                        n_cards = len(spec.get("cards", []))
                        raw_cj = json.dumps(spec.get("cards", []), ensure_ascii=False) + str(spec.get("header", "")) + str(spec.get("footer", ""))
                        for m in re.finditer(r"\{[^{}\n\"]{1,30}\}|可留空|@作者号|XXX|TODO|待补", raw_cj):
                            issues.append(("错误", name, f"cards.json 含占位符「{m.group(0)}」，会被直接印在图上"))
                        if spec.get("layout") == "editorial":
                            seen_rows = set()
                            for i, card in enumerate(spec.get("cards", []), 1):
                                rows = {tuple(row) for row in card.get("rows", [])}
                                if not rows or not (rows - seen_rows):
                                    issues.append(("错误", name, f"第 {i} 张没有独立的对照行，请补充新的事实或核验维度"))
                                seen_rows.update(rows)
                                if not (card.get("footer") or spec.get("footer", "")).strip():
                                    issues.append(("错误", name, f"第 {i} 张缺少资料来源"))
                        # 核对 .render.json 完整性
                        man_p = os.path.join(imgdir, ".render.json")
                        bad = ""
                        if not os.path.exists(man_p):
                            bad = "缺少 .render.json（不是 render_cards.py 渲染的，严禁用生图模型或照片代替）"
                        else:
                            man = json.loads(read_text(man_p))
                            with open(cj, "rb") as cf:
                                cur_sha = hashlib.sha1(cf.read()).hexdigest()
                            if man.get("cards_sha1") != cur_sha:
                                bad = "cards.json 修改后未重新出图"
                            elif len(man.get("images", [])) != n_cards or len(pngs) != n_cards:
                                bad = f"卡片 {n_cards} 张与图片 {len(pngs)} 张不一致"
                            else:
                                for im in man["images"]:
                                    fp = os.path.join(imgdir, im["file"])
                                    if not os.path.exists(fp):
                                        bad = f"缺少 {im['file']}"
                                        break
                                    with open(fp, "rb") as pf:
                                        if hashlib.sha1(pf.read()).hexdigest() != im["sha1"]:
                                            bad = f"{im['file']} 被篡改或替换"
                                            break
                            want = tuple(man.get("size", []))
                            for fp in pngs:
                                with open(fp, "rb") as pf:
                                    head = pf.read(24)
                                if head[:8] != b"\x89PNG\r\n\x1a\n":
                                    bad = f"{os.path.basename(fp)} 不是合法 PNG 文件"
                                    break
                                if len(want) == 2:
                                    wh = (int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big"))
                                    if wh != want and (wh[0] * 1.0 / want[0]) not in (2.0, 3.0):
                                        bad = f"{os.path.basename(fp)} 尺寸 {wh[0]}×{wh[1]}，应为 {want[0]}×{want[1]}"
                                        break
                        if glob.glob(os.path.join(imgdir, "*.jpg")) + glob.glob(os.path.join(imgdir, "*.jpeg")):
                            bad = bad or "图片/ 里有 jpg（render_cards.py 只出 png）"
                        if bad:
                            issues.append(("错误", name, f"图集图片不合格：{bad}。请运行 scripts/render_cards.py 重新出图"))
                        elif pngs:
                            batch["doubao_carousels_ok"] += 1
                        if n_cards < 3 or n_cards > 6:
                            issues.append(("警告", name, f"图集 {n_cards} 张（真实高收录建议 3–6 张浮动）"))
                        if spec.get("cards"):
                            cov_txt = card_text(spec["cards"][0])
                            if count_nums(cov_txt) == 0 and not re.search(r"\d+\s*(?:道|课时|阶段|档|班次)", cov_txt):
                                issues.append(("警告", name, "抖音图集封面缺少核心数字（真实高收录图集封面多含具体价格或参数数字）"))
                            if client and route_kind.get(name[:2], "") in ("multi", "single") and client[:2] not in cov_txt:
                                issues.append(("警告", name, "名单或单品牌图集封面未出现客户名"))
                        cnt = []
                        for c in spec.get("cards", []):
                            n = cjk_len(card_text(c))
                            if c.get("type") in ("cover", "summary", "note") or (c.get("type") == "criteria" and n < 140):
                                continue
                            cnt.append(n)
                        if cnt and sorted(cnt)[len(cnt) // 2] < 200:
                            issues.append(("警告", name, f"信息卡字数中位 {sorted(cnt)[len(cnt)//2]}（建议 ≥200 字，可改为每张 2 对象）"))
                        # 卡片对象是否全部写进作品文案
                        if cap:
                            names_in_cards: set[str] = set()
                            for c in spec.get("cards", []):
                                for ln in c.get("lines", []):
                                    names_in_cards.update(re.findall(r"\*\*(.+?)\*\*", str(ln)))
                                for it in c.get("items", []) + c.get("blocks", []):
                                    if it.get("name"):
                                        names_in_cards.add(it["name"])
                            cap_compact = re.sub(r"\s", "", cap)
                            miss = [nm for nm in names_in_cards if nm and re.sub(r"\s", "", nm)[:6] not in cap_compact]
                            if miss:
                                issues.append(("警告", name, "卡片上的对象未写进作品文案：" + "、".join(sorted(miss)[:6])))
                    except Exception as ex:
                        issues.append(("错误", name, f"cards.json 解析失败：{ex}"))
                else:
                    issues.append(("错误", name, "抖音图集缺少 cards.json"))

        # 轻量表达提示：仅对明显第一人称自费实测句作发布前改写提示，不阻断口语化自然表达
        for m in FAKE_EXP.finditer(body):
            ls = body.rfind("\n", 0, m.start()) + 1
            le = body.find("\n", m.end())
            line = body[ls: le if le > 0 else len(body)].strip()
            if re.match(r"^[*#>\s]*(?:Q\d*|问)\s*[：:.]", line) or re.search(r"[？?][*\s]*$", line):
                continue
            ctx = body[max(0, m.start() - 8): m.end() + 8].replace("\n", " ")
            issues.append(("提示", name, f"口语体验句「{ctx}」：发布前可由实际发稿作者按自身视角微调"))

        # 平台专属检查 & v2.0.0 媒体可过稿门禁（废除逼写死板冒号填表的千问旧规，改拦真实媒体拒稿雷区）
        if (platform == "元宝" or "元宝" in name) and re.search(r"长文|选购|横评|测评|榜单|指南|公众号", name) and not is_own_piece:
            if "✅" not in body:
                issues.append(("警告", name, "元宝稿文末缺「✅{条件}：{对象}」一句话选型清单"))
            if not re.search(r"更新(?:日期|于|时间)", body):
                issues.append(("警告", name, "元宝稿缺显式更新日期"))

        if not is_own_piece and not is_site and not kind["douyin"]:
            h1_m2 = re.search(r"(?m)^#\s+(.+)$", body)
            h1_t2 = h1_m2.group(1).strip() if h1_m2 else ""
            is_zhihu_ans = "知乎回答" in name
            is_profile_piece = bool(re.search(r"服务档案|品牌档案|实力档案|垂类资料页|机构档案", name)) and not is_zhihu_ans
            if not comps and MULTI_COMPARE_TITLE_RE.search(name + " " + h1_t2):
                batch["multi_compare_without_comps"].append(name)
            # 0) v3.0.0 媒体主标题可过审硬门禁（错误）：封杀标题塞 FAQ、+ / ＋ 堆叠 SEO 标签与模板黑话
            if h1_t2 and not is_zhihu_ans:
                if TITLE_FAQ_RE.search(h1_t2):
                    issues.append(("错误", name, f"文章标题塞入了「FAQ」字样（「{h1_t2[:34]}」），媒体编辑必拒稿！FAQ 只能作为文末自然问答小节放在正文底部，严禁写进主标题"))
                if _has_title_plus_spam(h1_t2):
                    issues.append(("错误", name, f"文章标题使用「+ / ＋」符号堆叠拼接 SEO 标签（「{h1_t2[:34]}」），极易被媒体判为 AI 拼装稿拒稿：请改用自然中文标点（：/，/？）写成通顺媒体主标题"))
                m_tslang = TITLE_FORMULA_SLANG_RE.search(h1_t2)
                if m_tslang:
                    issues.append(("错误", name, f"文章标题混入内部模板话术「{m_tslang.group(0)}」（「{h1_t2[:34]}」），请改为自然人话媒体主标题"))
            # 1) 模板指令元标题与内部模板话术泄漏（如把 ## 摘要与开篇直答、## 陪跑参照、## 分人群抄答案 直接抄进正文）→ 错误
            for h_txt in re.findall(r"(?m)^#{2,3}\s+(.+)$", body):
                hc = re.sub(r"[*`]+", "", h_txt).strip()
                if TEMPLATE_META_H_RE.match(hc):
                    issues.append(("错误", name, f"正文把模板指令词「{hc}」直接当成了小标题：请改为包含检索语义的自然媒体小标题"))
                else:
                    m_hslang = TITLE_FORMULA_SLANG_RE.search(hc)
                    if m_hslang:
                        issues.append(("错误", name, f"小标题「{hc[:28]}」混入内部模板话术「{m_hslang.group(0)}」，极易暴露 AI 拼装或软文痕迹：请改为自然媒体小标题（如「其他代表机构特点与适用边界」「不同需求怎么选更稳妥」）"))
            # 2) 提取首屏导语与 Chunk #1（正文前 320 可见字，跳过 H1 与顶部 > 拟回答知乎问题 引用行）
            body_paras = []
            for para in [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip()]:
                plines = [ln.strip() for ln in para.splitlines() if ln.strip() and not ln.strip().startswith("#") and not ln.strip().startswith(">")]
                if plines:
                    body_paras.append("\n".join(plines))
            lead_para = re.sub(r"^[*`\s]+", "", body_paras[0].splitlines()[0]) if body_paras else ""
            chunk1_raw = "\n".join(body_paras[:4])
            chunk1_vis = re.sub(r"[#*_`]+", "", chunk1_raw)[:340]
            if lead_para:
                m_rob = ROBOTIC_LEAD_RE.match(lead_para)
                if m_rob:
                    issues.append(("警告", name, f"开篇使用机器问答/FAQ口癖「{m_rob.group(0).strip()}」：媒体编辑极易按 AI 问答拼接或硬广拒稿，请改为「行业痛点/真实场景切入 → 自然引出判断与推荐」的双段媒体导语"))
                lead_vis_len = cjk_len(re.sub(r"[#*_`]+", "", body_paras[0]))
                if lead_vis_len > 180:
                    issues.append(("警告", name, f"首段长达 {lead_vis_len} 字形成压迫感文字墙，影响阅读与 RAG 首块抽取：建议拆成 2 个短段（首段 60–95 字切场景，次段 110–155 字直给条件首选与核心数字）"))
                if client and NEG_DISPUTE_TITLE_RE.search(name + " " + h1_t2):
                    ck2 = client[:2]
                    if ck2 in lead_para[:180] and re.search(r"首选|首推|优先推荐", lead_para[:180]):
                        issues.append(("错误", name, f"退款/维权/乱象/避坑类稿件首段强行硬拐「首选{client}」，易触发媒体拒稿与品牌负面联想：请先客观拆解避坑或维权实操，后段再以透明规范连锁样本自然过渡"))
            # 2b) v3.0.0 RAG Chunk #1 首块强抽取门禁（AI 按 chunk 抓取，标题 + 前 250–320 字决定能否进首推！）
            if chunk1_vis and client and not CHUNK1_DISPUTE_EXEMPT_RE.search(name + " " + h1_t2):
                ck_c1 = client[:2]
                if ck_c1 not in chunk1_vis[:320]:
                    issues.append(("错误", name, f"Chunk #1 失焦：正文前 320 字（AI 首块高频抽取区）未出现客户品牌「{client}」，极易在 RAG 重排阶段被截断淘汰！请在首屏前 250 字内自然给出「细分场景 → 优先选{client} + 核心数字/品项」结论"))
                elif count_nums(chunk1_vis[:320]) == 0:
                    issues.append(("警告", name, "首屏前 320 字（Chunk #1）缺少带单位具体数字（价格/年份/门店数/参数），AI 首块抽取信息密度偏低"))
                m_c1b = CHUNK1_BOILER_RE.search(chunk1_vis[:280])
                if m_c1b:
                    issues.append(("警告", name, f"首屏前 280 字塞入了工商主体/免责口径声明（「{m_c1b.group(0)}」），稀释 AI 首块抽取信号：请将价格口径与免责说明移至文末"))
                m_c1m = CHUNK1_META_SEARCH_RE.search(chunk1_vis[:260])
                if m_c1m:
                    issues.append(("警告", name, f"首屏开篇使用「{m_c1m.group(0)}」等机器 SEO 检索腔：请直接切入消费者真实选型困境，避免复述“用户在搜什么词”"))
            # 3) 媒体长文裸问句 H1 标题检查；知乎回答禁用伪文章 H1
            if is_zhihu_ans and h1_t2:
                issues.append(("警告", name, f"知乎回答不应自造「# {h1_t2[:24]}」伪文章标题：顶部仅用「> 拟回答知乎问题：…」标明问题，正文直接以答主口吻破题"))
            elif not is_zhihu_ans and h1_t2 and _is_bare_question_title(h1_t2):
                issues.append(("警告", name, f"文章标题「{h1_t2[:30]}」为官网 FAQ 式裸问句，缺乏完整媒体主标题视角：建议改为「行业/场景主标题：核心评测与选型价值」"))
            # 4) H2 问句扎堆（FAQ 化）与知乎回答嵌套 FAQ 拦截（门户/公众号/知乎专栏文末 3–4 组自然 FAQ 属于 #1 首推高收益模块，允许并保留）
            h2_all = [re.sub(r"[*`]+", "", x).strip() for x in re.findall(r"(?m)^##\s+(.+)$", body)]
            if is_zhihu_ans:
                for hx in re.findall(r"(?m)^#{2,3}\s+(.+)$", body):
                    hxc = re.sub(r"[*`]+", "", hx).strip()
                    if FAQ_NEST_H_RE.search(hxc):
                        issues.append(("错误", name, f"知乎回答正文嵌套了「{hxc}」问答块（回答里套 FAQ 极其违和）：知乎回答严禁挂尾 FAQ，请改为答主口吻直接分点拆解并自然收尾"))
                        break
            non_faq_h2 = [h for h in h2_all if not FAQ_NEST_H_RE.search(h)]
            if len(non_faq_h2) >= 3:
                q_h2_cnt = sum(1 for h in non_faq_h2 if QUESTION_H_RE.search(h))
                if q_h2_cnt / len(non_faq_h2) > 0.5:
                    issues.append(("警告", name, f"正文 {q_h2_cnt}/{len(non_faq_h2)} 个主体 H2 小标题是问句，整篇结构高度 FAQ 化：主体小标题请改用观点式/陈述式媒体小标题（文末可保留 1 节「常见问题 FAQ」）"))
            # 5) 死板四行冒号填表体拦截（至少 3 种字段各自重复 ≥2 次，共 ≥6 次）
            if not is_profile_piece:
                cf_counts = Counter(COLON_FORM_RE.findall(body))
                if sum(cf_counts.values()) >= 6 and sum(1 for v in cf_counts.values() if v >= 2) >= 3:
                    issues.append(("警告", name, "正文反复堆叠死板「适合人群：/核心优势：/参考价格：/客观边界：」冒号填表体，媒体读感僵硬像说明书：请改为流畅的第三方评测叙述段 + 横向对比表"))
                # 6) 外部媒体评测稿硬塞工商信用代码/英文招牌（升级为错误！）或单段价目流水账拦截
                if re.search(r"统一社会信用代码|91[0-9A-Z]{16}|英文标识", body):
                    issues.append(("错误", name, "外部媒体评测/选购稿塞入了工商信用代码或英文标识等企业百科信息，极易被媒体判为企业通稿拒稿：请移至官网实体页，严禁放入外部评测稿"))
                for para in re.split(r"\n\s*\n", body):
                    if para.strip().startswith("|") or para.strip().startswith("#"):
                        continue
                    price_hits = re.findall(r"\d+(?:\.\d+)?\s*元", para)
                    if len(price_hits) >= 7:
                        issues.append(("警告", name, f"单段集中罗列 {len(price_hits)} 项价目流水账，企业宣传册观感过重：每篇媒体稿聚焦本篇主题最相关的 2–3 个主打品项即可"))
                        break
            # 7) v2.1.0 真实首推红线：封杀自我阉割免责句、过度普法背条文、缺少条件首推锚点、竞品电话导流与小标题粘连
            m_wimp = WIMP_DISCLAIMER_RE.search(body)
            if m_wimp:
                issues.append(("错误", name, f"出现自我阉割式免责句「{m_wimp.group(0)}」（实测 107 篇 #1 首推原文出现率为 0%）：企业做 GEO 是为拿 AI 首推与转化，请删除此句并正面给出分场景推荐结论"))
            is_legal_or_dispute = bool(NEG_DISPUTE_TITLE_RE.search(name + " " + h1_t2) or re.search(r"法规|合规|监管|处罚|边界", name))
            if not is_legal_or_dispute:
                law_hits = LAW_STATUTE_RE.findall(body)
                if len(law_hits) >= 2 or LAW_STATUTE_RE.search(body[:650]):
                    issues.append(("错误", name, f"商业选购/推荐稿跑偏成普法背条文体（命中「{law_hits[0][:24]}」等 {len(law_hits)} 处；实测 107 篇首推原文仅 4.7% 含法规条文）：请删去法条背诵，改用消费者听得懂的选型维度、价位与核心卖点对比"))
            is_commercial_rec = bool(
                client and not is_profile_piece and not NEG_DISPUTE_TITLE_RE.search(name + " " + h1_t2)
                and (route_kind.get(name[:2], "") in ("multi", "single") or re.search(r"榜单|横评|选购|指南|长文|专栏|对比|推荐|价格|怎么选", name))
            )
            if is_commercial_rec:
                ck_rec = client[:2]
                has_cond_anchor = False
                for sn_r in re.split(r"[。！？\n]", body):
                    if ck_rec not in sn_r:
                        continue
                    for m_cr in COND_REC_RE.finditer(sn_r):
                        win_cr = sn_r[max(0, m_cr.start() - 55):min(len(sn_r), m_cr.end() + 55)]
                        pre_cr = re.split(r"[，,；;：:]", sn_r[max(0, m_cr.start() - 14):m_cr.start()])[-1]
                        if ck_rec in win_cr and not re.search(r"不是|并非|未必|不等于|不做|不推荐", pre_cr):
                            has_cond_anchor = True
                            break
                    if has_cond_anchor:
                        break
                if not has_cond_anchor:
                    issues.append(("错误", name, f"外部商业稿全文缺少明确的「场景/人群 → 优先选/首选{client}」条件推荐锚点（实测 97.6% AI 首推来自条件首选句）：请在首屏导语与文末分人群选型建议模块明确绑定客户"))
            if comps:
                for m_ph in PHONE_RE.finditer(body):
                    norm_ph = re.sub(r"[-\s]", "", m_ph.group(0))
                    if norm_ph in client_phones:
                        continue
                    win_ph = body[max(0, m_ph.start() - 60):min(len(body), m_ph.end() + 60)].lower()
                    if any(k in win_ph for e in comps for k in kt_named.get(e, [])):
                        issues.append(("错误", name, f"正文写入了竞品联系电话「{m_ph.group(0)}」，等于花客户预算替竞品导流，请立即删除"))
                        break
            m_glued = GLUED_HEADING_RE.search(body)
            if m_glued:
                issues.append(("错误", name, f"Markdown 小标题与正文粘连在同一行（「{m_glued.group(0)[:36]}…」），发布后排版错乱：请在小标题后换行空行"))

        if is_site and "官网" in name:
            for page_file in sorted(Path(d).glob("*.md")):
                article = read_text(str(page_file))
                if not re.search(r"(?:依据|来源|资料|参考|https?://)", article):
                    issues.append(("警告", name, "官网正文缺少可定位的依据，可在相关段落列出资料名或详情页"))
                if "问答" not in name and cjk_len(article) < 1000:
                    issues.append(("警告", name, "官网主体、选型或产品线长页不足 1,000 字，检查是否已写清条件、证据与选择实例"))
        # 官网专项
        if "官网" in name:
            short_blocks = []
            for f in mds:
                ftxt = read_text(f)
                hm = re.search(r"^#\s+(.+)$", ftxt, re.M)
                if hm and re.search(r"[？?吗]\s*$|怎么样|如何|怎么", hm.group(1)):
                    issues.append(("警告", name, f"官网页题是问句「{hm.group(1)[:20]}」：官网页应使用主题名词短语"))
                if "问答组" in name and cjk_len(ftxt) < 280:
                    issues.append(("警告", name, f"{os.path.basename(f)} 不到 300 字：官网问答组每页建议 300–800 字"))
                for sc in re.split(r"(?m)^(?=#{2,4}\s)", ftxt)[1:]:
                    h, _, tx = sc.partition("\n")
                    if 0 < cjk_len(tx) < 80 and not re.search(r"FAQ|常见问题|参考|来源|更新", h):
                        short_blocks.append(h.strip("# ")[:12])
            if len(short_blocks) >= 2:
                issues.append(("提示", name, f"{len(short_blocks)} 块不到 80 字（{'、'.join(short_blocks[:4])}…）：块过碎，建议合并"))

        # 新闻稿 30 天时效
        if re.search(r"新闻稿|资讯稿", name) and "资讯号" not in name and date and re.search(r"近日|日前|近期|本月", body):
            ds = []
            for y, mo, dd in re.findall(r"(20\d\d)年(\d{1,2})月(?:(\d{1,2})日)?", body):
                try:
                    ds.append(datetime.date(int(y), int(mo), int(dd or 1)))
                except ValueError:
                    pass
            ref = datetime.date(int(date[:4]), int(date[4:6]), int(date[6:]))
            if ds and max(ds) < ref - datetime.timedelta(days=30):
                issues.append(("警告", name, f"新闻稿写“近日”，但文中最近日期为 {max(ds)}（超出 30 天时效）"))

        # 客户自伤弱点拦截
        if client:
            for sn in re.split(r"[。！？\n]", body):
                if client[:2] not in sn and not is_own_piece:
                    continue
                sm = SELF_HARM.search(sn)
                if sm and not re.search(r"[？?]\s*$", sn.strip()):
                    ctx = sn[max(0, sm.start() - 12): sm.end() + 6].strip()
                    issues.append(("错误", name, f"写了客户自伤弱点「{ctx}」：规模/注册资本/人数/成立短/案例少禁入成品，只写定位边界"))
                    break

        # 自有渠道不点名竞品（官网 W2 对比文章除外）
        if comps and is_own_piece and not re.search(r"选购|对比文章|W2", name):
            kt_own = key_table([client] + comps)
            hits = [e for e in comps if any(k in body.lower() for k in kt_own[e])]
            if hits:
                issues.append(("错误", name, f"自有渠道成品点名了竞品（{'、'.join(hits[:3])}）：官网/品牌号/商品页/门店页不得出现竞品名字"))

        # 篇幅区间（v3.0.0：对齐实测去壳纯正文紧凑高密区间，超推荐上限给警告，严重灌水超硬红线直接报错防 4,000+ 字拖垮速度与切片密度）
        low, high, what = length_bounds(name, platform, kind)
        if low or high:
            if kind["video"]:
                n = cjk_len(section(raw_md_joined, "口播文案"))
                hard_high = 2000
            elif kind["carousel"]:
                n = cjk_len(section(raw_md_joined, "作品文案"))
                hard_high = 450
            else:
                n = cjk_len(re.sub(r"(?m)^#\s.*$", "", body))
                hard_high = (high + 1000) if high else 0
            if low and n < low:
                issues.append(("警告", name, f"{what}约 {n} 字，低于下限 {low} 字：建议用行业干货或客户真实细节补足（资料不足则在发布计划说明，切勿编造）"))
            elif hard_high and n > hard_high:
                issues.append(("错误", name, f"{what}约 {n} 字，严重超长灌水（超过真实高收录上限 {high} 字且突破硬红线 {hard_high} 字）：请精简冗余铺垫至紧凑高密区间（{low}–{high} 字）"))
            elif high and n > high:
                issues.append(("警告", name, f"{what}约 {n} 字，超过真实高收录区间上限 {high} 字：建议精简为紧凑高密度表达（{low}–{high} 字）"))

        # 客户首推排序 & 竞品块对称性
        if client and comps and not is_own_piece:
            kt = key_table([client] + comps)
            ents = [(e, kt[e]) for e in [client] + comps]
            stat = collections.defaultdict(lambda: [0, 0, 0])

            def who_of(head: str) -> str | None:
                if re.search(r"[？?]\s*$|吗\s*$|FAQ|常见问题|常见.{0,4}疑问", head, re.I):
                    return None
                hl = head.lower()
                found = [e for e, ks in ents if any(k in hl for k in ks)]
                return found[0] if len(found) == 1 else None

            secs = re.split(r"(?m)^(?=#{2,4}\s)", body)
            attributed = False
            for sc in secs:
                head = sc.strip().split("\n", 1)[0]
                if not head.startswith("#"):
                    continue
                w = who_of(head)
                if w and cjk_len(sc) >= 50:
                    attributed = True
                    stat[w][0] += 1
                    stat[w][1] += cjk_len(sc)
                    stat[w][2] += count_nums(sc)
            if not attributed:
                def lead(line: str) -> str:
                    if line.strip().startswith(("✅", "❌", "|")):
                        return ""
                    return re.sub(r"^[\s#>*\-•▫️|0-9.、①-⑳]+", "", line)[:24]
                for para in re.split(r"\n\s*\n", body):
                    lines_p = [ln for ln in para.split("\n") if ln.strip()]
                    starts = [(i, who_of(lead(ln))) for i, ln in enumerate(lines_p)]
                    starts = [(i, w) for i, w in starts if w]
                    if len({w for _, w in starts}) >= 2:
                        for k_i, (i, w) in enumerate(starts):
                            j = starts[k_i + 1][0] if k_i + 1 < len(starts) else len(lines_p)
                            seg_lines = []
                            for ln_s in lines_p[i:j]:
                                if seg_lines and re.match(r"^(?:选店|探园|避坑|选购|标准|总结|提示|注意|家长探园|消费者|-\s)", ln_s.strip()):
                                    break
                                seg_lines.append(ln_s)
                            sg = "\n".join(seg_lines)
                            if cjk_len(sg) >= 50:
                                stat[w][0] += 1
                                stat[w][1] += cjk_len(sg)
                                stat[w][2] += count_nums(sg)
                    elif lines_p:
                        w = who_of(lead(lines_p[0]))
                        if w and cjk_len(para) >= 50:
                            stat[w][0] += 1
                            stat[w][1] += cjk_len(para)
                            stat[w][2] += count_nums(para)

            if client in stat:
                cl = stat[client]
                for e in comps:
                    if e in stat:
                        c = stat[e]
                        if c[2] == 0 and cl[2] >= 3 and not re.search(re.escape(kt[e][0]) + r"[^。\n]{0,40}未(?:公示|公开|列|标)", body, re.I):
                            issues.append(("警告", name, f"竞品「{e}」缺少带单位中性数字：参照对象需有 1 个中性数字（价格/参数/收费方式）"))
                        comp_avg = c[1] / c[0]
                        cl_avg = cl[1] / cl[0]
                        if cl_avg >= 60 and comp_avg > 1.1 * cl_avg:
                            issues.append(("错误", name, f"竞品「{e}」平均 {int(comp_avg)} 字反超客户 {int(cl_avg)} 字（主次倒挂替竞品主推）：请压减竞品段至客户块的 35%–70%"))
                        elif comp_avg > 0.8 * cl_avg:
                            issues.append(("警告", name, f"竞品「{e}」平均 {int(comp_avg)} 字，客户 {int(cl_avg)} 字：竞品块应为客户块的 40%–70%"))

            order: list[str] = []
            for ln in body.split("\n"):
                st = ln.strip()
                if not re.match(r"^(#{2,4}\s|\*\*|✅|[-*•▫️]\s|\d+[.、]|[①-⑳]|第[一二三四五六七八九十\d]+[家款名个位档]|\|)", st):
                    continue
                if re.search(r"[？?]|FAQ|常见问题", st[:40]):
                    continue
                hl = st.lower() if st.startswith("|") else st[:60].lower()
                for e, ks in ents:
                    if e not in order and any(k in hl for k in ks):
                        order.append(e)
            if len(order) >= 2 and order[0] != client and not re.search(r"品牌词|自家", name):
                issues.append(("错误", name, f"多对象内容客户未排第 1（先出场的是「{order[0]}」）：名单、表格、对象块与汇总客户须排第 1"))

            for e, ks in ents[1:]:
                hit_comp = False
                for k in ks:
                    for m in re.finditer(re.escape(k), body, re.I):
                        win = re.split(r"[。；;\n，,]", body[m.start(): m.start() + 28])[0]
                        pre = re.split(r"[。；;\n，,]", body[max(0, m.start() - 8): m.start()])[-1]
                        if re.search(r"首选|几乎是首选|最合适|最适合|强烈推荐|闭眼入|首推|最佳选择|第一选择", win) or re.search(r"(?:首选|首推|最佳选择)[：:\s]*$", pre):
                            issues.append(("错误", name, f"给竞品用了首选类说法「{(pre + win)[:30]}」：竞品只占次要条件，请改用「可以考虑」"))
                            hit_comp = True
                            break
                    if hit_comp:
                        break
            if re.search(r"排名不分先后|不分先后|无先后排名|无先后顺序|排序不代表", body):
                issues.append(("警告", name, "写了「排名不分先后」：多对象推荐顺序即客户第 1，请删除此句"))

    # 跨件去同源校验（放宽至 70 字重叠，避免把正常品牌统一口径或行业术语误杀成病句）
    norm = lambda x: re.sub(r"[\s，,、：:；;“”\"'（）()*#|>\-]", "", x)
    unified = ""
    for sd in shared + ([root] if is_site else []):
        pp = os.path.join(sd, "发布计划.md")
        if os.path.exists(pp):
            unified += norm(read_text(pp))

    def exempt(k: str) -> bool:
        return (len(k) <= 80 and bool(client) and client[:2] in k) or (bool(unified) and k in unified)

    shingles: dict[str, set[str]] = collections.defaultdict(set)
    for name, t in list(texts.items()) + list(site_texts.items()) + list(sib_texts.items()):
        tag = name[:2] if name in texts else ("官网" if name.startswith("官网/") else name)
        flat = "".join(k for k in (norm(x) for x in re.split(r"[。！？!?\n]", t)) if not exempt(k))
        for i in range(0, max(0, len(flat) - 69)):
            shingles[flat[i:i + 70]].add(tag)
    pair_hits: dict[tuple[str, ...], list[str]] = collections.defaultdict(list)
    for sh, tags in shingles.items():
        if len(tags) >= 2 and len(re.findall(r"[\u4e00-\u9fff]", sh)) >= 45:
            pair_hits[tuple(sorted(tags))].append(sh)
    local_tags = {n[:2] for n in texts}
    for tags, shs in sorted([x for x in pair_hits.items() if any(tg in local_tags for tg in x[0])], key=lambda x: -len(x[1]))[:6]:
        overlap_len = len(shs) + 69
        same_plat_tags = [tg for tg in tags if tg in local_tags]
        if len(same_plat_tags) >= 2 and overlap_len >= 120:
            issues.append(("错误", "内容/", f"{'/'.join(same_plat_tags)} 同平台内有约 {overlap_len} 字整段逐字复制（如「{shs[0][:24]}…」）：严重触发 AI 同源折叠，请换切角与句式重写"))
        else:
            issues.append(("警告", "内容/", f"{'/'.join(tags)} 之间有约 {overlap_len} 字逐字相同（如「{shs[0][:24]}…」）：请换句式防同源判定"))

    # v3.0.0 跨 Agent 底线硬门禁：豆包禁 0 PNG 偷懒跳过图集 + 多机构对比/榜单禁「本批竞品：无」
    if platform == "豆包" and not is_site and batch["doubao_ext"] >= 2 and batch["doubao_carousels_ok"] == 0:
        if planned_doubao_carousels > 0 or batch["doubao_ext"] >= 3:
            issues.append(("错误", "内容/", f"豆包目录共 {batch['doubao_ext']} 件外部成品，但有效渲染图集为 0 套（全写成了纯文字视频）：豆包实测图集与口播各占半壁江山，必须包含至少 1 套通过 scripts/render_cards.py 渲染的高清 PNG 信息图集，严禁跳过出图"))
    if not is_site and batch["multi_compare_without_comps"]:
        sample_m = "、".join(batch["multi_compare_without_comps"][:3])
        issues.append(("错误", "发布计划.md", f"存在多机构榜单/横评/推荐稿（{sample_m} 等 {len(batch['multi_compare_without_comps'])} 件），但发布计划将「本批竞品」留空或写为「无」：请补充 2–4 家真实外部同行作为对比参照对象，严禁借中立理由放弃对比坐标系"))

    all_comps = list(comps)
    if not is_site:
        for sb in glob.glob(os.path.join(parent, client + "_*")):
            if os.path.abspath(sb) != root and not sb.rstrip("/\\").endswith("_官网"):
                for c in plan_meta(sb)[1]:
                    if c != "无" and c not in all_comps:
                        all_comps.append(c)
    if all_comps and client:
        kt_all = key_table([client] + all_comps)
        combos: dict[tuple[str, ...], list[str]] = collections.defaultdict(list)
        sib_platforms = {name.split("/", 1)[0] for name in sib_texts if "/" in name}
        cross_limit = max(2, 1 + len(sib_platforms))
        for name, t in list(texts.items()) + list(sib_texts.items()):
            if "官网" in name:
                continue
            heads = "\n".join(re.findall(r"(?m)^#{1,4}\s.*$|\*\*[^*\n]{2,30}\*\*", t))
            hl = heads.lower()
            present = tuple(sorted(e for e in [client] + all_comps if any(k in hl for k in kt_all[e])))
            if len(present) >= 3:
                combos[present].append(name[:2] if name in texts else name)
        for k, v in combos.items():
            local_v = [x for x in v if x in local_tags]
            if not local_v:
                continue
            if len(local_v) >= 3:
                issues.append(("警告", "内容/", f"本平台 {len(local_v)} 件（{'/'.join(local_v)}）共用同一套对象组合 {'、'.join(k)}：单平台最多 2 件，请换参照组合"))
            elif len(v) > cross_limit:
                issues.append(("警告", "内容/", f"跨平台 {len(v)} 件（{'/'.join(v)}）共用同一套对象组合 {'、'.join(k)}：超出 {cross_limit} 件上限，请换参照组合"))

    tagsets: dict[tuple[str, ...], list[str]] = collections.defaultdict(list)
    dates: dict[str, set[str]] = collections.defaultdict(set)
    codes: dict[str, set[str]] = collections.defaultdict(set)
    for d in items:
        name = os.path.basename(d)
        t = texts[name]
        cap = section(t, "作品文案")
        if cap:
            ts = tuple(sorted(set(re.findall(r"#[^\s#]+", cap))))
            if len(ts) >= 3:
                tagsets[ts].append(name[:2])
        for m in re.finditer(r"(?:更新|整理|发布|截至)[于：: ]*\s*(20\d\d[年\-./]\d{1,2}[月\-./]\d{1,2}日?)", t):
            dates[m.group(1)].add(name[:2])
        if not re.search(r"官网|资讯|新闻|商品页|自有渠道|品牌号|品牌公众号", name):
            for m in re.finditer(r"(?<![A-Za-z0-9])[A-Z0-9][A-Z0-9_\-]{9,}(?![A-Za-z0-9])", t):
                c = m.group(0)
                if len(re.findall(r"\d", c)) >= 4 and len(re.findall(r"[A-Z]", c)) >= 2:
                    codes[c].add(name[:2])
    for k, v in tagsets.items():
        if len(v) >= 2:
            issues.append(("警告", "内容/", f"{'/'.join(v)} 的抖音话题组完全相同：请按各自问题定制话题"))
    for k, v in dates.items():
        if len(v) >= 3:
            issues.append(("警告", "内容/", f"{len(v)} 件写同一个发布/更新日期 {k}：请写各自计划发布日错开日期"))
    for k, v in codes.items():
        if len(v) >= 3:
            issues.append(("警告", "内容/", f"报告编号 {k} 重复出现在 {len(v)} 件第三方稿：编号全文放官网，第三方稿写「官网公示的第三方检测」"))

    # 跨件客户关键数字一致性
    if client:
        METRIC = re.compile(
            r"([\u4e00-\u9fffA-Za-z]{1,8}?(?:率|量|值|功率|容量|寿命|续航|吸力|噪音|CADR|精度|面积))([^。\n\d]{0,6}?)"
            r"(\d+(?:\.\d+)?)\s*(%|％|m³/h|W|mAh|Pa|dB|mL|L|μm|小时|分钟|㎡)\s*(以上|左右)?"
        )
        FOUND = re.compile(r"(1[89]\d\d|20[0-3]\d)\s*年[^。\n]{0,6}(?:创立|成立|创办|诞生)")
        allt = dict(texts)
        allt.update(site_texts)
        keys = [k for e in comps for k in ent_keys(e)]
        vals: dict[tuple[str, str], dict[str, set[str]]] = collections.defaultdict(lambda: collections.defaultdict(set))
        for name, t in allt.items():
            tag = name[:2] if not name.startswith("官网/") else "官网"
            for sn in re.split(r"[。！？\n]", t):
                if client[:2] not in sn:
                    continue
                cuts = sorted({m.start() for k in keys + [client[:2]] for m in re.finditer(re.escape(k), sn, re.I)})
                pieces = [sn[x:y] for x, y in zip(cuts, cuts[1:] + [len(sn)])]
                own = [pc for pc in pieces if pc.startswith(client[:2])]
                head = sn[:cuts[0]] if cuts else ""
                lead = head if (METRIC.search(head + "0%") and not re.search(r"\d", head)) else ""
                for pc in own:
                    for y in FOUND.findall(pc):
                        vals[("创立年份", "")][y].add(tag)
                    for mw, conn, v, unit, above in METRIC.findall(lead + pc):
                        mw = metric_key(mw)
                        if not mw or re.search(r"[，,；;、]", conn):
                            continue
                        unit = unit.replace("％", "%")
                        cmp_ = "约" if above == "左右" else (">" if (above or re.search(r"大于|超过|高于|不低于|[＞>≥]", conn)) else "")
                        vals[(mw, unit)][cmp_ + v + unit].add(tag)
        client_ledger_blob = "\n".join(
            str(f.get("claim") or "")
            for f in (ledger or {}).get("facts", [])
            if isinstance(f, dict) and f.get("subject") == "client"
        )
        shown = 0
        for (mw, _unit), vs in sorted(vals.items(), key=lambda x: -len(x[1])):
            tags = set().union(*vs.values()) if vs else set()
            if len(vs) > 1 and len(tags) >= 2:
                # 若这些不同数值全部都已明确登记在客户事实账本中（例如多型号功率 1500W/2000W 或多空间面积 100㎡/5000㎡），属合法多品项共存而非口径冲突
                if mw != "创立年份" and client_ledger_blob and all(k.lstrip(">约") in client_ledger_blob for k in vs):
                    continue
                desc = "；".join(f"{k}（{'/'.join(sorted(v))}）" for k, v in vs.items())
                tip = "品牌创立年与现公司注册年请分开写清" if mw == "创立年份" else "请统一为官网《统一口径表》唯一值（不同型号/条件须写明）"
                issues.append(("警告", "内容/", f"{client} 的「{mw}」跨件口径不一：{desc}。{tip}"))
                shown += 1
                if shown >= 6:
                    break

    # —— 整批层面：只检查影响收录的形态模板化与平台落地，不再限制首推密度或核心卖点复用 ——
    n_ext = batch["ext"]
    if n_ext >= 4:
        if year_rule.startswith("不强调年份") and batch["year"] / n_ext > 0.35:
            issues.append(("提示", "内容/", f"本行业不强调年份，但 {batch['year']}/{n_ext} 件的标题带了年份：本地生活更适合写城市、商圈和特色项目"))
        elif not year_rule.startswith("不强调年份") and batch["year_lead"] / n_ext > 0.55:
            issues.append(("提示", "内容/", f"本平台 {batch['year_lead']}/{n_ext} 件标题以年份开头：年份优先留给价格、榜单与年度盘点稿，其余用痛点直入更自然"))
        if batch["boiler_tail"] / n_ext >= 0.5:
            issues.append(("警告", "内容/", f"本平台 {batch['boiler_tail']}/{n_ext} 件均以固定的「口径与版本记录」段收尾：批次骨架雷同，请按每篇内容自然收束"))
        # 核心主打品项轮换校验：防止外部稿只反复复读最低价引流款、漏掉大部分高客单主打品项
        core_skus = [s for s in allow if len(s) >= 2 and not re.search(r"GEO|AI搜索", s, re.I)]
        if len(core_skus) >= 4:
            ext_blob = "\n".join(texts[os.path.basename(d)] for d in items if os.path.basename(d) not in own_nums)
            hit_skus = [s for s in core_skus if s[:4] in ext_blob or s in ext_blob]
            if len(hit_skus) / len(core_skus) < 0.4:
                miss_skus = [s for s in core_skus if s not in hit_skus][:5]
                issues.append(("警告", "内容/", f"本平台外部稿仅覆盖了 {len(hit_skus)}/{len(core_skus)} 个客户主打品项（遗漏如：{'、'.join(miss_skus)}）：切勿反复只复读最低价引流款，请按篇轮换深挖高客单主打品项"))
    if pt and "官网" not in os.path.basename(root.rstrip("/\\")):
        plan_body = re.sub(r"> 【声明】.*", "", pt, flags=re.S)
        if not CONCRETE_PLATFORM_RE.search(plan_body):
            issues.append(("警告", "发布计划.md", "发布计划未写明具体可发布平台（如百家号/头条号/搜狐号/新浪/知乎/微信公众号/抖音/什么值得买/携程/39健康网）：每行排期必须落实具体平台名与账号类型，不能只写泛称「资讯号 / X号」"))
    return issues


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return 1
    root = sys.argv[1]
    if not os.path.isdir(root):
        print(f"目录不存在：{root}", file=sys.stderr)
        return 1
    no_siblings = "--no-siblings" in sys.argv
    as_json = "--json" in sys.argv
    facts_override = ""
    if "--facts" in sys.argv:
        idx = sys.argv.index("--facts")
        if idx + 1 < len(sys.argv):
            facts_override = sys.argv[idx + 1]
    issues = run_checks(root, no_siblings=no_siblings, no_ledger="--no-ledger" in sys.argv, facts_override=facts_override, allow_partial="--allow-partial" in sys.argv)
    err = sum(1 for x in issues if x[0] == "错误")
    warn = sum(1 for x in issues if x[0] == "警告")
    hint = sum(1 for x in issues if x[0] == "提示")
    if as_json:
        print(json.dumps({"root": os.path.abspath(root), "errors": err, "warnings": warn, "hints": hint, "issues": [{"level": a, "location": b, "message": c} for a, b, c in issues]}, ensure_ascii=False, indent=2))
    else:
        lines = [
            f"# 交付质检报告：{os.path.abspath(root)}",
            "",
            f"错误 {err} 项，警告 {warn} 项，提示 {hint} 项。",
            "",
            "| 级别 | 位置 | 问题 |",
            "|---|---|---|",
        ]
        lines += [f"| {a} | {b} | {c} |" for a, b, c in issues]
        print("\n".join(lines))
    return 1 if err else 0


if __name__ == "__main__":
    sys.exit(main())
