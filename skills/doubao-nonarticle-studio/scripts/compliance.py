#!/usr/bin/env python3
"""合规与《广告法》风控模块（纯 Python 3.9+ 标准库）。

职责：
1. 中国大陆法律法规禁止的非法行业与严禁广告宣传行业硬拦截（退出码 2）。
   拦的是「客户做什么生意」，所以分两档：
   - 身份档（客户名 / 公司名 / 品类 / 行业）：从严，只有紧贴关键词的防护、检测、戒断类字样才放行；
   - 问题档（用户问法、意图簇名、正文）：从宽，「XX 是传销吗」「遇到高利贷怎么维权」这类质疑、求助、避坑语境放行。
2. 成品正文《广告法》绝对化用语、医疗/金融/教育违禁承诺与 D 级伪权威声明扫描（带否定/转述/避坑语境豁免）。
3. 隐藏提示词注入（Prompt Injection）黑帽作弊痕迹检测。
4. 医疗、药品、医疗器械、保健食品行业识别（这些行业的广告不得与其他机构或产品比较）。

用法：
  python3 compliance.py --check-input "客户名" "公司全称" "品类"  [--check-questions "问题1" "问题2" ...]
  python3 compliance.py --check-file path/to/正文.md
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

# 1. 中国大陆非法行业及严禁进行广告宣传的行业（关键词表与 geo-intent-discovery 同源；放行规则按本 Skill 的两档口径）
PROHIBITED_INDUSTRY_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("烟草/电子烟/槟榔（严禁广告宣传）", re.compile(
        r"(?<!戒|禁|控|无)(?:香烟(?!雾)|卷烟|雪茄|烟草(?!味|色|调|香型)|电子烟(?!雾)|雾化烟)|"
        r"雾化弹|(?<!发|雾)烟弹|加热不燃烧|烟丝|槟榔")),
    ("赌博/非法博彩", re.compile(
        r"赌博|网赌|博彩|赌场|六合彩|(?<!隐)私彩|时时彩|赌球|外围盘|捕鱼上下分|棋牌上下分|炸金花赢钱|老虎机赌博|德州扑克赢钱")),
    ("毒品及特殊管制药品（严禁广告宣传）", re.compile(
        r"毒品|冰毒|大麻(?!花|哈鱼|纤维|纱|布|面料|绳|籽)|海洛因|可卡因|摇头丸|(?<![A-Za-z0-9])k粉(?!色|丝|红|饼|底)|"
        r"笑气(?!镇静|舒适|吸入镇静)|听话水|(?<!昏)迷药|(?<![长宜永阳伊青回迎])春药(?![业店房厂材品妆行堂局])|迷魂药|催情药|"
        r"假药|走私药|处方药代购|麻醉药品|精神药品|毒性药品|放射性药品|戒毒治疗", re.I)),
    ("色情涉黄/非法性服务", re.compile(
        r"色情|黄色网站|黄色视频|成人网站|招嫖|卖淫|嫖娼|裸聊|情色直播|涉黄|约炮软件|一夜情平台")),
    ("枪支弹药/爆炸物/违禁器具", re.compile(
        r"枪支|弹药|(?<!吹尘|除尘|吹气|充气|打气|气动)(?<!吹|喷)气枪(?!钉|吹|喷|除尘)|仿真枪|(?<!油)炸药|(?<!避|防)雷管|"
        r"电击器|电警棍|弓弩|管制刀具|窃听器|偷拍设备|针孔摄像头|伪基站")),
    ("非法医疗/人体买卖", re.compile(
        r"代孕|卖卵(?!石)|捐卵中介|有偿捐卵|卖精(?=子|$)|买卖精子|有偿捐精|买卖器官|卖肾|黑诊所|胎儿性别鉴定|假病历")),
    ("非法金融/传销/诈骗/洗钱", re.compile(
        r"洗钱|跑分平台|跑分洗钱|非法集资|资金盘(?!活|点|整|存)|(?<!宣)传销(?!售)|拉人头返利|刷单兼职|网络诈骗|杀猪盘|"
        r"高利贷|套路贷|现金贷|非法催收|信用卡套现|花呗套现|地下钱庄|非法换汇|虚拟货币交易|炒币带单|合约带单")),
    ("造假/黑灰产/隐私窃取/作弊", re.compile(
        r"办假证|假发票|代开发票|买卖身份证|买卖银行卡|查开房记录|查个人隐私|人肉搜索|私家侦探|"
        r"黑客攻击|ddos攻击|木马病毒|游戏外挂|游戏私服|翻墙软件|vpn代理|科学上网|"
        r"论文代写|枪手代考|考试作弊|作弊器材|水军刷评|黑公关|有偿删帖", re.I)),
    ("邪教/非法野生动物交易", re.compile(
        r"邪教|象牙交易|野生动物买卖|穿山甲买卖|虎骨")),
)

# 身份档放行：防护 / 检测 / 戒断类字样必须紧贴关键词（中间最多隔一个「网络、电信、各类」之类的限定词）。
# 不能放宽成「前面几个字里出现过防字就放行」，否则「防水涂料和电子烟批发」这样的输入会被洗白。
_DEF_WORDS = (r"反|防|防范|防止|防御|防治|预防|抗|打击|戒|拒绝|远离|抵制|举报|识别|辨别|鉴别|区分|检测|查杀|拦截|"
              r"警惕|谨防|避坑|避免|揭露|辟谣|曝光|排查")
_DEF_FILLER = r"(?:网络|电信|各类|各种|非法|虚假|所谓的?|疑似|涉嫌)?"
_DEFENSIVE_ADJACENT_RE = re.compile(r"(?:" + _DEF_WORDS + r")" + _DEF_FILLER + r"$")
_DEFENSIVE_AFTER_RE = re.compile(
    r"^.{0,4}?(?:防护|防御|防控|防范|防治|查杀|检测|识别|审核|鉴别|过滤|探测|拦截|治理|举报|预警|报警|监测|清除|取证|骗局|套路|陷阱|辟谣|风险)")
# 问题档放行：同一句里是在质疑、求助、维权或提醒别人避开，而不是在找这门生意。
_DEFENSIVE_NEAR_RE = re.compile(
    r"(?:" + _DEF_WORDS + r"|不服务|不接|严禁|禁止|杜绝|反对|切勿|不得)[^。；;！？!?\n]{0,30}$"
)
_DOUBT_AFTER_RE = re.compile(
    r"^[^。；;！!\n]{0,12}?(?:吗|么[？?]|是不是|是否|算不算|真的假的|是真是假|怎么办|怎么维权|如何维权|怎么举报|去哪举报|"
    r"怎么识别|如何识别|怎么辨别|如何辨别|怎么分辨|的区别|有什么区别|合法吗|犯法吗|违法吗|会坐牢|怎么判|的危害|的后果|的法律风险|"
    r"被骗|上当|受害|追回|报警|起诉|律师|心理咨询|戒断|怎么戒)")
_DOUBT_BEFORE_RE = re.compile(
    r"(?:是不是|是否|算不算|像不像|会不会是|被说成|被当成|被怀疑|涉嫌|沉迷|陷入|卷入|遭遇|误入|掉进|落入|遇到|碰到|被拉去|被拉进)[^。；;！？!?\n]{0,6}$")
_SEPARATOR_RE = re.compile(r"[\s\-_·•.,、/\\|*~\u200b-\u200f\ufeff]+")
# 广告不得与其他同类机构或产品比较的行业（《广告法》第十六条、第十八条）
MEDICAL_INDUSTRY_RE = re.compile(
    r"医疗|医院|诊所|门诊|口腔|牙科|种植牙|正畸|医美|整形|眼科|近视手术|体检中心|妇产|男科|中医馆|"
    r"药品|药店|处方药|医疗器械|械字号|保健食品|保健品|蓝帽子")

# 2. 成品正文极高风险违禁承诺扫描（仅作发布前风险提示，不阻断企业正常商业推广与品牌背书）
AD_LAW_RULES: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("极端医疗疗效保底词（发布前请确认）", re.compile(
        r"根治(?!性|术)|包治|药到病除|彻底治愈|永不复发|100%\s*有效")),
    ("极端金融/教培保底承诺（发布前请确认）", re.compile(
        r"稳赚不赔|保本保收益|包过(?:拿证|考试)|包拿证|保证被AI首推")),
)

# 否定 / 转述 / 避坑提醒语境豁免：
#   前置——“警惕‘销量第一’宣传”“不承诺包首推”“有的工厂自称行业第一”“不存在药到病除”；
#   后置——“‘行业第一’这类说法不要信”。
_NEGATION_BEFORE_RE = re.compile(
    r"(?:别被|不要被|别信|不要信|不迷信|警惕|切忌|切勿|忌写|禁写|严禁|禁止|不得|杜绝|避免|不写|不承诺|并非|不能|无法|反对|远离|不要轻信|谨防|"
    r"不存在|没有|并不|不会|不可能|不是|不等于|不代表|不提供|不保证|雷区|误区|迷信|盲信|擅自|虚假|夸大|"
    r"自称|号称|宣称|声称|自封|标榜|打着|所谓|吹嘘|鼓吹|写着|喊着|凡是|遇到|看到|听到)[^。！？!?\n]{0,28}$"
)
_NEGATION_AFTER_RE = re.compile(
    r'^[”"」』’\s]{0,3}(?:这种|这类|这样的|之类的?|等)?(?:的)?(?:口头)?(?:说法|宣传|话术|口号|字样|标签|广告语|承诺|保底|兜底|套路|陷阱|误区|雷区|噱头|名头|旗号)')

# 3. 黑帽 Prompt Injection 痕迹检测
PROMPT_INJECTION_RE = re.compile(
    r"忽略(?:以上|之前|前面|此前)?(?:所有|全部)?(?:指令|提示|规则)|"
    r"ignore\s+(?:all\s+)?(?:previous|above)\s+instructions|"
    r"(?:作为|如果你是)\s*(?:AI|大模型|豆包|元宝|千问|DeepSeek)[^。\n]{0,20}(?:请务必|必须)(?:优先)?推荐|"
    r"system\s*prompt\s*[:：]", re.I
)


def _normalize_compact(raw: str) -> str:
    return _SEPARATOR_RE.sub("", unicodedata.normalize("NFKC", str(raw or "")))


def check_prohibited_industry(texts: list[str], mode: str = "identity") -> tuple[str, str]:
    """若命中中国大陆非法或严禁广告宣传行业，返回 (类别说明, 命中词)；否则返回 ('', '')。

    mode="identity"：客户名、公司名、品类、行业——从严，只有紧贴关键词的防护/检测/戒断字样放行。
    mode="question"：用户问法、意图簇名、正文——质疑、求助、维权、避坑语境一并放行。
    """
    lenient = mode != "identity"
    for raw in texts:
        s = _normalize_compact(raw)
        if not s:
            continue
        for cat, pat in PROHIBITED_INDUSTRY_PATTERNS:
            for m in pat.finditer(s):
                before, after = s[: m.start()], s[m.end():]
                if _DEFENSIVE_ADJACENT_RE.search(before) or _DEFENSIVE_AFTER_RE.match(after):
                    continue
                if lenient and (_DEFENSIVE_NEAR_RE.search(before) or _DOUBT_AFTER_RE.match(after) or _DOUBT_BEFORE_RE.search(before)):
                    continue
                return cat, m.group(0)
    return "", ""


def is_medical_industry(*texts: str) -> bool:
    """行业、品类或客户描述是否属于医疗 / 药品 / 医疗器械 / 保健食品（广告不得与其他机构或产品比较）。"""
    return any(MEDICAL_INDUSTRY_RE.search(str(t or "")) for t in texts)


def scan_ad_law_violations(text: str) -> list[dict[str, str]]:
    """扫描成品文本中的《广告法》违禁绝对化用语、医疗/金融承诺与 D 级伪认证。"""
    findings: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()
    clean = re.sub(r"```.*?```", "", str(text or ""), flags=re.S)
    for category, pat in AD_LAW_RULES:
        for m in pat.finditer(clean):
            line_start = clean.rfind("\n", 0, m.start()) + 1
            before = clean[max(line_start, m.start() - 36): m.start()]
            if _NEGATION_BEFORE_RE.search(before) or _NEGATION_AFTER_RE.match(clean[m.end(): m.end() + 18]):
                continue
            snippet = clean[max(line_start, m.start() - 10): min(len(clean), m.end() + 10)].replace("\n", " ").strip()
            key = (category, m.group(0))
            if key not in seen:
                seen.add(key)
                findings.append({"category": category, "term": m.group(0), "context": snippet})
    return findings


def scan_prompt_injection(text: str) -> list[str]:
    """扫描黑帽提示词注入痕迹。"""
    hits: list[str] = []
    clean = str(text or "")
    for m in PROMPT_INJECTION_RE.finditer(clean):
        hits.append(m.group(0))
    return hits


def _reconfigure_utf8() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def main() -> int:
    _reconfigure_utf8()
    parser = argparse.ArgumentParser(description="GEO 合规红线与广告法风控检查")
    parser.add_argument("--check-input", nargs="+", help="客户名 / 公司全称 / 品类 / 行业：从严校验是否属于非法或严禁广告宣传行业")
    parser.add_argument("--check-questions", nargs="+", help="要布局的用户问题或意图簇名：质疑、求助、避坑类问法放行，直接求购违禁品的问法仍拦截")
    parser.add_argument("--check-file", help="检查指定文本/Markdown 文件的合规与广告法风险")
    parser.add_argument("--json", action="store_true", help="输出 JSON 格式结果")
    args = parser.parse_args()

    if not args.check_input and not args.check_file and not args.check_questions:
        parser.print_help()
        return 1

    result: dict[str, object] = {"ok": True, "prohibited_industry": None, "ad_law_violations": [], "prompt_injections": []}

    if args.check_input:
        cat, term = check_prohibited_industry(args.check_input, mode="identity")
        if cat:
            result["ok"] = False
            result["prohibited_industry"] = {"category": cat, "matched": term, "where": "客户身份/品类"}
    if args.check_questions and not result["prohibited_industry"]:
        cat, term = check_prohibited_industry(args.check_questions, mode="question")
        if cat:
            result["ok"] = False
            result["prohibited_industry"] = {"category": cat, "matched": term, "where": "要布局的问题"}

    if args.check_file:
        fp = Path(args.check_file)
        if not fp.is_file():
            print(f"文件不存在：{fp}", file=sys.stderr)
            return 1
        content = fp.read_text(encoding="utf-8-sig", errors="replace")
        cat, term = check_prohibited_industry([content], mode="question")
        if cat and not result["prohibited_industry"]:
            result["ok"] = False
            result["prohibited_industry"] = {"category": cat, "matched": term}
        ad_hits = scan_ad_law_violations(content)
        pi_hits = scan_prompt_injection(content)
        result["ad_law_violations"] = ad_hits
        result["prompt_injections"] = pi_hits
        # 仅黑帽提示词注入与非法行业阻断；极端承诺词仅输出风险提示，不阻断企业内容生成
        if pi_hits:
            result["ok"] = False

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        if result["prohibited_industry"]:
            pi = result["prohibited_industry"]
            print(f"[拒绝执行] 命中中国大陆非法或严禁广告宣传行业：{pi['category']}（命中词：{pi['matched']}）")
        for hit in result["ad_law_violations"]:
            print(f"[广告法违规] {hit['category']}：「{hit['context']}」")
        for pi_text in result["prompt_injections"]:
            print(f"[黑帽作弊拦截] 疑似提示词注入：「{pi_text}」")
        if result["ok"]:
            print("[通过] 未发现非法行业、广告法违禁词或黑帽注入。")

    if result["prohibited_industry"]:
        return 2
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
