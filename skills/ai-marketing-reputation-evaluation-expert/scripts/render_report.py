"""Render the locked initial-monitor design from audited data and authored analysis.

This renderer does not infer recommendations, factual correctness, or causality.
Those decisions remain evidence-bound inputs prepared from the original workbook.
"""
from pathlib import Path
import argparse
import html
import json
import re
from urllib.parse import urlsplit

from reputation import render_reviews, summarize

ROOT = Path(__file__).resolve().parents[1]
LABELS = {'citation': '内容引用率', 'visibility': '品牌可见度', 'top3': '品牌前三推荐率'}
ORDER = ['ai-shift', 'question-purpose', 'priority-findings', 'why-platform',
         'natural-visibility', 'questions', 'competitors', 'market',
         'market-articles', 'market-nonarticles', 'overall-review', 'next']


def esc(value):
    return html.escape(str(value if value is not None else ''), quote=True)


def anchor(target, text):
    return f'<a href="#{esc(target)}">{esc(text)}</a>'


def ident(value):
    assert re.fullmatch(r'[A-Za-z][A-Za-z0-9_-]*', value), f'无效ID：{value}'
    return value


def web_url(value):
    if not isinstance(value, str) or re.search(r'[\s<>"\x00-\x1f]', value):
        return False
    try:
        parsed=urlsplit(value)
        return parsed.scheme.lower() in ['http','https'] and bool(parsed.hostname)
    except ValueError:
        return False


def authored(value):
    value = value or ''
    assert not re.search(r'<script\b|\son\w+\s*=|javascript\s*:', value, re.I), '分析HTML不得插入脚本'
    return value


def panel(section, body):
    return (f'<section class="panel wide" id="{ident(section["id"])}">'
            f'<div class="panel-heading"><h2>{esc(section["label"])}</h2></div>'
            f'<p class="section-quote">{esc(section["conclusion"])}</p>{body}</section>')


def metric_value(key, value, multi):
    status = value['status']
    assert status in ['available', 'unavailable']
    n, d = value.get('numerator'), value.get('denominator')
    if status == 'available':
        assert isinstance(n, int) and not isinstance(n, bool)
        assert isinstance(d, int) and not isinstance(d, bool) and 0 <= n <= d and d > 0
        display, ratio = f'{100*n/d:.2f}%', f'{n}/{d}份回答'
    else:
        assert n is None, '未知分子必须为空，不能补0'
        assert d is None or isinstance(d, int) and d >= 0
        display, ratio = '—', value.get('reason', '暂不可核算')
    bid = value.get('brand_id', '')
    attrs = (f'data-result="{key}" data-brand="{esc(bid)}" data-status="{status}" '
             f'data-numerator="{esc(n)}" data-denominator="{esc(d)}"')
    if key == 'visibility':
        attrs += ' data-cohort="unbranded"'
    fit = ''
    if not multi and status == 'available':
        vw = 38.4 / max(6, len(display))
        fit = f' style="font-size:clamp(16px,{vw:.3f}vw,42px)"'
    num = f'<div class="num{" shared-metric" if not multi else ""}"{fit} {attrs}>{display}</div>'
    if multi:
        assert bid and value.get('label'), '分产品行需要稳定ID及显示名称'
        return (f'<div class="product-metric" data-brand="{esc(bid)}">'
                f'<span class="brand-label">{esc(value["label"])}</span>{num}'
                f'<span class="product-ratio">{esc(ratio)}</span></div>')
    return num + f'<p class="rate">{esc(ratio)}</p>'


def metrics_html(metrics):
    assert set(metrics) == set(LABELS), '核心指标保持原有三项'
    result = ''
    for key, label in LABELS.items():
        spec = metrics[key]
        values = spec['values']
        assert values, f'{label}缺少数据状态'
        bids = [v.get('brand_id', '') for v in values]
        assert len(set(bids)) == len(bids), f'{label}重复品牌行'
        multi = len(values) > 1
        result += (f'<div class="metric"><div class="metric-label">{label}</div>'
                   + ''.join(metric_value(key, v, multi) for v in values)
                   + (f'<p class="rate">{esc(spec["scope"])}</p>' if spec.get('scope') else '')
                   + f'<p class="den">{esc(spec.get("note", ""))}</p></div>')
    return result


def question_detail(question, answers):
    qid = ident(question['id'])
    a = question['analysis']
    body = (f'<div class="question-analysis"><p class="question-purpose"><b>用户要判断什么</b>　{esc(a["purpose"])}</p>'
            f'<div class="question-columns"><article><h4>AI给出的有利信息</h4><p>{esc(a["positive"])}</p></article>'
            f'<article><h4>缺口与不利表述</h4><p>{esc(a["negative"])}</p></article></div>'
            f'<p class="question-impact"><b>对客户判断的影响</b>　{esc(a["impact"])}</p><div class="answer-evidence">')
    for answer in answers:
        excerpt = answer.get('excerpt', answer['raw'][:220])
        assert excerpt in answer['raw'], '逐题摘录必须是原答的真实片段'
        body += ('<div>'+anchor(answer['id'], answer['id']+' · '+answer.get('channel', '')+'原答')
                 + f'<span class="position-tag">{esc(answer.get("ranking_note", "原始记录"))}</span>'
                 + f'<q>{esc(excerpt)}</q></div>')
    body += '</div></div>'
    return (f'<details class="question-gap" id="gap-{qid}"><summary>'
            f'<span class="question-id">{qid}</span><span class="question-title">{esc(question["text"])}</span>'
            f'<span class="question-toggle" aria-hidden="true"></span></summary>{body}</details>')


def question_section(section, questions, answers):
    byq = {q['id']: [a for a in answers if a['qid'] == q['id']] for q in questions}
    qmap = {q['id']: q for q in questions}
    used = []
    body = (f'<div class="question-tools"><span>{len(questions)}道问题，每题只分析一次</span><div>'
            '<button type="button" id="expand-all-questions">展开全部逐题分析</button>'
            '<button type="button" id="collapse-all-questions">收起全部逐题分析</button></div></div>')
    for stage in section['stages']:
        sid = ident(stage['id'])
        qids = stage['qids']
        assert qids and all(qid in qmap for qid in qids)
        assert all(qmap[qid]['stage_name']==stage['name'] for qid in qids), '原题索引与任务归类名称不一致'
        used += qids
        sides = ''
        for key, cls, label in [('positive', 'favorable', 'AI说了哪些有利信息'),
                                ('negative', 'unfavorable', 'AI说了哪些不利信息')]:
            sides += (f'<article class="readout-side {cls}"><h4>{label}</h4>'
                      f'<p class="readout-claim">{esc(stage[key]["claim"])}</p>'
                      f'<p class="readout-evidence">{esc(stage[key]["evidence"])}</p></article>')
        body += (f'<section class="decision-stage" id="{sid}"><header class="stage-context">'
                 f'<span>{esc(stage.get("scope", "客户决策任务"))}</span><h3>{esc(stage["name"])}</h3>'
                 f'<p class="stage-task">{esc(stage["task"])}</p></header><div class="stage-readout">'
                 f'<p class="readout-verdict">{esc(stage["conclusion"])}<em>{esc(stage.get("accent", ""))}</em></p>'
                 f'<div class="readout-comparison">{sides}</div><p class="readout-boundary">{esc(stage.get("boundary", ""))}</p>'
                 '<div class="readout-proof"><span>结论对应原题</span>'
                 + ''.join(anchor('gap-'+qid, qid) for qid in qids) + '</div></div>'
                 f'<details class="stage-question-fold" id="detail-{sid}"><summary><span>查看{len(qids)}道问题与逐题分析</span>'
                 '<small>保留有利／不利判断及原答定位</small></summary>'
                 + ''.join(question_detail(qmap[qid], byq[qid]) for qid in qids) + '</details></section>')
    assert len(used) == len(set(used)) and set(used) == set(qmap), '全部原题必须各分析一次'
    return panel(section, body)


def fraction(value):
    if value is None:
        return '—'
    n, d = value['numerator'], value['denominator']
    assert isinstance(n, int) and isinstance(d, int) and d > 0 and 0 <= n <= d
    return f'{100*n/d:.2f}%<span class="small">{n}/{d}份回答</span>'


def competitors_section(section, product_ids):
    rows = section['rows']
    assert len([r for r in rows if r['id'] not in product_ids]) <= 5, '最多五个核心竞品，不补不存在的对象'
    for key in ['visibility','top3']:
        assert len({r[key]['denominator'] for r in rows if r.get(key)}) <= 1, '竞品横向比较必须使用同一指标题组及分母'
    def visibility(row):
        v = row.get('visibility')
        return -(v['numerator']/v['denominator']) if v else float('inf')
    rows = sorted(rows, key=visibility)  # 并列保持原有顺序，自有品牌参与同序排序。
    body = ('<div class="scroll"><table id="competitor-merged"><thead><tr><th>品牌／方案</th>'
            '<th aria-sort="descending">品牌可见度</th><th>品牌前三推荐率</th><th>原答中的选择理由</th>'
            '<th>被引作品</th><th>引用次数</th><th>重复引用</th></tr></thead><tbody>')
    for row in rows:
        owned = row['id'] in product_ids
        vis = row.get('visibility')
        attrs = f' data-brand="{esc(row["id"])}"'
        if vis:
            attrs += f' data-visibility-numerator="{vis["numerator"]}" data-visibility-denominator="{vis["denominator"]}"'
        if owned:
            attrs += ' class="owned-brand"'
        counts = [row.get(k) for k in ['works', 'citations', 'repeats']]
        if all(v is not None for v in counts):
            assert all(isinstance(v, int) and v >= 0 for v in counts)
            assert counts[1] - counts[0] == counts[2], '重复引用必须等于同范围引用次数减作品数'
        body += (f'<tr{attrs}><td>{esc(row["name"])}'
                 + ('<span class="small">本次监测对象</span>' if owned else '') + '</td>'
                 + f'<td>{fraction(vis)}</td><td>{fraction(row.get("top3"))}</td>'
                 + f'<td>{esc(row["reason"])}</td>'
                 + ''.join(f'<td>{esc(v) if v is not None else "—"}</td>' for v in counts) + '</tr>')
    body += '</tbody></table></div><p class="data-note">'+esc(section['scope_note'])+'</p>'
    body += authored(section.get('body_html'))
    return panel(section, body)


def strategy_section(section):
    phases = section['phases']
    assert len(phases) == 3 and all(len(p['actions']) == 2 for p in phases), '方案采用三组推进关系、六项工作'
    body = (f'<p class="intro">{esc(section["intro"])}</p><div class="strategy-redesign">'
            '<div class="strategy-masthead"><div><span>六项工作 · 三组推进关系</span>'
            f'<h3>{esc(section["masthead"])}</h3></div><p>{esc(section["logic"])}</p></div>'
            '<div class="strategy-route">'
            + ''.join(f'<a href="#strategy-phase-{i}"><span>{i}</span>{esc(p["name"])}</a>' for i, p in enumerate(phases, 1))
            + '</div>')
    no = 0
    for i, phase in enumerate(phases, 1):
        body += (f'<section class="strategy-phase" id="strategy-phase-{i}">'
                 f'<div class="strategy-phase-label"><span>推进关系 {i:02d}</span><h4>{esc(phase["name"])}</h4>'
                 f'<p>{esc(phase["goal"])}</p></div><div class="strategy-actions">')
        for action in phase['actions']:
            no += 1
            body += (f'<article class="strategy-action"><div class="action-heading"><span>{no:02d}</span>'
                     f'<h4>{esc(action["title"])}</h4></div><p class="action-value">{esc(action["value"])}</p>'
                     f'<div class="action-body"><p>{esc(action["body"])}</p></div>'
                     f'<div class="action-outcome"><b>工作结果</b><p>{esc(action["outcome"])}</p></div></article>')
        body += '</div></section>'
    return panel(section, body + f'<p class="strategy-loop">{esc(section["loop"])}</p></div>')


def register_section(questions, answers):
    rows = ''
    for q in questions:
        aa = [a for a in answers if a['qid'] == q['id']]
        rows += ('<tr><td>'+anchor('gap-'+q['id'], q['id'])+f'</td><td>{esc(q["text"])}</td>'
                 f'<td>{esc(q["scope"])}</td><td>{esc(q["stage_name"])}</td><td>'
                 + '<br>'.join(anchor(a['id'], a['id']+' · '+a.get('channel', '')) for a in aa) + '</td></tr>')
    body = ('<details class="register-fold" id="question-register-detail"><summary>展开完整原题索引</summary>'
            '<div class="search-box"><input id="question-search" aria-label="搜索原题" placeholder="搜索原题"/>'
            f'<span id="question-count">{len(questions)}题</span></div><div class="scroll"><table id="selected-questions">'
            '<thead><tr><th>题号</th><th>原始问题</th><th>统计范围</th><th>客户决策任务</th><th>原答</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div></details>')
    return panel({'id': 'question-register', 'label': '原题回顾', 'conclusion': f'{len(questions)}道原题与对应回答，按客户决策任务回查。'}, body)


def evidence_section(config):
    body = authored(config.get('evidence_scope_html'))
    source = config.get('source', {})
    body += ('<p class="data-note fingerprint">原件：'+esc(source.get('filename', ''))
             +' · SHA256 '+esc(source.get('sha256', ''))+'</p>')
    if config.get('evidence_note'):
        body += '<p class="data-note">'+esc(config['evidence_note'])+'</p>'
    if config.get('evidence_scope_collapsed', True) and body:
        body = ('<details class="register-fold" id="evidence-methods"><summary>查看统计口径、原件与资料说明</summary>'
                '<div class="answer-inner">'+body+'</div></details>')
    body += ('<div class="search-box"><input id="answer-search" aria-label="搜索完整原答" placeholder="搜索原答、品牌或引用题名"/>'
             f'<span id="answer-count">显示 {len(config["answers"])} 份回答</span></div>')
    qmap = {q['id']: q for q in config['questions']}
    for answer in config['answers']:
        aid, qid = ident(answer['id']), answer['qid']
        citations = answer.get('citations', [])
        valid_count = sum(web_url(c.get('url', '')) for c in citations)
        rows = ''
        for c in citations:
            url = c.get('url', '')
            valid = web_url(url)
            urlcell = f'<a href="{esc(url)}" target="_blank" rel="noopener noreferrer">{esc(url)}</a>' if valid else esc(url)
            rows += (f'<tr data-citation="{"valid" if valid else "unverified"}"><td>{esc(c.get("source_row", ""))}</td>'
                     f'<td>{esc(c.get("title", "原表未给题名"))}</td><td>{esc(c.get("site_name", ""))}'
                     f'<span class="small">{esc(c.get("content_type", "待核"))} · {esc(c.get("category", "待核"))}</span></td>'
                     f'<td>{urlcell}</td></tr>')
        citehtml = ('<div class="scroll"><table><thead><tr><th>原表行</th><th>采集题名</th><th>网站与形态</th>'
                    f'<th>原始链接</th></tr></thead><tbody>{rows}</tbody></table></div>') if rows else '<p class="data-note">原表未提供关联引用，保留完整回答。</p>'
        meta = ' · '.join(str(answer.get(k, '')) for k in ['time', 'channel', 'identity_note', 'ranking_note'] if answer.get(k))
        body += (f'<details class="answer-card" id="{aid}"><summary>{aid} · {esc(qid)} · {esc(answer.get("channel", ""))}｜'
                 f'{esc(qmap[qid]["text"])}｜{valid_count}条有效引用</summary><div class="answer-inner">'
                 f'<p class="data-note">{esc(meta)}</p><pre class="body-text">{esc(answer["raw"])}</pre>{citehtml}</div></details>')
    citation_count = sum(web_url(c.get('url', '')) for a in config['answers'] for c in a.get('citations', []))
    return panel({'id': 'evidence', 'label': '完整原答与引用', 'conclusion': f'{len(config["answers"])}份完整回答与{citation_count}次引用，支持逐条查阅。'}, body)


def render(config):
    questions, answers = config['questions'], config['answers']
    assert questions and answers, '没有原始问题或回答时不生成完整监测报告'
    qids, aids = [q['id'] for q in questions], [a['id'] for a in answers]
    assert len(set(qids)) == len(qids) and len(set(aids)) == len(aids)
    assert all(a['qid'] in qids for a in answers)
    assert all(any(a['qid'] == qid for a in answers) for qid in qids), '缺正文或漏采应先回到采样矩阵处理'
    sections = config['sections']
    assert [s['id'] for s in sections] == ORDER, '分析章节顺序按锁定结构；原题索引和完整证据自动后置'
    products = config['products']
    assert products and len(set(p['id'] for p in products)) == len(products)
    product_ids = {p['id'] for p in products}
    for key in ['visibility','top3']:
        assert {v.get('brand_id') for v in config['metrics'][key]['values']} == product_ids, '产品指标缺失或混入其他统计对象'
    citation_values=config['metrics']['citation']['values']
    if len(products)>1 and not (len(citation_values)==1 and citation_values[0]['status']=='unavailable'):
        assert {v.get('brand_id') for v in citation_values}==product_ids, '多产品已知引用率须分别统计'
    reputation = summarize(config)
    main = ''
    for section in sections:
        kind = section.get('kind', 'standard')
        if kind == 'questions':
            main += question_section(section, questions, answers)
        elif kind == 'competitors':
            main += competitors_section(section, product_ids)
        elif kind == 'strategy':
            main += strategy_section(section)
        else:
            assert kind == 'standard'
            body = authored(section.get('body_html'))
            if section['id'] == 'overall-review':
                body += render_reviews(reputation)
            main += panel(section, body)
    main += register_section(questions, answers) + evidence_section(config)
    hero = config['hero']
    objectives = hero['objectives']
    assert 2 <= len(objectives) <= 4
    nav = sections + [{'id': 'question-register', 'label': '原题回顾'}, {'id': 'evidence', 'label': '完整原答与引用'}]
    primary = [('natural-visibility', '自然可见'), ('questions', '品牌核验'), ('competitors', '竞品对照'), ('next', '后续工作')]
    product_caption = ' / '.join(p['label'] for p in products)
    slots = {
        'TITLE_TEXT': config['brand_display']+'品牌AI营销初监报告｜'+config['sample_date'],
        'BRAND_TEXT': config['brand_display'], 'SAMPLE_DATE_TEXT': config['sample_date'],
        'PLATFORM_TEXT': config['platform_label'], 'PRODUCT_CAPTION_TEXT': product_caption,
        'PRODUCT_LINES_HTML': esc(product_caption)+'<br>'+esc('分产品统计 · 初始监测' if len(products)>1 else '品牌诊断 · 初始监测'),
        'HERO_PREMISE_TEXT': hero['premise'], 'HERO_FINDING_TEXT': hero['finding'],
        'HERO_ACCENT_TEXT': hero['accent'], 'HERO_SUMMARY_TEXT': hero['summary'],
        'OBJECTIVE_SCOPE_TEXT': hero.get('objective_scope', '从需求到选择 · 客户的决策入口'),
        'OBJECTIVE_EYEBROW_TEXT': hero['objective_eyebrow'],
        'OBJECTIVE_LINES_HTML': ''.join('<span>'+esc(t)+'</span>' for t in objectives),
        'OBJECTIVE_NOTE_TEXT': hero['objective_note'], 'METRIC_SCOPE_TEXT': config['metric_scope'],
        'METRIC_DEFINITION_TEXT': config['metric_definition'], 'METRIC_CARDS_HTML': metrics_html(config['metrics']),
        'PRIMARY_NAV_HTML': ''.join(f'<a class="section-link" href="#{i}">{t}</a>' for i,t in primary),
        'NAV_HTML': ''.join(anchor(s['id'], s['label']) for s in nav), 'MAIN_SECTIONS_HTML': main,
        'FOOTER_HTML': '<span class="producer">星辰AI营销专家团 出品</span>采样日期：'+esc(config['sample_date'])+' · 原答与逐次引用完整保留',
    }
    template = (ROOT/'assets/report-template.html').read_text(encoding='utf-8')
    required = set(re.findall(r'@@([A-Z_]+)@@', template))
    assert required == set(slots), f'母版接口不一致：{required ^ set(slots)}'
    result = re.sub(r'@@([A-Z_]+)@@', lambda m:slots[m[1]] if m[1].endswith('_HTML') else esc(slots[m[1]]), template)
    if len(config['brand_display']) > 8:
        result = result.replace('class="report-brand"', 'class="report-brand long-brand"', 1)
        result = result.replace('class="wordmark"', 'class="wordmark long-brand"', 1)
    assert not re.search(r'@@[A-Z_]+@@', result), '仍有未填写插槽'
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    config = json.loads(args.input.read_text(encoding='utf-8'))
    content = render(config)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(content, encoding='utf-8')
    print(json.dumps({'html': str(args.output), 'questions': len(config['questions']), 'answers': len(config['answers']),
                      'citations': sum(web_url(c.get('url', '')) for a in config['answers'] for c in a.get('citations', []))}, ensure_ascii=False))


if __name__ == '__main__':
    main()
