"""Render verified accounting plus evidence-bound editorial into the locked green/gold skin."""
from pathlib import Path
from html import escape
from urllib.parse import urlsplit
import argparse,base64,hashlib,json,math,re,shutil,zipfile
from collections import Counter, defaultdict
from report_engine import CSV_FILES

ROOT=Path(__file__).resolve().parents[1]
CORE=[('team','团队内容引用统计'),('team-articles','团队高收录作品明细（文章类）'),('team-nonarticles','团队高收录作品明细（非文章类）'),('team-insights','团队数据核心洞察及策略建议'),('market','大盘内容引用统计'),('market-articles','大盘高收录作品明细（文章类）'),('market-nonarticles','大盘高收录作品明细（非文章类）'),('market-insights','大盘数据核心洞察及策略建议')]
STEPS=['高价值意图拆解','深度监测分析','内容策略调优','内容矩阵部署','运营数据回传','复盘迭代']
LABELS=[('team_r','团队累计引用','次'),('repeat_r','首次之后的重复引用','次'),('work_records','被引团队作品','条'),('covered_questions','团队信源覆盖问题','题')]
def e(x):return escape(str(x if x is not None else '未提供'),quote=True)
def pct(n,d):return f'{100*n/d:.2f}%'if d else'无有效分母'
def link(url,text):
    if urlsplit(url).scheme not in('http','https'):raise ValueError('Unsupported external link '+url)
    return f'<a href="{e(url)}" target="_blank" rel="noopener noreferrer">{e(text)} ↗</a>'
def p(x,cls='intro'):return f'<p class="{cls}">{e(x)}</p>'
def table(ident,headers,rows):return '<div class="scroll" tabindex="0" aria-label="数据表格，可横向滚动"><table id="'+e(ident)+'" style="min-width:800px"><thead><tr>'+''.join('<th>'+e(h)+'</th>'for h in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(c)+'</td>'for c in row)+'</tr>'for row in rows)+'</tbody></table></div>'
def panel(ident,title,body,quote=None):return '<section class="panel wide" id="'+ident+'"><div class="panel-heading"><h2>'+e(title)+'</h2></div>'+(p(quote,'section-quote')if quote else'')+body+'</section>'
def evidence_links(item,data):
    refs=item.get('evidence',{})
    answer_ids={a['sample_id'] for a in data['answers']}
    works={w['key']:w for w in data['market_works']}
    locations={a['locator'] for a in data['answers']}
    for row in data['citation_rows']:
        locations.update((row['locator'],row['ledger_locator']))
    locations.discard('')
    requested_ids=refs.get('answer_ids',[])
    requested_works=refs.get('work_keys',[])
    requested_sources=refs.get('source_locators',[])
    if not (requested_ids or requested_works or requested_sources):
        raise ValueError('洞察需要原答、作品或已登记的源记录：'+item['title'])
    if not set(requested_ids)<=answer_ids or not set(requested_works)<=works.keys() or not set(requested_sources)<=locations:
        raise ValueError('洞察引用了无法回查的记录：'+item['title'])
    return (
        ['<a href="#'+e(answer)+'">'+e(answer)+'</a>' for answer in requested_ids]
        +[link(works[key]['url'],works[key]['title']) for key in requested_works]
        +[e(locator) for locator in requested_sources]
    )
def insights(items,data,mode):
    if not items:raise ValueError('Write evidence-bound insights before final rendering.')
    s='<div class="'+('retro-insight-grid'if mode=='overall'else'insight-grid')+'">'
    for item in items:
        references=evidence_links(item,data)
        for key in ['title','finding','meaning','action']:
            if not item.get(key):raise ValueError('Missing insight field: '+key)
        s+='<article class="'+('retro-insight'if mode=='overall'else'insight')+'"><h3>'+e(item['title'])+'</h3>'+p(item['finding'],'finding')+p(item['meaning'],'business-meaning')+'<div class="execution"><b>建议动作</b>'+p(item['action'])+'</div><p class="data-note">查看记录　'+' · '.join(references)+'</p></article>'
    return s+'</div>'

def chart(ident,title,values,labels,baseline=None):
    if not values:return''
    points=([baseline]+values)if baseline is not None else values[:]
    names=(['历史参照']+labels)if baseline is not None else labels[:]
    top=max([float(x)for x in points if x is not None]+[1]);width=650;height=240;left=55;right=28;bottom=48
    coords=[];svg=''
    for i,v in enumerate(points):
        x=left+(width-left-right)*(i/max(1,len(points)-1));y=25+(height-bottom-25)*(1-(v or 0)/top)
        if v is not None:coords.append((x,y,i))
        svg+=f'<text x="{x:.1f}" y="{height-17}" text-anchor="middle" fill="#64806a" font-size="11">{e(names[i])}</text>'
    for n in range(5):
        y=25+n*(height-bottom-25)/4;v=top*(1-n/4)
        svg+=f'<line x1="{left}" x2="{width-right}" y1="{y}" y2="{y}" stroke="#e2e9dd"/><text x="43" y="{y+4}" text-anchor="end" fill="#76866d" font-size="11">{v:.0f}</text>'
    segments=[];current=[];previous=None
    for x,y,i in coords:
        if baseline is not None and i==0:continue
        if previous is not None and i!=previous+1:segments.append(current);current=[]
        current.append((x,y));previous=i
    if current:segments.append(current)
    for connected in segments:svg+='<polyline points="'+' '.join(f'{x:.1f},{y:.1f}'for x,y in connected)+'" fill="none" stroke="#27684b" stroke-width="2.5"/>'
    for x,y,i in coords:
        fill='#fff'if baseline is not None and i==0 else'#a98b46'
        svg+=f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{fill}" stroke="#56745a"/><text x="{x:.1f}" y="{y-10:.1f}" text-anchor="middle" fill="#285a3e" font-size="12">{e(points[i])}</text>'
    return f'<figure class="trend-figure" id="{ident}" data-values="{e(json.dumps(points))}"><figcaption>{e(title)}</figcaption><svg viewBox="0 0 650 240" style="width:100%;height:auto" role="img" aria-label="{e(title)}">{svg}</svg></figure>'

def accounting(data,mode='overall'):
    baseline=data.get('baseline')
    snapshots=data['snapshots']
    labels=[stage['label']+'累计' for stage in snapshots]
    fields=[
        ('team_r','团队累计引用','trend-cumulative-r'),
        ('work_records','被引团队作品累计记录','trend-cumulative-u'),
    ]
    if mode=='stage':
        fields += [
            ('repeat_r','首次之后的重复引用','trend-cumulative-repeat'),
            ('covered_questions','团队信源覆盖问题','trend-cumulative-q'),
        ]
    body=''
    if baseline:
        baselines={
            'independent_pretest':'独立前测',
            'legacy_content_same_sample':'同批样本旧内容组',
            'historical_other_questions':'历史其他题组',
        }
        kind=baseline.get('kind')
        if kind not in baselines or not baseline.get('source') or not baseline.get('label'):
            raise ValueError('历史参照需要类型、名称和原件来源。')
        baseline_metrics=baseline.get('metrics',{})
        body+='<h3>历史参照</h3>'+p(baselines[kind]+' · '+baseline['label']+' · '+baseline['source'],'data-note')
        values=[(title,str(baseline_metrics[key])) for key,title,_ in fields if baseline_metrics.get(key) is not None]
        if baseline.get('answer_count') is not None:
            values.append(('独立回答数',str(baseline['answer_count'])))
        if values:
            body+=table('historical-baseline',['指标','历史参照值'],[[e(k),e(v)] for k,v in values])
    else:
        body+=p('本次未取得历史参照。以下展示已取得的阶段累计记录。','data-note')

    body+='<h3>各阶段累计数据对比</h3>'
    rows=[['独立豆包回答',*[str(stage['answers']) for stage in snapshots]],
          ['全部引用',*[str(stage['all_citations']) for stage in snapshots]]]
    rows += [[title,*[str(stage[key]) for stage in snapshots]] for key,title,_ in fields]
    body+=table('monitoring-comparison',['指标',*labels],rows)
    body+='<div class="'+('comparison-chart-grid' if mode=='stage' else 'trend-grid')+'">'
    for key,title,ident in fields:
        body+=chart(ident,title,[stage[key] for stage in snapshots],labels)
    body+='</div>'
    return body+p('各阶段统计到各自截止日。作品按期内识别并跨期累加，同一作品再次被引计入当期。','data-note')

def work_table(ident,works,team):
    headers=['记录编号'if team else'排名','作品 / 原文链接','网站／平台','内容形态']+(['台账范围']if not team else[])+['累计引用','重复引用','覆盖问题','出现天数']+(['引用日期及次数']if team else[])
    rows=[]
    for i,w in enumerate(works,1):
        row=[str(i),link(w['url'],w['title']),e(w['site']),e(w['form'])]
        if not team:row.append('指定台账内'if w['matched']else'台账外')
        row += [str(w[k])for k in ['count','repeat','question_count','days']]
        if team:row.append(e(' · '.join(k+'：'+str(v)for k,v in w['dates'].items())))
        rows.append(row)
    return table(ident,headers,rows)if rows else p('本次该类别未观察到符合范围的引用。','data-note')

def core_panels(data,editorial,mode):
    result=[];mr=data['metrics'];rows=data['citation_rows'];matched=[r for r in rows if r['matched']]
    site_counts=Counter(r['site'] for r in rows)
    for ident,title in CORE:
        if ident=='team':
            counts={t:sum(r['content_type']==t for r in matched)for t in ['文章类','非文章类','待核类型']}
            body=p(data['scope_note'],'data-note')
            sites=Counter(r['site'] for r in matched)
            body+=table('team-sources',['内容信源','被引作品记录','累计引用','引用贡献占比'],
                [[e(site),str(sum(w['site']==site for w in data['team_works'])),str(sites[site]),pct(sites[site],mr['team_r'])]
                 for site in sorted(sites,key=lambda site:(-sites[site],site))])
            body+='<h3>文章类与非文章类构成</h3>'+table('team-types',['内容类别','被引作品记录','累计引用','引用贡献占比'],[[e(t),str(sum(w['content_type']==t for w in data['team_works'])),str(n),pct(n,mr['team_r'])]for t,n in counts.items()])
        elif ident.startswith('team-')and ident.endswith(('articles','nonarticles')):
            kind='非文章类'if ident.endswith('nonarticles')else'文章类'
            body=work_table(ident+'-table',[w for w in data['team_works']if w['content_type']==kind],True)
        elif ident=='team-insights':
            body=insights(editorial['team_insights'],data,mode)
            if mode=='stage':
                body+='<h3>原题的团队内容引用覆盖</h3>'+table('question-coverage',
                    ['原题编号','监测问题','独立回答','台账匹配引用','命中回答'],
                    [[e(q['id']),e(q['question']),str(q['answers']),str(q['citations']),str(q['covered_answers'])]
                     for q in data['questions']])
        elif ident=='market':
            body='<h3>内容类别构成</h3>'+table('market-types',['内容类别','不同内容数','累计引用','引用贡献占比'],[[e(t),str(sum(w['content_type']==t for w in data['market_works'])),str(n),pct(n,mr['all_citations'])]for t,n in data['type_totals'].items()])
            sites=sorted(site_counts,key=lambda name:(-site_counts[name],name))[:10]
            body+='<h3>高收录信源 Top 10</h3>'+table('sources-top10',['排名','网站／平台','累计引用','贡献占比'],
                [[str(i),e(name),str(site_counts[name]),pct(site_counts[name],mr['all_citations'])] for i,name in enumerate(sites,1)])
        elif ident.startswith('market-')and ident.endswith(('articles','nonarticles')):
            kind='非文章类'if ident.endswith('nonarticles')else'文章类'
            body=work_table(ident+'-table',[w for w in data['market_works']if w['content_type']==kind],False)
        else:body=insights(editorial['market_insights'],data,mode)
        result.append((ident,title,body))
    return result

def intent_review(data,editorial):
    entries=editorial.get('question_intents',[]);questions={q['id']:q['question']for q in data['questions']}
    if {x['question_id']for x in entries}!=set(questions):raise ValueError('Map every original question to its actual intent and content directions.')
    b=p('从问题到意图，再把内容布局展开。','section-quote')+'<div class="intent-review-grid">'
    for entry in entries:
        q=questions[entry['question_id']]
        b+='<article class="intent-review-item"><p class="intent-original-label">'+e(entry['question_id'])+' · 原始问题</p><h3>'+e(q)+'</h3>'+p('意图索引','intent-label')+p(entry['intent'],'intent-index')+p('内容拆解方向','intent-label')+'<ul class="intent-direction-list">'+''.join('<li>'+e(x)+'</li>'for x in entry.get('directions',[]))+'</ul></article>'
    return b+'</div>'

def value_panel(data,editorial,mode):
    v=editorial.get('value',{});b=p(v.get('lead',editorial['lead']))
    s=data['snapshots'];base=data.get('baseline');labels=[x['label']for x in s]
    b+='<div class="trend-grid value-chart-pair" id="value-chart-pair">'
    comparable=base and set(base.get('question_ids',[]))=={q['id']for q in data['questions']}
    b+=chart('trend-preentry-presence','台账引用覆盖：历史参照与阶段累计',[x['covered_questions']for x in s],labels,base.get('metrics',{}).get('covered_questions')if comparable else None)
    ids=set(data.get('tag_question_ids',[]))
    if ids:
        if not ids<={q['id']for q in data['questions']}:raise ValueError('Tag scenario refers to unknown questions')
        rates=[];denominators=[]
        for sp in s:
            aa=[a for a in data['answers']if a['phase_id']==sp['id']and a['question_id']in ids]
            valid=aa and all(a['body']is not None for a in aa)and {a['question_id']for a in aa}==ids
            n=sum(any(name in(a['body']or'')for name in data.get('brand_aliases',[data['brand']]))for a in aa)if valid else None
            rates.append(round(100*n/len(aa),2)if valid else None)
            denominators.append(sp['label']+'：'+str(n)+'/'+str(len(aa))if valid else sp['label']+'：固定题集或正文缺失')
        b+=chart('trend-tag-mentions',editorial.get('campaign_tag','目标标签')+'选择场景：正文提及率',rates,labels)
    b+='</div>'
    if ids:b+=p('；'.join(denominators),'data-note')
    b+=p('引用覆盖以原题为分母；标签场景按固定问题集的实际当期回答数计算，属于限定场景观察。','data-note')
    for item in v.get('tag_evidence',[]):
        a=next((a for a in data['answers']if a['sample_id']==item['answer_id']),None)
        if not a or not a['body']or item['quote']not in a['body']:raise ValueError('Tag excerpt must be verbatim in its cited raw answer.')
        b+='<div class="tag-evidence-group"><h4>'+e(item['title'])+'</h4><blockquote>'+e(item['quote'])+'</blockquote>'+p(item['meaning'],'tag-meaning')+p(a['sample_id']+' · '+a['question'],'data-note')+'</div>'
    if not v.get('tag_evidence'):b+=p('当前没有可核对的标签原答摘录，标签变化结论暂不作出。','data-note')
    return b

def next_panel(editorial):
    plan=editorial.get('next',{})
    if not plan.get('lead')or not plan.get('labels')or not plan.get('questions'):raise ValueError('Overall review requires the supplied next-stage label/evidence and question plan.')
    b=p(plan['lead'],'section-quote')+'<h3>核心标签，各自用什么材料支撑</h3>'
    if plan.get('overview_image'):
        image=Path(plan['overview_image']);mime='image/png'if image.suffix.lower()=='.png'else'image/jpeg'
        if image.suffix.lower()not in('.png','.jpg','.jpeg'):raise ValueError('Use a local PNG/JPEG overview image.')
        b+='<div id="three-label-overview-image" class="strategy-overview-image"><img style="display:block;width:100%;height:auto" alt="核心标签与证据链" src="data:'+mime+';base64,'+base64.b64encode(image.read_bytes()).decode()+'"/></div>'
    b+='<div class="label-evidence-grid">'
    for label in plan['labels']:
        if not label.get('evidence'):raise ValueError('Each strategic label needs concrete evidence materials.')
        b+='<article class="label-evidence-card"><h4>'+e(label['name'])+'</h4>'+p(label['role'],'label-role')+'<dl class="label-evidence-list">'+''.join('<div><dt>'+e(x['title'])+'</dt><dd>'+e(x['record'])+'</dd></div>'for x in label['evidence'])+'</dl></article>'
    b+='</div>'+p(plan.get('scope_note','适用范围以本次已确认品牌资料为准。'),'data-note')
    b+='<h3>同一客户的过程记录，形成多维佐证</h3>'+p(plan.get('evidence_chain','将同一案例的执行、服务与调整记录关联，标明时间、适用对象及结果。'))
    b+='<h3>下一阶段问题与意图布局</h3><div class="intent-review-grid" id="next-question-index">'
    for i,q in enumerate(plan['questions'],1):
        b+='<article class="intent-review-item next-question-item"><p class="intent-original-label">'+str(i).zfill(2)+'</p><h3>'+e(q['question'])+'</h3>'+p('意图索引','intent-label')+'<ul class="intent-direction-list">'+''.join('<li>'+e(x)+'</li>'for x in q['intents'])+'</ul></article>'
    b+='</div>'+p('本节为下一阶段规划，未计入本轮回答、问题和引用成果。','data-note')
    actions=plan.get('actions',[])
    if len(actions)!=6 or [x['step']for x in actions]!=STEPS:raise ValueError('Use the six agreed implementation steps in order.')
    b+='<div id="next-execution-loop"><h3>落地打法：从高价值意图到运营回传，形成持续迭代闭环</h3>'+p('每一轮部署，都承接上一轮的数据判断。','execution-loop-lead')+'<ol class="execution-loop-steps">'+''.join('<li><span>'+str(i).zfill(2)+'</span><b>'+e(x)+'</b></li>'for i,x in enumerate(STEPS,1))+'</ol>'
    b+=table('next-delivery-plan',['推进环节','关键动作与打法','阶段产出与下一步'],[[e(x['step']),e(x['action']),e(x['handoff'])]for x in actions])+'</div>'
    return b

def raw_evidence(data):
    references=defaultdict(list)
    sources=defaultdict(list)
    for row in data['citation_rows']:
        references[row['sample_id']].append(row)
        sources[row['site']].append(row)
    b=p('指定台账以经核验的 URL 或作品 ID 匹配。再次引用已经计入累计。','data-note')
    b+=''.join(p(warning,'data-note') for warning in data['warnings'])
    b+='<h3>豆包原始数据源复核</h3>'+table('source-audit',
        ['阶段','截止日','豆包回答','有效引用','台账匹配引用'],
        [[e(phase['label']),e(phase['end']),str(phase['period']['answers']),
          str(phase['period']['all_citations']),str(phase['period']['team_r'])] for phase in data['snapshots']])
    b+='<h3>全信源归并统计</h3>'+table('all-sources',
        ['信源','累计引用','不同内容','覆盖回答','覆盖问题'],
        [[e(site),str(len(rows)),str(len({r['work_key'] for r in rows})),
          str(len({r['sample_id'] for r in rows})),str(len({r['question_id'] for r in rows}))]
         for site,rows in sorted(sources.items(),key=lambda pair:(-len(pair[1]),pair[0]))])
    unknown=[work for work in data['market_works'] if work['content_type']=='待核类型']
    if unknown:
        b+='<h3>页面类型待核记录</h3>'+table('unknown-types',['原始标题 / 链接','信源','累计引用'],
            [[link(work['url'],work['title']),e(work['site']),str(work['count'])] for work in unknown])
    b+='<h3>下载同维度明细</h3><div class="download-bar">'+''.join(
        '<a class="download" href="'+e(name)+'" download>'+e(name.removesuffix('.csv'))+'</a>' for name in CSV_FILES)+'</div>'
    b+='<h3>全部豆包原始回答与引用明细</h3><input id="answer-search" aria-label="筛选原始回答" placeholder="搜索原题、正文或回答编号"/><span id="answer-count"></span>'
    for answer in data['answers']:
        sample=answer['sample_id']
        b+='<details class="answer-card" id="'+e(sample)+'"><summary>'+e(sample+' · '+answer['date']+' · '+answer['question'])+'</summary><div class="answer-inner">'
        b+=p(answer['locator'],'data-note')+'<pre class="body-text">'+e(answer['body'] if answer['body'] is not None else '原始文件未提供正文')+'</pre>'
        accepted={row.get('citation_index',position):row for position,row in enumerate(references[sample])}
        rows=[]
        for index,citation in enumerate(answer.get('citations',[])):
            location=citation.get('locator') or answer['locator']+f'/citations/{index}'
            row=accepted.get(index)
            title=citation.get('title') or citation.get('url') or '未取得原始标题'
            if row:
                rows.append([link(row['url'],title),e(row['site']),'是' if row['matched'] else '否',e(location)])
            else:
                rows.append([e(title)+'<br>'+e(citation.get('url')),e(citation.get('site')),'地址待核，未计入',e(location)])
        b+=table('citations-'+sample,['原始引用 / URL','网站／平台','台账匹配','源记录'],rows)+'</div></details>'
    return b

JS="""document.getElementById('print')?.addEventListener('click',()=>window.print());
const search=document.getElementById('answer-search');search?.addEventListener('input',()=>{let n=0;document.querySelectorAll('.answer-card').forEach(c=>{c.hidden=!c.textContent.toLowerCase().includes(search.value.trim().toLowerCase());if(!c.hidden)n++;});document.getElementById('answer-count').textContent='显示 '+n+' 次回答';});
const nav=[...document.querySelectorAll('.sidebar nav a')];const obs=new IntersectionObserver(es=>es.filter(e=>e.isIntersecting).forEach(e=>nav.forEach(a=>a.classList.toggle('active',a.getAttribute('href')==='#'+e.target.id))),{rootMargin:'-10% 0px -70% 0px'});document.querySelectorAll('section.panel').forEach(s=>obs.observe(s));
function reveal(){let x=document.getElementById(decodeURIComponent(location.hash.slice(1)));if(x){if(x.classList.contains('answer-card')&&search){search.value='';search.dispatchEvent(new Event('input'));}for(let p=x;p;p=p.parentElement)if(p.tagName==='DETAILS')p.open=true;}}window.addEventListener('hashchange',reveal);reveal();"""

def render(data,ed,mode):
    if not ed.get('headline')or not ed.get('lead'):raise ValueError('Provide an outcome-led headline and source-supported lead.')
    m=data['metrics'];title=data['brand']+('整体复盘报告'if mode=='overall'else'阶段累计监测报告')
    sections=[]
    if mode=='stage':
        mini=[str(m['covered_answers'])+'/'+str(m['answers'])+'次回答引用台账作品',str(m['all_days_works'])+'条作品在'+str(m['sample_days'])+'个监测日均被引用',str(m['top5_citations'])+'次来自前5条实际作品',str(m['first_brand_answers'])+'/'+str(m['answers'])+'次首位提及品牌'if m['first_brand_answers']is not None else'首位提及记录未取得']
        body=p(ed['lead'],'section-quote')+'<div class="mini-stats">'+''.join('<span>'+e(x)+'</span>'for x in mini)+'</div>'+p('首位提及是正文中的出现顺序，不等于首推。','data-note')+accounting(data,mode)
        sections.append(('summary','本轮成果',body))
    else:
        sections=[('overview','整体复盘与累计成果',p(ed['lead'],'section-quote')),
                  ('question-review',f"{len(data['questions'])}个问题回顾与意图拆解索引",intent_review(data,ed)),
                  ('value','项目价值与核心标签变化',value_panel(data,ed,mode)),
                  ('trends','入企前与各阶段数据趋势'if data.get('baseline',{} )and data['baseline']['kind']=='independent_pretest'else'历史参照与各阶段累计趋势'if data.get('baseline')else'各阶段累计数据趋势',accounting(data))]
    sections+=core_panels(data,ed,mode)
    sections.append(('next','下一阶段策略与执行计划',next_panel(ed))if mode=='overall'else('evidence','数据口径与完整证据',raw_evidence(data)))
    profile=json.loads((ROOT/'assets/profile.json').read_text(encoding='utf-8'))
    css_bytes=(ROOT/'assets/report.css').read_bytes()
    if hashlib.sha256(css_bytes).hexdigest()!=profile['css_sha256']:
        raise ValueError('安装目录样式与锁定母版不一致')
    css=css_bytes.decode('utf-8')
    nav=''.join('<a href="#'+ident+'"><span>'+e(name)+'</span></a>'for ident,name,_ in sections)
    simulated=ed.get('simulation',False)
    if type(simulated) is not bool:
        raise ValueError('simulation 需要使用 true 或 false。')
    notice=p('模拟演示 · 本页问答、引用与数值为教学合成记录。','hero-basis') if simulated else ''
    hero='<div class="hero"><p class="eyebrow">'+e(data['brand']+' · 豆包 · 累计截至'+data['cutoff'])+'</p><h2>'+e(ed['headline'])+'</h2>'+p(ed['lead'],'hero-subtitle')+notice+'<h3 class="hero-metrics-title">累计监测成果</h3><div class="metrics hero-metrics" id="hero-cumulative">'
    for key,label,unit in LABELS:
        hero+='<div class="metric"><div class="metric-label">'+e(label)+'</div><div class="num" data-metric="'+key+'">'+str(m[key])+'<span class="unit">'+unit+'</span></div>'
        if mode=='stage':
            note={'team_r':'占豆包全部引用'+pct(m['team_r'],m['all_citations']),'repeat_r':pct(m['repeat_r'],m['team_r']),'work_records':'按期内识别、跨期累加','covered_questions':str(m['covered_questions'])+' / '+str(m['questions'])}[key]
            hero+=p(note,'rate')
        hero+='</div>'
    hero+='</div>'+p(data['scope_note'],'hero-basis')+'</div>'
    body=''.join(panel(*section)for section in sections)
    return '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"/><meta name="viewport" content="width=device-width,initial-scale=1"/><meta name="robots" content="noindex,nofollow"/><title>'+e(title)+'</title><style>'+css+'</style></head><body><aside class="sidebar"><div class="sidebar-brand"><span class="brand-mark">'+e(data['brand'][:1])+'</span><div><strong>'+e(data['brand'])+'</strong><span>豆包内容引用监测</span></div></div><div class="nav-heading">'+e(data['cutoff'])+'</div><nav aria-label="报告目录">'+nav+'</nav></aside><main><header class="page-header"><h1>'+e(title)+'</h1><button id="print">打印报告</button></header>'+hero+'<div class="dashboard-grid">'+body+'</div></main><script>'+JS+'</script></body></html>',[x[0]for x in sections]

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--analysis',required=True);ap.add_argument('--editorial',required=True);ap.add_argument('--out',required=True);a=ap.parse_args()
    profile=json.loads((ROOT/'assets/profile.json').read_text());mode=profile['mode']
    source=Path(a.analysis);data=json.loads(source.read_text());ed=json.loads(Path(a.editorial).read_text());out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    result,sections=render(data,ed,mode);target=out/'report.html';target.write_text(result,encoding='utf-8')
    for name in CSV_FILES:
        shutil.copy2(source.parent/name,out/name)
    manifest={'simulation':ed.get('simulation',False),'mode':mode,'brand':data['brand'],'cutoff':data['cutoff'],'sections':sections,'hero_metrics':{k:data['metrics'][k]for k,_,_ in LABELS},'css_sha256':hashlib.sha256((ROOT/'assets/report.css').read_bytes()).hexdigest(),'report_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'baseline_present':bool(data.get('baseline')),'browser_visual_check_performed':False,'scope_note':data['scope_note']}
    (out/'report-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
    with zipfile.ZipFile(out/'report-package.zip','w',zipfile.ZIP_DEFLATED)as z:
        for pth in [target,*(out/name for name in CSV_FILES)]:z.write(pth,pth.name)
    print(target)
if __name__=='__main__':main()
