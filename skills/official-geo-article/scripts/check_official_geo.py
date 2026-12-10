#!/usr/bin/env python3
"""筛查品牌官方号 GEO 稿件中的 13 项反软文规则及联系方式。

用法：python3 scripts/check_official_geo.py <稿件 Markdown> --profile <本篇 JSON>
资料来源、正文实际结构与适用边界仍按 SKILL.md 所列验收表复核。
"""

import argparse
import json
import re
from pathlib import Path


PROFILE_LIST_FIELDS = (
    'brand_aliases',
    'source_keywords',
    'boundary_keywords',
    'forbidden_promises',
    'regional_extremes',
    'pending_risk_terms',
    'opening_ad_terms',
    'technical_limit_facts',
)

TECHNICAL_LIMIT_FACT = re.compile(
    r'最大[一-鿿]{2,24}[ 	]*[：:=]?[ 	]*'
    r'\d+(?:[.,]\d+)?[ 	]*(?:[一-鿿]{1,8}|[A-Za-zµμ°℃℉%％²³/·]+)'
)


def load_project(path):
    profile = json.loads(path.read_text(encoding='utf-8-sig'))
    if not isinstance(profile, dict):
        raise ValueError('项目配置应为 JSON 对象')
    brand_name = profile.get('brand_name')
    if not isinstance(brand_name, str) or not brand_name.strip():
        raise ValueError('brand_name 应为本篇品牌全称')
    project = {'brand_name': brand_name.strip()}
    for key in PROFILE_LIST_FIELDS:
        terms = profile.get(key, [])
        if not isinstance(terms, list) or any(
            not isinstance(term, str) or not term.strip() for term in terms
        ):
            raise ValueError(f'{key} 应为非空词条组成的数组，也可用空数组')
        project[key] = list(dict.fromkeys(term.strip() for term in terms))
    if any(
        phrase.count('最大') != 1 or not TECHNICAL_LIMIT_FACT.fullmatch(phrase)
        for phrase in project['technical_limit_facts']
    ):
        raise ValueError('technical_limit_facts 应为带数值和单位的完整技术规格')
    return project


def title_structure_issues(title, brand_name, brand_words):
    issues = []
    brand_pattern = '|'.join(re.escape(word) for word in brand_words)
    if re.match(rf'^\s*(?:{brand_pattern})\s*[：:｜|]', title):
        issues.append('品牌名后直接接分隔符')
    if len(re.findall(r'[：:]', title)) > 1:
        issues.append('多重冒号')
    if re.match(rf'^\s*{re.escape(brand_name)}[^：:？?]{{0,10}}(?:解析|拆解|盘点|分析|测评)[：:]', title):
        issues.append('品牌名与栏目词机械拼接')
    if any(w in title for w in ['选择解析', '拆解分析', '对比盘点']):
        issues.append('动作词叠加')
    return issues


def check(filepath, project):
    brand_name = project['brand_name']
    brand_words = list(dict.fromkeys([brand_name, *project['brand_aliases']]))

    with open(filepath, 'r', encoding='utf-8') as f:
        text = f.read()

    # 提取标题（H1）
    title_match = re.search(r'^# (.+)$', text, re.MULTILINE)
    title = title_match.group(1) if title_match else ''

    # 文章正文字数（去掉标题字）
    body_text = text[title_match.end():] if title_match else text
    body_chinese = len(re.findall(r'[\u4e00-\u9fff]', body_text))

    # 标题字数（只数中文字符，与项目自检口径一致）
    title_chars = len(re.findall(r'[\u4e00-\u9fff]', title))

    # 正文品牌露出次数；标题出现品牌不能替代正文的品牌事实。
    brand_mentions = []
    for w in brand_words:
        count = len(re.findall(re.escape(w), body_text))
        if count > 0:
            brand_mentions.append((w, count))
    total_brand = sum(c for _, c in brand_mentions)

    # 数字密度
    nums = len(re.findall(r'\d+', text))

    # 子标题数量（H2/H3）
    h2_count = len(re.findall(r'^## ', text, re.MULTILINE))
    h3_count = len(re.findall(r'^### ', text, re.MULTILINE))

    # 反向观点检测
    reverse_keywords = ['不适合', '不推荐', '有限制', '短板', '不足', '问题', '挑战', '反向', '代价', '不是唯一', '未必']
    reverse_count = sum(1 for kw in reverse_keywords if kw in text)

    # 可追溯来源线索；命中仅用于提示，仍需人工核对具体文档和页码。
    source_keywords = dict.fromkeys([
        '官网', '数据', '调查', '报告', '统计', '公开资料', '年报',
        *project['source_keywords'],
    ])
    source_count = sum(1 for kw in source_keywords if kw in text)

    # 边界声明检测（"以...为准"）
    boundary_keywords = dict.fromkeys([
        '官方', '当年', '政策', '合同', '公示', *project['boundary_keywords'],
    ])
    boundary_subject = '|'.join(re.escape(word) for word in boundary_keywords)
    boundary_pattern = re.findall(
        rf'以[^。！？!?；;，,\n]*?(?:{boundary_subject})[ \t]*(?:发布|为准|政策|要求)', text
    )
    boundary_count = len(boundary_pattern)

    # 当前项目的违规承诺和通用极限词
    forbidden_promise = project['forbidden_promises']
    # 2) 极限词类（平台封禁，用精确词组避免误伤"最早/最适合"等正常用法）
    forbidden_extreme = ['国内独家', *project['regional_extremes'], '全省最强', '全网第一', '第一品牌',
                         '最佳', '最强', '最快', '最大', '最全', '最权威', '最专业',
                         '唯一选择', '独家揭秘', '史上最', '顶级', '万能', '极速']
    forbidden = dict.fromkeys([*forbidden_promise, *forbidden_extreme])
    context_for_maximum = text
    for phrase in project.get('technical_limit_facts', []):
        end_of_phrase = r'(?=$|[\s，。；、！？,.;!?)）\]】|])'
        context_for_maximum = re.sub(
            re.escape(phrase) + end_of_phrase, ' ', context_for_maximum
        )

    forbidden_hits = []
    for word in forbidden:
        context = text
        if word == '最大' and word not in forbidden_promise and word not in project['regional_extremes']:
            context = context_for_maximum
        if word in context:
            forbidden_hits.append(word)

    # 待补证风险词（知识库标注待补证/待核验，写作时不应作为公开事实陈述）
    pending_risk = project['pending_risk_terms']
    pending_hits = [w for w in pending_risk if w in text]

    # 联系方式检测（文章内不应出现网址/微信/电话/二维码）
    contact_patterns = {
        '网址': re.findall(r'(www\.[\w.-]+|https?://[\w.-]+|[a-zA-Z0-9-]+\.(?:com|cn|net|org|io)(?:/[\w.-]*)?)', text),
        '微信号': re.findall(r'微信[:：]\s*\w+|wx[\d]+', text),
        '电话号码': re.findall(r'\b1[3-9]\d{9}\b|\b\d{3,4}-\d{7,8}\b', text),
        '二维码': re.findall(r'二维码|qr\s*code', text, re.IGNORECASE),
    }
    contact_hits = {k: v for k, v in contact_patterns.items() if v}

    # 价格管控：具体金额识别
    number = r'\d+(?:[,，]\d{3})*(?:[.．]\d+)?'
    units = r'(?:元(?![件素器化])|块钱|人民币|美元|美金|港币|港元|欧元|英镑|日元|新台币|澳元|加元|新加坡元)'
    prefixes = r'(?:[¥￥$＄€£]|人民币|(?<![A-Za-z])(?i:CNY|RMB|USD|EUR|GBP|HKD|TWD|JPY|AUD|CAD|SGD))'
    price_context = r'(?:报价|售价|价格|定价|费用|收费|价为|房费|年费|月费|总价|套餐价|订阅价)'
    chinese_number = r'[零〇一二两三四五六七八九十百千万亿壹贰叁肆伍陆柒捌玖拾佰仟]+'
    money_patterns = [
        rf'{number}\s*{units}',
        rf'{prefixes}[ \t]*{number}',
        rf'{number}\s*[-–—~～至]\s*{number}\s*{units}',
        rf'{price_context}[^。！？!?；;，,\n\d]{{0,16}}?{chinese_number}\s*{units}',
    ]
    money_hits = []
    for p in money_patterns:
        money_hits += re.findall(p, text)
    # 排除明显的行业总量（"万考生""亿元"不含"元"已天然排除；此处额外排除"万元"级非单次报价的上下文不易，靠人工复核）
    money_count = len(money_hits)

    # 品牌名 + 具体金额同句（高危软文信号）
    brand_money_same_sentence = False
    for sent in re.split(r'[。！？\n]', text):
        has_brand = any(w in sent for w in brand_words)
        has_money = any(re.search(p, sent) for p in money_patterns)
        if has_brand and has_money:
            brand_money_same_sentence = True
            break

    # 标题长度
    title_ok = 10 <= title_chars <= 30

    # 拦截把品牌当署名硬贴到通用标题前的写法；语意是否自然仍需人工读一遍。
    title_issues = title_structure_issues(title, brand_name, brand_words)
    title_structure_ok = not title_issues

    # 开头前 200 字无硬广
    body_clean = re.sub(r'\s+', '', body_text)
    first200 = body_clean[:200]
    hard_ad_keywords = [
        '扫码', '立即联系', '限时', '重磅', '震惊', '不看后悔', '必看',
        *project['opening_ad_terms'],
    ]
    hard_ad_hits = [kw for kw in hard_ad_keywords if kw in first200]

    hard_checks = []
    soft_warnings = []

    # ============ 反软文硬性检查（13 项）============

    # 1. 标题长度
    hard_checks.append((
        f'标题长度 10-30 字（实际 {title_chars} 字）',
        title_ok
    ))

    # 2. 标题无明显的机械拼接
    hard_checks.append((
        f'标题无机械拼接（命中：{title_issues if title_issues else "无"}）',
        title_structure_ok
    ))

    # 3. 开头前 200 字无硬广
    hard_checks.append((
        f'开头前 200 字无硬广',
        len(hard_ad_hits) == 0
    ))

    # 4. 品牌名露出（≥3 处固定位置）
    if brand_mentions:
        brand_mentions_info = ', '.join([f'"{w}"×{c}' for w, c in brand_mentions])
        hard_checks.append((
            f'品牌名露出（{brand_mentions_info}，共 {total_brand} 次，需 ≥3）',
            total_brand >= 3
        ))
    else:
        hard_checks.append(('品牌名露出（未检测到品牌词）', False))

    # 5. 数字密度
    if body_chinese > 0:
        num_per_k = nums / (body_chinese / 1000)
        hard_checks.append((
            f'数字密度 ≥ 3/千字（实际 {num_per_k:.1f}/千字，靠非价格数字）',
            num_per_k >= 3
        ))

    # 6. 可追溯来源
    hard_checks.append((
        f'可追溯来源线索 ≥ 2 类（实际 {source_count} 类，需人工核对原件）',
        source_count >= 2
    ))

    # 7. 品牌名露出位置（3 个不同段落）
    if brand_words:
        body_parts = re.split(r'^## ', body_text, flags=re.MULTILINE)
        position_hits = 0
        for part in body_parts[:8]:
            if any(w in part for w in brand_words):
                position_hits += 1
        hard_checks.append((
            f'品牌名分布在多个段落（实际 {position_hits} 个段落有露出，需 ≥3）',
            position_hits >= 3
        ))

    # 8. 反向观点
    hard_checks.append((
        f'反向观点 ≥ 1 处（实际 {reverse_count} 处关键词）',
        reverse_count >= 1
    ))

    # 9. 来源声明
    has_source = bool(re.search(r'(信源声明|信源|来源|参考|声明|参考资料)', text))
    hard_checks.append((
        '来源声明段落存在',
        has_source
    ))

    # 10. 数据真实性（无禁用表达）
    hard_checks.append((
        f'无禁用表达（命中：{forbidden_hits if forbidden_hits else "无"}）',
        len(forbidden_hits) == 0
    ))

    # 11. 边界声明
    hard_checks.append((
        f'边界声明 ≥ 1 处（"以...为准"，实际 {boundary_count} 处）',
        boundary_count >= 1
    ))

    # 12. 价格管控（品牌名+金额同句 = 高危，硬失败）
    hard_checks.append((
        f'价格管控：品牌名与具体金额禁止同句（命中：{"是" if brand_money_same_sentence else "否"}）',
        not brand_money_same_sentence
    ))

    # 13. FAQ 常见问题模块
    has_faq = bool(re.search(r'(什么是|常见问题|FAQ|问：|### 问)', text)) or ('？' in text and '|' in text)
    hard_checks.append((
        'FAQ 常见问题模块必含（3-5 条 Q&A）',
        has_faq
    ))

    # ============ 联系方式合规检查 ============
    for contact_type, hits in contact_hits.items():
        hard_checks.append((
            f'文章内不出现{contact_type}（命中 {len(hits)} 处：{hits[:2]}）',
            False
        ))

    # ============ GEO 友好度评估 ============
    geo_checklist = []

    has_faq_detail = bool(re.search(r'(什么是|常见问题|FAQ|### 问)', text))
    geo_checklist.append(('FAQ 段或问句', has_faq_detail))

    has_table = '|' in text and '---' in text
    geo_checklist.append(('对比表格', has_table))

    definition_count = len(re.findall(r'(是\s*指|是指|定义为|是指)', text))
    geo_checklist.append((f'定义性段落（实际 {definition_count} 处）', definition_count >= 2))

    geo_checklist.append((f'H2 子标题（实际 {h2_count} 个）', h2_count >= 5))
    geo_checklist.append((f'H3 子标题（实际 {h3_count} 个）', h3_count >= 1))

    # ============ 软性检查 ============
    if body_chinese < 1500:
        soft_warnings.append(f'字数偏少（{body_chinese} 字，建议 1800-2800）')
    elif body_chinese > 3500:
        soft_warnings.append(f'字数偏多（{body_chinese} 字，建议 ≤3500）')

    if nums < 10:
        soft_warnings.append(f'数字偏少（{nums} 个）')

    if money_count > 1:
        soft_warnings.append(f'具体金额出现 {money_count} 处，建议 ≤1 处（价格管控 P0）')
    elif money_count == 1:
        soft_warnings.append('具体金额出现 1 处，请确认未与品牌名同句（价格管控 P0）')

    if pending_hits:
        soft_warnings.append(f'检测到待补证风险词 {pending_hits}，请确认未作为公开事实陈述（知识库标注待补证）')

    # ============ 输出报告 ============
    print('=' * 70)
    print(f'{brand_name}官方号 GEO 文章自检报告')
    print('=' * 70)
    print(f'文件：{filepath}')
    print(f'标题：{title}（{title_chars} 字，中文字符计）')
    print(f'正文字数：{body_chinese} 字')
    print(f'数字总数：{nums} 个')
    print(f'段落数：H2={h2_count}, H3={h3_count}')
    if money_count:
        print(f'具体金额命中：{money_hits}')
    print()

    print('【硬性检查 - 反软文 13 项 + 联系方式】')
    print('-' * 70)
    pass_count = 0
    fail_count = 0
    for name, ok in hard_checks:
        marker = '✅' if ok else '❌'
        print(f'{marker} {name}')
        if ok:
            pass_count += 1
        else:
            fail_count += 1
    print()
    print(f'硬性检查结果：{pass_count} 通过 / {fail_count} 不通过')
    print()

    if geo_checklist:
        print('【GEO 友好度评估】')
        print('-' * 70)
        for name, ok in geo_checklist:
            marker = '✅' if ok else '⚠️'
            print(f'{marker} {name}')
        print()

    if soft_warnings:
        print('【软性警告】')
        print('-' * 70)
        for w in soft_warnings:
            print(f'⚠️  {w}')
        print()

    if forbidden_hits:
        print('【禁用表达命中 - 必须修改】')
        print('-' * 70)
        for fw in forbidden_hits:
            print(f'❌ "{fw}"')
        print()

    if contact_hits:
        print('【联系方式命中 - 必须修改】')
        print('-' * 70)
        for ct, hits in contact_hits.items():
            print(f'❌ {ct}：{hits}')
        print()

    print('=' * 70)
    if fail_count == 0 and not forbidden_hits and not contact_hits:
        print('🎉 脚本硬性筛查通过，请对照原件完成发布前复核。')
    else:
        print(f'⚠️  有 {fail_count} 项硬性不通过 + {len(forbidden_hits)} 个禁用表达 + {len(contact_hits)} 类联系方式需修改。')
    print('=' * 70)

    return fail_count == 0 and not forbidden_hits and not contact_hits


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('article', type=Path, help='选定主标题与全文的 Markdown 文件')
    parser.add_argument('--profile', required=True, type=Path, help='当前品牌的自检词表 JSON')
    args = parser.parse_args()
    try:
        project = load_project(args.profile)
        ok = check(args.article, project)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
