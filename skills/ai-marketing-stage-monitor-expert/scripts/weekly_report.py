"""Render a single monitoring batch in the approved green weekly format."""
import argparse
from collections import Counter
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
import tempfile
from urllib.parse import unquote
from zipfile import ZipFile, ZIP_DEFLATED

from lxml import html
from apply_layout import apply
from rank_merge import merged_result, export_merged_rankings
from render_report import JS, e, link, p, panel, raw_evidence, table
from report_engine import exports, write_csv
from verify_weekly import verify
from weekly_logic import compute, percent, publication_date
from weekly_source_bars import render_source_bars

ROOT = Path(__file__).resolve().parents[1]
KINDS = ('文章类','非文章类')
SECTION_NAMES = {
    'summary':'本轮成果','team':'团队内容引用统计','team-articles':'团队高收录作品明细（文章类）',
    'team-nonarticles':'团队高收录作品明细（非文章类）','team-insights':'团队数据核心洞察及策略建议',
    'market':'大盘内容引用统计','market-articles':'大盘高收录作品明细（文章类）',
    'market-nonarticles':'大盘高收录作品明细（非文章类）','market-insights':'大盘数据核心洞察及策略建议',
    'competitors':'竞品分析','overall-review':'整体判断与下一步','evidence':'数据口径与完整证据','published-content':'发布内容明细',
}
FILTERS = """
const qs=document.getElementById('question-search');
qs.addEventListener('input',()=>{
  let n=0;
  document.querySelectorAll('#selected-questions tbody tr').forEach(r=>{
    r.hidden=!r.textContent.toLowerCase().includes(qs.value.trim().toLowerCase()); if(!r.hidden)n++;
  });
  document.getElementById('question-count').textContent=n+'题';
});
const pp=document.getElementById('publication-platform'),ps=document.getElementById('publication-search');
function filterPub(){
  let n=0;
  document.querySelectorAll('#publication-details tbody tr').forEach(r=>{
    r.hidden=(pp.value&&pp.value!==r.dataset.platform)||!r.textContent.toLowerCase().includes(ps.value.trim().toLowerCase());
    if(!r.hidden)n++;
  });
  document.getElementById('publication-count').textContent=n+'条';
}
pp.addEventListener('change',filterPub);ps.addEventListener('input',filterPub);
"""


def fragment(target, markup):
    target.text=None
    for child in list(target):target.remove(child)
    for child in html.fragments_fromstring(markup):target.append(child)


def h3(title):
    return '<h3>'+e(title)+'</h3>'


def frac(n,d):
    return f'{n}/{d}（{percent(n,d)}）' if d else '—'


def simple_table(identifier,headers,rows):
    return table(identifier,headers,[[e(v) for v in row] for row in rows])


def download(filename,label):
    return f'<a class="download" href="{e(filename)}" download>{e(label)}</a>'


def insight(title,text,links=()):
    evidence = '<p class="data-note">'+' · '.join(links)+'</p>' if links else ''
    return '<article class="insight">'+h3(title)+p(text,'finding')+evidence+'</article>'


def works_table(ident,works,team,topics,offset=0):
    if not works:
        return p('本期该类别未观察到引用。','data-note')
    columns = ['记录编号' if team else '排名','作品 / 原文链接','网站／平台','内容形态']
    if not team:columns.append('台账范围')
    columns += ['引用次数','重复引用','覆盖问题','出现天数']
    rows=[]
    for i,w in enumerate(works,offset+1):
        title=re.sub(r'\s+',' ',w['title']).strip()
        title=topics.get(w['key']) or title[:92]+('…' if len(title)>92 else '')
        row=[i,link(w['url'],title),e(w['site']),e(w['form'])]
        if not team:row.append('指定台账内' if w['matched'] else '台账外')
        rows.append(row+[w[k] for k in ('count','repeat','question_count','days')])
    return table(ident,columns,rows)


def render(d,x,pub,ed,url_to_key):
    doc=html.fromstring((ROOT/'assets/weekly-green.html').read_text(encoding='utf-8'))
    m=d['metrics']; q=m['questions']; n=m['answers']; total=m['all_citations']; r=m['team_r']; u=m['work_records']
    day=date.fromisoformat(d['cutoff'])
    short_date=f'{day.month}月{day.day}日'
    full_date=f'{day.year}年{short_date}'
    label_mode='演示' if ed.get('simulation') else '真实入口'
    brand=ed.get('display_brand') or d['brand']
    title=f'{brand}品牌AI营销监测报告'
    mark='模拟示例 · ' if ed.get('simulation') else ''
    for selector,value in [('//title',title+'｜'+short_date+'周报'),('//aside//strong',d['brand']),
        ('//span[@class="brand-mark"]',brand[0]),('//aside//div[@class="nav-heading"]',d['cutoff']),
        ('//main/header/p',mark+short_date+' · AI营销周报'),('//div[@class="hero"]/p',mark+'AI营销周报 · '+full_date+('演示监测' if mark else '真实入口监测')),
        ('//span[@class="report-brand"]',brand)]:
        doc.xpath(selector)[0].text=value
    def replace(identifier,markup):fragment(doc.get_element_by_id(identifier),markup)
    highlight=ed.get('cover_highlight') or f'{u}个台账作品获得{r}次引用，覆盖{m["covered_questions"]}/{q}道监测题。'
    replace('project-delivery-summary',f'<p class="report-subtitle" id="report-subtitle"><span class="subtitle-part">累计登记发布 <b data-project="published">{len(pub)}</b> 条</span><span class="subtitle-divider" aria-hidden="true"> · </span><span class="subtitle-part">本次监测引用 <b data-project="current-citations">{r}</b> 次</span></p>'+p(highlight,'hero-summary'))
    front='<div id="front-metrics"><div class="metrics">'
    for metric in x['front']:
        k,label,num,den=(metric[v] for v in ('key','label','numerator','denominator'))
        note={'citation':'按实际有效回答统计','visibility':'按可核正文统计','top3':'含明确私立分组前三'}[k]
        if not den:
            note='本期没有可判断推荐位置的回答' if k=='top3' else '本期没有可判断正文的回答'
        front+=f'<div class="metric"><div class="metric-label">{label}</div><div class="num" data-result="{k}" data-numerator="{num}" data-denominator="{den}">{percent(num,den)}</div><p class="rate">{num} / {den} 份回答</p><p class="den">{note}</p></div>'
    front+='</div>'+p(f'整体前三 {x["strict"]} 答，另有 {x["front"][2]["numerator"]-x["strict"]} 答通过明确私立分组进入前三。','metric-definition')+'</div>'
    cards='<div class="metrics hero-metrics" id="hero-cumulative">'
    new_hits=[a for a in x['new'] if a['monitoring_citations']]
    for key,label,unit,note in [
        ('team_r','本轮团队引用','次',f'占大盘全部引用 {percent(r,total)}'),
        ('repeat_r','重复引用','次',f'已计入 {r} 次引用'),
        ('work_records','本轮被引作品','个',f'{len(new_hits)} 个来自台账新增登记' if x['prior_ledger_supplied'] else f'本次采用 {u} 个作品'),
        ('covered_questions','团队内容覆盖问题','题',' · '.join(f'{s["group"]}{s["covered_questions"]}题' for s in x['scenarios']))]:
        cards+=f'<div class="metric"><div class="metric-label">{label}</div><div class="num" data-metric="{key}">{m[key]}<span class="unit">{unit}</span></div><p class="rate">{e(note)}</p></div>'
    entry_text=' / '.join(f'{p["entry"]} {p["answers"]}答' for p in x['entries'])
    replace('report-performance','<h2 class="performance-heading">本轮效果概览</h2>'+p(f'豆包{label_mode} · {q}题 / {n}答 · {entry_text}','performance-meta')+
        front+h3('内容采用情况')+cards+'</div><details class="performance-notes" id="report-scope-note"><summary>统计范围与计数说明</summary>'+
        p(ed.get('scope_note') or f'{full_date}监测，{len(x["missing"])}个题目与入口组合缺测，发布台账共{len(pub)}条。','hero-basis')+'</details>')

    works={w['key']:w for w in d['market_works']}
    answers={a['sample_id']:a for a in d['answers']}
    sections={}
    def set_section(ident,body,default_quote):
        quote=ed.get('quotes',{}).get(ident) or default_quote
        sections[ident]=panel(ident,SECTION_NAMES[ident],body,quote)
    def reviewed_insights(name):
        output=[]
        for item in ed[name]:
            ids=item.get('answer_ids',[])
            keys=item.get('work_keys',[])
            if not (ids or keys):
                raise ValueError('洞察须指向原答或本期来源：'+item['title'])
            unknown=(set(ids)-answers.keys()) | (set(keys)-works.keys())
            if unknown:
                raise ValueError(f'洞察「{item["title"]}」关联了不存在的回答编号或作品键：{sorted(unknown)}')
            refs=[f'<a href="#{e(i)}">{e(answers[i]["question"]+"（"+answers[i]["entry"]+"）")}</a>' for i in ids]
            refs += [link(works[k]['url'],item.get('work_labels',{}).get(k) or re.sub(r'\s+',' ',works[k]['title'])[:75]) for k in keys]
            output.append(insight(item['title'],item['text'],refs))
        return ''.join(output)

    summary=ed['intro']
    body=p(summary.get('lead') or f'{r}次引用来自{u}个已登记作品。')
    body+=h3('为什么选这些问题，为什么发布这些内容')
    for key,label in [('why_questions','为什么选这些问题'),('why_content','为什么这样组织发布'),('next_focus','接下来补哪一步')]:
        body+=insight(summary.get(key+'_title',label),summary[key])
    body+=h3('分业务效果')+simple_table('scenario-results',['业务','原题','有效回答','内容引用率','品牌可见度','前三（含明确分组）','引用次数'],[
        [s['group'],s['questions'],s['answers'],frac(s['citation_answers'],s['answers']),frac(s['visible_answers'],s['visibility_den']),frac(s['top3_answers'],s['top3_den']),s['team_citations']]for s in x['scenarios']])
    body+=h3('分入口效果')+simple_table('entry-results',['入口','有效回答','引用率','可见度','前三（含明确分组）'],[
        [s['entry'],s['answers'],frac(s['citation_answers'],s['answers']),frac(s['visible_answers'],s['visibility_den']),frac(s['top3_answers'],s['top3_den'])]for s in x['entries']])
    if x['missing']:body+=p(f'缺测{len(x["missing"])}个题目与入口组合，指标分母以实际可核算的回答为准。','data-note')
    body+=h3(f'{q}题逐题监测结果')+f'<div class="search-box"><input id="question-search" aria-label="筛选{q}题结果" placeholder="搜索题号或问题"><span id="question-count">{q}题</span></div>'
    body+=p('按两端较好的整体位置排序，括号跳转对应原答；有更靠前的明确私立位置时另标。','data-note')
    body+=table('selected-questions',['题号／业务','原始问题','有效回答','引用台账回答','正文可见回答','前三（含分组）','整体前三','最佳排名'],[
        [e(z['id']+' · '+z['group']),e(z['question']),z['answers'],
         *[f'{z[k]}/{z[den]}' if z[den] else '—' for k,den in [('citation_answers','answers'),('visible_answers','visibility_den'),('top3_answers','top3_den'),('strict_answers','top3_den')]],
         merged_result(z['records'])['html']]for z in x['questions']])
    set_section('summary',body,f'{x["front"][0]["numerator"]}份回答采用台账内容，{x["front"][2]["numerator"]}份把品牌放进整体或明确私立分组前三。')
    hits=[a for a in d['citation_rows'] if a['matched']]
    body=p(f'{u}个作品共被引用{r}次，其中{m["repeat_r"]}次是同一作品首次出现之后的重复引用。')
    if x['prior_ledger_supplied']:
        new_r=sum(a['monitoring_citations'] for a in new_hits)
        body+=p(f'台账新增登记{len(x["new"])}条，{len(new_hits)}个作品已被引用，合计{new_r}次。')
        body+=table('new-ledger-hits',['台账序号','已被引用的新内容','发布平台','引用次数','覆盖问题'],[
            [a['sequence'],link(a['url'],a['topic']),e(a['platform']),a['monitoring_citations'],a['monitoring_questions']]for a in sorted(new_hits,key=lambda a:-a['monitoring_citations'])])
    body+=h3('内容类别')+simple_table('team-types',['内容类别','被引作品记录','引用次数','引用贡献占比'],[
        [kind,sum(w['content_type']==kind for w in d['team_works']),count,percent(count,r)]for kind in KINDS for count in [sum(a['content_type']==kind for a in hits)]] if r else [])
    unclassified = sum(a['content_type'] not in KINDS for a in hits)
    if unclassified:
        body+=p(f'各类占比按全部{r}次团队引用计算，其中{unclassified}次尚无分类依据。','data-note')
    body+=h3('内容信源')+simple_table('team-sources',['内容信源','被引作品记录','引用次数','引用贡献占比'],[
        [site,sum(w['site']==site for w in d['team_works']),count,percent(count,r)]for site,count in Counter(a['site'] for a in hits).most_common()])
    set_section('team',body,f'本期引用覆盖{m["covered_questions"]}道题，按作品统计团队内容的实际采用。')
    topics={url_to_key(a['url']):a['topic'] for a in pub if a['topic']!='未取得选题'}
    for side,key in [('team','team_works'),('market','market_works')]:
        for suffix,kind in zip(('articles','nonarticles'),KINDS):
            ident=side+'-'+suffix
            ws=[w for w in d[key] if w['content_type']==kind]
            body=works_table(ident+'-table',ws if side=='team' else ws[:20],side=='team',topics)
            if side=='market' and len(ws)>20:
                body+=f'<details><summary>展开其余{len(ws)-20}个作品或页面</summary>'+works_table(ident+'-remaining',ws[20:],False,topics,20)+'</details>'
            set_section(ident,body,f'本期{len(ws)}个作品或页面合计获得{sum(w["count"] for w in ws)}次{kind}引用。')
    set_section('team-insights',reviewed_insights('team_insights'),'沿原答回看，哪些发布材料在具体问题里发挥了作用。')
    classified=sum(d['type_totals'][t] for t in KINDS)
    body=p(f'全部{total}次链接引用归并为{len(works)}个作品或页面。团队内容占{percent(r,total)}。')
    body+=simple_table('market-types',['内容类别','不同内容数','引用次数','分类内引用占比'],[
        [kind,sum(w['content_type']==kind for w in works.values()),d['type_totals'][kind],percent(d['type_totals'][kind],classified)]
        for kind in sorted(KINDS,key=lambda k:-d['type_totals'][k])])
    body+=p(f'分类占比按有分类依据的{classified}次计算。大盘总量按全部{total}次计算。','data-note')
    body+=h3('高收录信源 Top 10')+render_source_bars(x['sites'],total)
    missing_keys={a['work_key'] for a in ed['specific_sources']} - works.keys()
    if missing_keys:
        raise ValueError(f'具体信源须使用统计导出的作品键：{sorted(missing_keys)}')
    registry=sorted(ed['specific_sources'],key=lambda a:-works[a['work_key']]['count'])
    body+=h3('具体信源拆解')+table('specific-sources',['具体信源（中文）','引用／问题','信息任务与来源性质','值得补强什么'],[
        [link(w['url'],a['label']),f'{w["count"]}次 / {w["question_count"]}题',e(a['finding']),e(a['action'])]
        for a in registry for w in [works[a['work_key']]]])
    set_section('market',body,'大盘引用可以追到具体页面，核清它在什么问题上提供了什么信息。')
    set_section('market-insights',reviewed_insights('market_insights'),'把高频来源和原答放在一起看，找出可复测的内容机会。')
    def display(k):
        return brand+'（本品牌）' if k==ed['brand_key'] else ed.get('brand_labels',{}).get(k,k)
    body=p(f'使用{short_date}豆包{label_mode}的同一批{n}份有效回答，对照{len(x["competitors"])}个重点品牌。','data-note')
    ds=x['metric_denominators']
    body+=h3('品牌前三推荐率排名 · 从高到低')+simple_table('competitor-metrics',['排名','品牌','前三（含明确分组）','正文可见'],[
        [i if ds['top3'] else '—',display(c['brand']),frac(c['top3'],ds['top3']),frac(c['visible'],ds['visibility'])]
        for i,c in enumerate(x['competitors'],1)])
    body+=h3('品牌相关内容引用排名 · 从高到低')+simple_table('competitor-citation-ranking',['排名','品牌','单品牌内容数','单品牌引用次数','重复引用','多品牌合辑引用（单列）'],[
        [i,display(c['brand']),c['single_works'],c['single_citations'],c['single_repeat'],c['shared_citations']]
        for i,c in enumerate(x['content_rank'],1)])
    body+=p('按原始引用标题字段识别品牌，同作品合并标签，多品牌合辑单列。此榜统计相关内容，团队台账引用按指定链接匹配。','data-note')
    body+=reviewed_insights('competitor_insights')
    set_section('competitors',body,'在同一批回答里核对推荐位置和实际来源，具体差距回到原题与入口。')
    body=simple_table('next-actions',['优先项','要解决的问题','所需证据','下轮验收'],[
        [a[key] for key in ('priority','problem','evidence','validation')] for a in ed['next_actions']])
    set_section('overall-review',body,summary['next_focus'])
    raw=html.fromstring('<div>'+raw_evidence(d)+'</div>')
    for node in raw.xpath('./div[contains(@class,"download-bar")]|./p'):raw.remove(node)
    ix={a['sample_id']:a for a in x['review']}
    for node in raw.xpath('./details'):
        a=ix[node.get('id')]
        node.find('summary').text=f'{a["question_id"]} · {a["entry"]} · {a["question"]} · {a["sample_id"]}'
    body=p(ed.get('scope_note') or d['scope_note'])
    body+='<div id="report-downloads"><div class="download-bar">'+download('report-package.zip','下载报告与数据')+'</div><details id="client-data-downloads"><summary>需要核对时，查看3类明细</summary>'
    for f,label in [(f'{q}题最佳排名.csv','逐题最佳排名'),(f'{len(pub)}条台账命中总表.csv','各发布作品的引用次数'),('竞品内容引用排名.csv','重点品牌相关内容排名')]:
        body+='<p>'+download(f,label)+'</p>'
    body+='</details></div>'
    body+=simple_table('metric-definitions',['指标','分子／分母','定义'],[[a['label'],f'{a["numerator"]}/{a["denominator"]}',a['definition']]for a in x['front']])
    body+=f'<details><summary>查看{len(x["missing"])}个缺测入口及口径</summary>'+simple_table('missing-entries',['题号','问题','缺测入口','原表状态'],[
        [*a.values()]for a in x['missing']])+p('同机构候选合并。补充提及计入可见度，明确私立主列表单列。原答呈现的是模型在本次的表述。','data-note')+'</details>'
    body+=''.join(html.tostring(node,encoding='unicode') for node in raw)
    set_section('evidence',body,'投入、引用与推荐各有依据，每一项成果都可以回到原始记录。')
    platform_counts=Counter(a['platform'] for a in pub)
    body=p(ed.get('publication_note') or f'{len(pub)}条发布记录按原台账序号展示。发布时间取明确的发布字段。')
    body+=f'<div class="search-box"><label for="publication-platform">发布平台</label><select id="publication-platform" aria-label="筛选发布平台"><option value="">全部平台（{len(pub)}条）</option>'+''.join(
        f'<option value="{e(k)}">{e(k)}（{v}条）</option>' for k,v in platform_counts.items())+f'</select><input id="publication-search" aria-label="搜索发布选题" placeholder="搜索选题或台账序号"><span id="publication-count">{len(pub)}条</span></div>'
    body+=table('publication-details',['台账序号','发布平台','选题','发布时间','发布链接'],[
        [a['sequence'],e(a['platform']),e(a['topic']),e(publication_date(a)),link(a['url'],'查看原文')]for a in pub])
    body+='<div class="download-bar">'+download('发布内容明细.csv','下载发布内容明细')+'</div>'
    set_section('published-content',body,'发布平台、选题、时间和原始链接一并保留，可以逐条核对。')
    fragment(doc.xpath('//main/div[@class="dashboard-grid"]')[0],''.join(sections[k] for k in SECTION_NAMES))
    for name in ('competitor-metrics','competitor-citation-ranking'):
        for row in doc.get_element_by_id(name).xpath('./tbody/tr'):
            if '本品牌' in row[1].text_content():
                row.set('data-brand',ed['brand_key'])
                row[1].set('class','featured-brand')
                row[1].set('style','font-weight:600;color:#1f5c45')
    for row,a in zip(doc.get_element_by_id('publication-details').xpath('./tbody/tr'),pub):
        row.set('data-platform',a['platform'])
        row.set('data-sequence',str(a['sequence']))
    apply(doc,x)
    select=doc.get_element_by_id('publication-platform')
    select.set('style','border:1px solid #d3dfcf;border-radius:5px;padding:10px;color:#315d43;background:#fff;max-width:100%')
    script=html.Element('script')
    script.text=JS+'\n'+FILTERS
    doc.find('body').append(script)
    result='<!doctype html>\n'+html.tostring(doc,encoding='unicode',method='html')
    return re.sub(r'href="([^"\n]*)"',lambda z:'href="'+(unquote(z[1]) if ':' not in z[1] and not z[1].startswith('#') else z[1])+'"',result)


def output_reports(inputs,review,editorial,publications,out,workdir):
    from report_engine import canonical_url
    d,x,pub,tags=compute(inputs,review,editorial,publications)
    title=(editorial.get('display_brand') or d['brand'])+'品牌AI营销监测报告'
    name=re.sub(r'[/\\:\x00-\x1f]','-',title)+'-'+d['cutoff'][5:].replace('-','')+'.html'
    out=Path(out).resolve()
    workdir=Path(workdir).resolve()
    if out==workdir or out in workdir.parents or workdir in out.parents:
        raise ValueError('制作目录和交付目录必须独立')
    if out.exists() and any(out.iterdir()):
        raise FileExistsError('为本次周报选择空的交付目录')
    workdir.mkdir(parents=True,exist_ok=True)
    if any(workdir.iterdir()):
        raise FileExistsError('为本次周报选择空的制作目录')
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.weekly-',dir=out.parent) as folder:
        stage=Path(folder)
        source=workdir/'统计'
        exports(d,source)
        for f in source.glob('*.csv'):shutil.copy2(f,stage/f.name)
        for k,doc in [('enriched.json',x),('publication-details.json',pub)]:
            (workdir/k).write_text(json.dumps(doc,ensure_ascii=False,indent=2),encoding='utf-8')
        def csv(filename,rows,headers=None):write_csv(stage/(filename+'.csv'),rows,headers)
        q=len(x['questions'])
        export_merged_rankings(stage/f'{q}题最佳排名.csv',x['questions'])
        csv(f'{q}题监测结果',[{k:v for k,v in a.items() if k!='records'}for a in x['questions']])
        csv('三项指标及口径',x['front'])
        csv('本期缺测入口',x['missing'],['题号','问题','入口','说明'])
        csv(f'{len(pub)}条台账命中总表',[dict(序号=a['sequence'],平台=a['platform'],选题=a['topic'],发布链接=a['url'],本次引用=a['monitoring_citations'],覆盖题数=a['monitoring_questions'])for a in pub])
        csv('发布内容明细',[dict(序号=a['sequence'],平台=a['platform'],选题=a['topic'],发布时间=a['published_at'],页面更新时间=a.get('updated_at',''),发布链接=a['url'],发布字段依据=a.get('published_at_basis',''))for a in pub])
        csv('竞品同样本指标',x['competitors'])
        csv('竞品内容引用排名',x['content_rank'])
        csv('大盘站点引用统计',x['sites'])
        csv('大盘作品引用统计',d['market_works'])
        csv('品牌内容逐作品归类',[dict(作品=w['key'],原始链接=w['url'],代表标题=w['title'],识别品牌='、'.join(sorted(tags[w['key']])),引用次数=w['count'])for w in d['market_works'] if tags[w['key']]])
        a_by_id={a['sample_id']:a for a in d['answers']}
        csv('逐答指标与推荐位置',[dict(a,完整正文=a_by_id[a['sample_id']]['body'])for a in x['review']])
        csv('回答数量核验表',[dict(回答编号=a['sample_id'],题号=a['question_id'],入口=a['entry'],日期=a['date'],原表定位=a['locator'],有效链接引用次数=len(a['citations']))for a in d['answers']])
        if inputs.get('input_files'):csv('原件来源与字段',inputs['input_files'])
        target=stage/name
        target.write_text(render(d,x,pub,editorial,lambda u:canonical_url(u,inputs.get('url_aliases',{}))),encoding='utf-8')
        archive=stage/'report-package.zip'
        with ZipFile(archive,'w',ZIP_DEFLATED)as z:
            for f in [target,*sorted(stage.glob('*.csv'))]:z.write(f,f.name)
        validation=verify(target,source/'analysis.json',workdir/'enriched.json',workdir/'publication-details.json',archive)
        report_manifest={'version':(ROOT/'VERSION').read_text().strip(),'theme':'weekly-green','report':name,'cutoff':d['cutoff'],
            'report_sha256':sha256(target.read_bytes()).hexdigest(),'simulation':bool(editorial.get('simulation')),**validation}
        (stage/'report-manifest.json').write_text(json.dumps(report_manifest,ensure_ascii=False,indent=2),encoding='utf-8')
        if out.exists():out.rmdir()
        stage.rename(out)
    return out/name


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for flag in ('normalized','review','editorial','publications','out','workdir'):
        parser.add_argument('--'+flag,type=Path,required=flag!='publications')
    args=parser.parse_args()
    def load(path):return json.loads(path.read_text(encoding='utf-8-sig'))
    print(output_reports(load(args.normalized),load(args.review),load(args.editorial),
        load(args.publications) if args.publications else [],args.out,args.workdir))


if __name__=='__main__':
    main()
