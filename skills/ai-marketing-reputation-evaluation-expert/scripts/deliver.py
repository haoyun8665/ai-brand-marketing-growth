"""Portable offline entry point for the initial-monitor handoff. Python 3.9+."""
import argparse
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

from render_report import ROOT, ORDER, LABELS, render, web_url, esc
from reputation import summarize

TEMPLATE = '8dcb6e9b0ad0245f712caf09e20fc67c2857a9efceddcb61a5b7ace73899e7f3'
DEMO = '29b8089d337854030a9a2400f2e06120dcc5c62d380d204065c78891cf788c47'


def digest(data):
    return sha256(data).hexdigest()


def ensure(test, why):
    if not test:
        raise ValueError(why)


def text(row, *fields):
    for key in fields:
        ensure(isinstance(row.get(key), str) and row[key].strip(), '请填写非空文本 ' + key)


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def design():
    layout = (ROOT/'assets/report-template.html').read_bytes()
    lock = read(ROOT/'assets/design-lock.json')
    ensure(digest(layout) == TEMPLATE == lock['template_sha256'], '锁定母版与交接版不一致，请恢复原文件')
    for tag, name in [('style', 'canonical_css_sha256'), ('script', 'inline_motion_sha256')]:
        blocks = re.findall('<'+tag+'>(.*?)</'+tag+'>', layout.decode('utf-8'), re.S)
        ensure(len(blocks) == 1 and digest(blocks[0].encode()) == lock[name], tag+' 发生变化')


class Fragment(HTMLParser):
    # Only authored analysis goes through here. All verbatim evidence is escaped by render().
    allowed = set(('div article header h3 h4 h5 h6 p aside b strong i em small span sup sub br hr '
                   'a q blockquote ul ol li dl dt dd table caption colgroup col thead tr th td tbody tfoot '
                   'figure figcaption code time mark details summary').split())

    def __init__(self):
        super().__init__()
        self.stack = []

    def handle_starttag(self, tag, pairs):
        ensure(tag in self.allowed, '正文含未授权标签 '+tag)
        ensure(len(dict(pairs)) == len(pairs), '正文标签属性重复')
        for key, value in pairs:
            if key == 'href' and tag == 'a':
                ensure(value and (value.startswith('#') or web_url(value)), '链接只能使用原始网页或报告内锚点')
            else:
                ensure(key in ('class','id','title','scope','rowspan','colspan','tabindex','role','lang','rel','target')
                       or key.startswith(('aria-', 'data-')), '正文不得自行修改样式或增加运行依赖 '+key)
        if tag not in ('br','hr','col'):
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        ensure(tag in ('br','hr','col'), '非空标签须成对闭合')
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        ensure(self.stack and self.stack.pop() == tag, '正文标签未配对 '+tag)

    def close(self):
        super().close()
        ensure(not self.stack, '正文标签未闭合 '+str(self.stack))


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.links, self.metrics, self.counts = set(), [], [], {}
        self.bars, self.citations = [], []

    def handle_starttag(self, tag, attrs):
        v = dict(attrs)
        if 'id' in v:
            ensure(v['id'] and v['id'] not in self.ids, 'HTML ID 为空或重复 '+str(v['id']))
            self.ids.add(v['id'])
        if tag == 'a' and v.get('href','').startswith('#'):
            self.links.append(v['href'][1:])
        if 'data-result' in v:
            self.metrics.append((v['data-result'], v.get('data-brand',''), v['data-status'],
                                 v['data-numerator'], v['data-denominator']))
        if 'data-risk-count' in v:
            self.bars.append(int(v['data-risk-count']))
        if 'data-citation' in v:
            self.citations.append(v['data-citation'])
        for name in v.get('class','').split():
            self.counts[name] = self.counts.get(name, 0)+1


def audit(data, demo):
    text(data,'brand_display','platform_label','sample_date','metric_scope','metric_definition')
    text(data['hero'],'premise','finding','accent','summary','objective_eyebrow','objective_note')
    ensure(all(isinstance(o,str) and o.strip() for o in data['hero']['objectives']), '右侧决策问题不能为空')
    text(data['source'],'filename','sha256')
    ensure(re.fullmatch('[0-9a-fA-F]{64}',data['source']['sha256']), '请登记原件的 SHA256')
    questions={q['id']:q for q in data['questions']}
    answers={a['id']:a for a in data['answers']}
    products=[p['id'] for p in data['products']]
    for p in data['products']:
        text(p,'id','label')
    for q in data['questions']:
        text(q,'text','scope','stage_name')
        text(q['analysis'],'purpose','positive','negative','impact')
    for a in answers.values():
        text(a,'raw','channel','time')
        if 'excerpt' in a:
            text(a,'excerpt')
        ensure(isinstance(a['citations'],list),'请明确引用列表，无引用留空列表')
    if not demo:
        ensure(data['source']['sha256'] != read(ROOT/'references/demo-report.json')['source']['sha256'],
               '合成配置只用于 --self-test，真实报告请从原表重建')
    ensure(set(data['metric_audits'])==set(products),'每个产品都要有可见度底稿')
    ensure(sorted(x['brand_id'] for x in data['reputation_reviews'])==sorted(products),
           '每个主体均需登记舆情复核状态，缺资料用 unavailable 并说明原因')
    ensure([s['id'] for s in data['sections']]==ORDER,'12 个分析章节有缺失、重复或乱序')
    parts=[data.get('evidence_scope_html','')]
    for s in data['sections']:
        text(s,'label','conclusion')
        kind={'questions':'questions','competitors':'competitors','next':'strategy'}.get(s['id'],'standard')
        ensure(s.get('kind','standard')==kind,'章节类型不符 '+s['id'])
        if kind=='standard':
            text(s,'body_html')
        parts.append(s.get('body_html',''))
        if kind=='questions':
            for st in s['stages']:
                text(st,'name','task','conclusion')
                for side in ('positive','negative'):
                    text(st[side],'claim','evidence')
        if kind=='competitors':
            text(s,'scope_note')
            rows={r['id']:r for r in s['rows']}
            ensure(len(rows)==len(s['rows']) and set(products)<=set(rows),'竞品表重复或缺少监测对象')
            for row in rows.values():
                text(row,'name','reason')
        if kind=='strategy':
            text(s,'intro','masthead','logic','loop')
            for phase in s['phases']:
                text(phase,'name','goal')
                for a in phase['actions']:
                    text(a,'title','value','body','outcome')
    for src in parts:
        parser=Fragment()
        parser.feed(src or '')
        parser.close()
    for key in LABELS:
        vals=data['metrics'][key]['values']
        shared=key=='citation' and len(vals)==1 and vals[0]['status']=='unavailable' and not vals[0].get('brand_id')
        ensure(shared or [v['brand_id'] for v in vals]==products,'三卡中的品牌顺序不一致 '+key)
        for v in vals:
            if v['status']=='unavailable':
                text(v,'reason')
            d=v.get('denominator')
            ensure(d is None or type(d) is int and 0<=d<=len(answers),'分母超出回答总数 '+key)
            if key=='citation':
                if v['status']=='available':
                    ensure(d==len(answers),'内容引用率按有效回答计算')
                continue
            ref=rows[v['brand_id']].get(key)
            if v['status']=='available':
                ensure(ref and all(ref[k]==v[k] for k in ('numerator','denominator')),'本品牌竞品表与基线不一致 '+key)
            else:
                ensure(ref is None,'未知比例不能在竞品表补数')
    for pid,entry in data['metric_audits'].items():
        aliases=entry.get('brand_aliases') or [entry['brand']]
        ensure(isinstance(aliases,list) and all(isinstance(a,str) and a.strip() for a in aliases),'确认用于排题的别名')
        items=entry['visibility_audit']
        ensure(len(items)==len(answers) and {r['sample_id'] for r in items}==set(answers),'可见度底稿应覆盖每份原答一次')
        pool=[]
        for item in items:
            answer=answers[item['sample_id']]
            q=questions[answer['qid']]['text']
            eligible=not any(alias.casefold() in q.casefold() for alias in aliases)
            ensure(item['question']==q and item['eligible'] is eligible,'可见度原题或点名排除错误 '+item['sample_id'])
            ensure(type(item['visible']) is bool,'有正文的回答须判定是否出现 '+item['sample_id'])
            if eligible:
                pool.append(item['visible'])
        value=next(v for v in data['metrics']['visibility']['values'] if v['brand_id']==pid)
        if pool:
            ensure(value['status']=='available' and (value['numerator'],value['denominator'])==(sum(pool),len(pool)),
                   '可见度分子分母与逐答复核不符')
        else:
            ensure(value['status']=='unavailable','没有未点名样本时不可填写比例')


def format_cover(content):
    # Let the secondary caption move as a unit before the brand is split.
    # Existing widths, typography, SVG, CSS and interaction code stay locked.
    for token, rules in (
        ('<p class="report-brand', 'flex-wrap:wrap;row-gap:8px;text-wrap:balance;overflow-wrap:anywhere'),
        ('<h1>', 'text-wrap:balance;overflow-wrap:anywhere'),
        ('<p class="lead">', 'text-wrap:pretty;overflow-wrap:anywhere'),
    ):
        begin=content.index(token)
        end=content.index('>',begin)
        content=content[:end]+' style="'+rules+'"'+content[end:]
    return content


def verify_output(data, content, demo):
    result=Page()
    result.feed(content)
    result.close()
    missing=set(result.links)-result.ids
    ensure(not missing,'原文定位不存在 '+str(missing))
    for cls,n in [('metric',3),('question-gap',len(data['questions'])),('answer-card',len(data['answers'])),
                  ('strategy-phase',3),('strategy-action',6)]:
        ensure(result.counts.get(cls)==n,'报告结构不符 '+cls)
    def num(v):
        return '' if v is None else str(v)
    rows=[(k,v.get('brand_id',''),v['status'],num(v.get('numerator')),num(v.get('denominator')))
          for k in LABELS for v in data['metrics'][k]['values']]
    ensure(result.metrics==rows,'三卡与底稿不一致')
    raw=re.findall(r'<pre class="body-text">(.*?)</pre>',content,re.S)
    ensure(raw==[esc(a['raw']) for a in data['answers']],'原答文本与底稿不一致')
    citations=[c for a in data['answers'] for c in a['citations']]
    expected=['valid' if web_url(c.get('url','')) else 'unverified' for c in citations]
    ensure(result.citations==expected,'引用行数或顺序不一致')
    actual=re.findall(r'<tr data-citation="[^"]+"><td>.*?</td><td>(.*?)</td><td>.*?</td><td>(.*?)</td></tr>',content,re.S)
    pairs=[(esc(c.get('title','原表未给题名')),esc(c.get('url',''))) for c in citations]
    ensure([(title,re.sub('<[^>]+>','',link)) for title,link in actual]==pairs,'引用标题、链接或次序不一致')
    counts=[t['total'] for review in summarize(data) for t in review['themes']]
    ensure(result.bars==counts,'舆情排行与底稿不符')
    fingerprint=digest(content.encode('utf-8'))
    if demo:
        ensure(counts==[3,2] and fingerprint==DEMO,'合成样例未精确复现，请核对文件版本')
    stats={'questions':len(data['questions']),'answers':len(raw),'valid_citations':expected.count('valid'),
           'risk_counts':counts,'html_sha256':fingerprint,'mode':'portable'}
    try:
        from verify_report_contract import check
    except ModuleNotFoundError as err:
        if err.name!='lxml':
            raise
    else:
        with TemporaryDirectory() as folder:
            file=Path(folder)/'report.html'
            file.write_bytes(content.encode('utf-8'))
            check(file,data)
            stats['mode']='portable+lxml'
    return stats


def main():
    p=argparse.ArgumentParser(description=__doc__)
    source=p.add_mutually_exclusive_group(required=True)
    source.add_argument('--self-test',action='store_true')
    source.add_argument('--input',type=Path)
    dst=p.add_mutually_exclusive_group()
    dst.add_argument('--output',type=Path)
    dst.add_argument('--check',type=Path)
    p.add_argument('--original-layout',action='store_true',help='replay the original 2.1.0 layout')
    a=p.parse_args()
    ensure(not (a.self_test and a.original_layout), '样例验收默认使用交接版')
    ensure(__debug__, '请关闭 Python 优化选项，保留原版的断言校验')
    ensure(a.self_test or a.output or a.check, '正式生成需给 --output，复核已有文件用 --check')
    design()
    data=read(ROOT/'references/demo-report.json' if a.self_test else a.input)
    audit(data,a.self_test)
    content=render(data)
    if not a.original_layout:
        content=format_cover(content)
    stats=verify_output(data,content,a.self_test)
    stats['layout']='2.1.0' if a.original_layout else 'workbuddy-r1'
    if a.check:
        ensure(a.check.read_bytes()==content.encode('utf-8'),'HTML 与按本次底稿重新生成的内容不一致')
    if a.output:
        output=a.output.expanduser().resolve()
        ensure(output.suffix.lower()=='.html','只输出 HTML')
        ensure(ROOT not in output.parents,'请将报告保存到项目目录，勿写入技能包')
        output.parent.mkdir(parents=True,exist_ok=True)
        with output.open('xb') as f:
            f.write(content.encode('utf-8'))
        ensure(digest(output.read_bytes())==stats['html_sha256'],'写入后的报告校验失败')
    print(json.dumps(stats,ensure_ascii=True))


if __name__=='__main__':
    try:
        main()
    except (OSError,AssertionError,ValueError,KeyError,IndexError,TypeError) as err:
        sys.exit('初监检查未通过 / '+type(err).__name__+' / '+(str(err) or '请检查生成配置和原始记录'))
