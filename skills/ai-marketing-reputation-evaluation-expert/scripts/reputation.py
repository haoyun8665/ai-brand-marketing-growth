"""Aggregate reviewed fragments and render their initial-monitor evidence panel."""

from collections import defaultdict
from html import escape
import unicodedata


FIELDS = {'question': '原题', 'answer': '原答', 'citation_title': '引用标题'}
STATUSES = {'reviewed': '已复核', 'partial': '部分复核', 'unavailable': '资料待核'}
STANCES = {'query', 'allegation', 'documented'}


def required_text(item, key):
    value = item.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f'舆情复核缺少 {key}')
    return value.strip()


def compact(value):
    return ' '.join(unicodedata.normalize('NFKC', value).split())


def evidence_origin(event, answer, question):
    field = event.get('field')
    if field == 'question':
        return question['text'], (question['id'],), 'gap-' + question['id'], question['id']
    if field == 'answer':
        return answer['raw'], (answer['id'],), answer['id'], answer['id']
    if field != 'citation_title':
        raise ValueError(f'无法识别的舆情来源字段：{field}')
    citations = answer.get('citations', [])
    index = event.get('citation_index')
    if type(index) is not int or not 1 <= index <= len(citations):
        raise ValueError(f'引用题名需要有效的引用序号：{answer["id"]}')
    citation = citations[index - 1]
    title = citation.get('title') or ''
    source = citation.get('source_row')
    label = f'{answer["id"]} · 引用 {index}' + (f' · {source}' if source else '')
    return title, (answer['id'], citation.get('url') or compact(title)), answer['id'], label


def summarize(config):
    """Use only approved annotations pointing to exact text from this report."""
    answers = {answer['id']: answer for answer in config['answers']}
    questions = {question['id']: question for question in config['questions']}
    products = {product['id']: product['label'] for product in config['products']}
    reviews = []
    seen_products = set()
    for item in config.get('reputation_reviews', []):
        product = item.get('brand_id')
        status = item.get('status')
        if product not in products or product in seen_products or status not in STATUSES:
            raise ValueError('舆情复核主体或状态无效，或重复使用了同一主体')
        seen_products.add(product)

        scope = required_text(item, 'scope')
        answer_ids = item.get('answer_ids', [])
        events = item.get('events', [])
        cohort = set(answer_ids)
        if len(cohort) != len(answer_ids) or not cohort <= answers.keys():
            raise ValueError('舆情复核范围存在重复或未知原答')
        if status == 'unavailable' and (cohort or events):
            raise ValueError('资料待核时只说明缺项')
        if status == 'reviewed' and not cohort:
            raise ValueError('已复核状态需要本轮已审阅原答')
        if status != 'reviewed':
            required_text(item, 'scope_note')

        # Questions can occur in two entries. A repeated quote from one original
        # question counts once. Separate independent answers keep their own hits.
        grouped = defaultdict(list)
        seen = set()
        for event in events:
            answer_id = event.get('answer_id')
            if answer_id not in cohort or event.get('stance') not in STANCES:
                raise ValueError('舆情片段超出复核范围或语境无效')
            theme = required_text(event, 'theme')
            excerpt = required_text(event, 'excerpt')
            answer = answers[answer_id]
            field = event['field']
            original, origin, target, label = evidence_origin(event, answer, questions[answer['qid']])
            if excerpt not in (original or ''):
                raise ValueError(f'舆情片段无法在原文核对：{label} · {theme}')
            key = (theme, field, origin, compact(excerpt))
            if key not in seen:
                grouped[theme].append({'field': field, 'excerpt': excerpt, 'target': target, 'label': label})
                seen.add(key)

        export = item.get('export_sentiment')
        if export is not None and (set(export) != {'positive', 'neutral', 'negative'}
                                   or any(type(n) is not int or n < 0 for n in export.values())):
            raise ValueError('舆情导出须提供正向、中性和负向词事件计数')
        themes = []
        for title, evidence in sorted(grouped.items(), key=lambda pair: (-len(pair[1]), pair[0])):
            counts = [sum(fragment['field'] == field for fragment in evidence) for field in FIELDS]
            themes.append({'title': title, 'total': len(evidence), 'counts': counts, 'evidence': evidence})
        reviews.append({'id': product, 'label': products[product], 'status': status, 'scope': scope,
                        'scope_note': item.get('scope_note', ''), 'answer_count': len(cohort),
                        'question_count': len({answers[aid]['qid'] for aid in cohort}),
                        'themes': themes, 'export': export, 'action': item.get('action', '')})
    return reviews


def render_reviews(reviews):
    parts = []
    for review in reviews:
        rid = escape('reputation-' + review['id'], quote=True)
        status = review['status']
        title = escape(review['label'] + '｜负面舆情主题提及排行')
        parts.append(f'<div id="{rid}" data-review-status="{status}"><h3>{title}</h3>')
        scope = f'{STATUSES[status]} · {review["scope"]}'
        if review['answer_count']:
            scope += f' · {review["question_count"]}道原题 · {review["answer_count"]}份原答'
        parts.append(f'<p class="data-note">{escape(scope)}</p>')
        if review['scope_note']:
            parts.append(f'<p class="data-note">{escape(review["scope_note"])}</p>')
        if review['export'] is not None:
            pos, neu, neg = (review['export'][key] for key in ('positive', 'neutral', 'negative'))
            parts.append(f'<p class="data-note">平台舆情导出词事件共{pos+neu+neg}条，正向{pos}、中性{neu}、负向{neg}。'
                         '下方排行使用原文语义片段复核口径。</p>')
        themes = review['themes']
        if themes:
            parts.append('<p class="data-note">按与目标主体直接相关的可回查片段计次。'
                         '同一原题跨入口仅计一次。同一片段可以对应不同主题。该计数来自监测文本，现实情况须凭独立原件核验。</p>')
            largest = themes[0]['total']
            parts.append('<ul data-risk-chart aria-label="负面舆情主题片段次数" '
                         'style="list-style:none;margin:16px 0;padding:0">')
            for theme in themes:
                count, name = theme['total'], escape(theme['title'])
                width = 100 * count / largest
                parts.append(
                    f'<li data-risk-count="{count}" style="display:grid;grid-template-columns:'
                    'minmax(0,2fr) minmax(1rem,3fr) max-content;align-items:center;gap:8px;margin:9px 0">'
                    f'<span style="overflow-wrap:anywhere">{name}</span>'
                    '<span aria-hidden="true" style="background:#30425b;border-radius:4px;height:8px">'
                    f'<span style="display:block;background:#dda891;border-radius:4px;height:8px;width:{width:.4f}%"></span>'
                    f'</span><strong>{count}</strong></li>')
            parts.append('</ul><div class="scroll" tabindex="0" aria-label="可横向滚动的舆情分项表">'
                         '<table data-risk-table><thead><tr><th>排名</th><th>主题</th><th>总提及</th>'
                         '<th>原题</th><th>原答</th><th>引用标题</th></tr></thead><tbody>')
            for pos, theme in enumerate(themes, 1):
                q, a, c = theme['counts']
                cells = [pos, theme['title'], theme['total'], q, a, c]
                parts.append('<tr>' + ''.join(f'<td>{escape(str(v))}</td>' for v in cells) + '</tr>')
            parts.append('</tbody></table></div><details class="register-fold"><summary>回查计入的原文片段</summary>'
                         '<div class="answer-inner"><ul data-risk-evidence>')
            for theme in themes:
                name = escape(theme['title'])
                for fragment in theme['evidence']:
                    source = FIELDS[fragment['field']]
                    link = escape(fragment['target'], quote=True)
                    label = escape(fragment['label'])
                    excerpt = escape(fragment['excerpt'])
                    parts.append(f'<li>{name} · {source} · <a href="#{link}">{label}</a>　{excerpt}</li>')
            parts.append('</ul></div></details>')
        elif status == 'reviewed':
            parts.append('<p class="data-note">本次复核范围内暂未发现可计入的直接相关片段。</p>')
        if review['action']:
            parts.append(f'<p class="intro">{escape(review["action"])}</p>')
        parts.append('</div>')
    return ''.join(parts)
