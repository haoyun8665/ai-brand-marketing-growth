"""Offline citation accounting. No network, platform sampling, or publishing."""
from pathlib import Path
from collections import Counter,defaultdict
from urllib.parse import urlsplit,urlunsplit,parse_qsl,urlencode,unquote
import argparse,csv,hashlib,json,re
from datetime import date

TYPES=('文章类','非文章类','待核类型')
CSV_FILES=('引用逐条比对.csv','大盘引用分类.csv','被引作品记录.csv','成果指标.csv','问题覆盖.csv','原始数据源复核.csv','首位提及原答.csv')

def iso_day(value):
    try:
        if not isinstance(value, str) or date.fromisoformat(value).isoformat()!=value:
            raise ValueError
    except ValueError:
        raise ValueError(f'日期须为 YYYY-MM-DD，收到 {value!r}') from None
    return value

def canonical_url(value,aliases=None):
    value=str(value or '').strip()
    if aliases and value in aliases:value=aliases[value]
    p=urlsplit(value)
    if p.scheme not in ('http','https') or not p.hostname:raise ValueError('Invalid citation URL: '+value)
    host=p.hostname.lower();path=unquote(p.path)
    if any(host==h or host.endswith('.'+h)for h in ('douyin.com','iesdouyin.com')):
        m=re.fullmatch(r'/(?:share/)?(?:video|note)/(\d+)/?',path)
        if m:return 'dy:'+m[1]
    if host=='sohu.com' or host.endswith('.sohu.com'):
        m=re.search(r'/a/(\d+)',path)
        if m:return 'sohu:'+m[1]
    if host=='163.com' or host.endswith('.163.com'):
        m=re.search(r'/(?:article|news/a)/([A-Za-z0-9]+)',path)
        if m:return 'netease:'+m[1].upper()
    if host.startswith('www.'):host=host[4:]
    query=[(k,v)for k,v in parse_qsl(p.query,keep_blank_values=True)if not k.lower().startswith('utm_')and k.lower()not in('spm','share_token','share_app_id')]
    return urlunsplit(('',host,path.rstrip('/')or'/',urlencode(sorted(query)),''))

def platform(value):
    v=str(value or '').strip().upper()
    return 'DOUBAO'if v in('豆包','DOUBAO')else v

def classify(row):
    kind=row.get('content_type','待核类型')
    if kind not in TYPES:raise ValueError('content_type must use '+str(TYPES))
    return kind

def ratio(n,d):return round(100*n/d,6)if d else None
def brief(answers,rows):
    matched=[r for r in rows if r['matched']]
    work_records={(r['phase_id'],r['work_key'])for r in matched}
    body_known=[a for a in answers if a.get('body')is not None]
    return {'answers':len(answers),'all_citations':len(rows),'team_r':len(matched),'work_records':len(work_records),
            'repeat_r':len(matched)-len(work_records),'covered_questions':len({r['question_id']for r in matched}),
            'questions':len({a['question_id']for a in answers}),'covered_answers':len({r['sample_id']for r in matched}),
            'sample_days':len({a['date']for a in answers}),'share_pct':ratio(len(matched),len(rows)),
            'repeat_pct':ratio(len(matched)-len(work_records),len(matched)),
            'coverage_pct':ratio(len({r['question_id']for r in matched}),len({a['question_id']for a in answers})),
            'body_available_answers':len(body_known)}

def group_works(rows,period_records=False):
    groups=defaultdict(list)
    for r in rows:groups[(r['phase_id'],r['work_key'])if period_records else r['work_key']].append(r)
    result=[]
    for key,group in groups.items():
        first=group[0];kinds={r['content_type']for r in group}
        result.append({'key':first['work_key'],'phase_id':first['phase_id']if period_records else None,'title':first['title'],
          'url':first['url'],'site':first['site'],'content_type':next(iter(kinds))if len(kinds)==1 else'待核类型',
          'form':first['form'],'count':len(group),'repeat':len(group)-1,
          'question_count':len({r['question_id']for r in group}),'answer_count':len({r['sample_id']for r in group}),
          'days':len({r['date']for r in group}),'dates':dict(sorted(Counter(r['date']for r in group).items())),
          'sample_ids':list(dict.fromkeys(r['sample_id']for r in group)),
          'scope_note':first['scope_note'],'matched':any(r['matched']for r in group)})
    return sorted(result,key=lambda x:(-x['count'],x['key'],x['phase_id']or''))

def analyze(data,source_label='normalized.json'):
    if platform(data.get('platform','DOUBAO'))!='DOUBAO':raise ValueError('This skill profile is Doubao-only; do not mix denominators.')
    if not data.get('brand'):raise ValueError('brand is required')
    if not isinstance(data.get('ledger'),list):
        raise ValueError('缺少指定发布台账。确认没有发布记录时，请提供空台账和范围说明。')
    if not data['ledger'] and not data.get('scope_note'):
        raise ValueError('空台账需要说明核实范围。')
    aliases=data.get('url_aliases',{});ledger={};warnings=[];excluded_records=[]
    for index,item in enumerate(data.get('ledger',[])):
        if 'in_scope'not in item:raise ValueError('Every ledger item needs explicit in_scope.')
        if not isinstance(item['in_scope'],bool):raise ValueError('in_scope must be boolean')
        if item.get('publisher_role')=='third_party_mentions'and item['in_scope']and not data.get('expanded_scope_confirmed'):
            raise ValueError('Including third-party mentions requires expanded_scope_confirmed.')
        key=canonical_url(item['url'],aliases)
        item=dict(item,work_key=key,locator=item.get('locator') or f'{source_label}#/ledger/{index}')
        if key in ledger and ledger[key]['in_scope']!=item['in_scope']:raise ValueError('Conflicting ledger scope: '+key)
        ledger.setdefault(key,item)
    questions={q['id']:q['text']for q in data.get('questions',[])}
    if not questions or len(questions)!=len(data['questions']):raise ValueError('Provide unique original question IDs and exact text.')
    phases=data.get('phases',[])
    if not phases or len({p['id']for p in phases})!=len(phases):raise ValueError('Provide unique ordered phases.')
    ends=[iso_day(p['end']) for p in phases]
    if ends!=sorted(ends):raise ValueError('Phases must be ordered by their actual cutoff dates.')
    cutoff=iso_day(data.get('cutoff',ends[-1]));answers=[];rows=[];seen={};excluded=Counter();phase_meta=[]
    def record_exclusion(reason, phase_id, sample, locator, kept=None):
        excluded[reason]+=1
        entry={'reason':reason,'phase_id':phase_id,'sample_id':sample,'locator':locator}
        if kept is not None:
            entry['kept_locator']=kept
        excluded_records.append(entry)
    for pi,phase in enumerate(phases):
        phase_meta.append({'id':phase['id'],'label':phase['label'],'end':phase['end']})
        for ai,original in enumerate(phase.get('answers',[])):
            a=dict(original)
            if not a.get('platform'):raise ValueError('A platform field is required on every answer.')
            source=a.get('locator') or f'{source_label}#/phases/{pi}/answers/{ai}'
            sample=a.get('sample_id')
            if not a['platform'].strip():raise ValueError('A platform field is required on every answer.')
            a['platform']=platform(a['platform'])
            if a['platform']!='DOUBAO':
                record_exclusion('other_platform_answers',phase['id'],sample,source)
                continue
            iso_day(a['date'])
            if a['date']>cutoff:
                record_exclusion('after_cutoff_answers',phase['id'],sample,source)
                continue
            if a['date']>phase['end']:raise ValueError('Answer falls after its phase cutoff: '+a['sample_id'])
            if a['question_id']not in questions:raise ValueError('Unknown original question ID: '+a['question_id'])
            if not a.get('sample_id'):raise ValueError('A stable sample_id is required; a citation row is not an answer.')
            a.setdefault('body',None)
            a.setdefault('entry','未标注')
            semantic={k:v for k,v in a.items()if k!='locator'}
            semantic['citations']=[{k:v for k,v in c.items()if k!='locator'}for c in a.get('citations',[])]
            fingerprint=hashlib.sha256(json.dumps(semantic,ensure_ascii=False,sort_keys=True).encode()).hexdigest()
            if a['sample_id']in seen:
                old_phase,old_fp,kept=seen[a['sample_id']]
                if old_fp!=fingerprint:
                    raise ValueError(f'同一回答 ID 内容冲突：{sample}。核对 {kept} 与 {source}。')
                reason='overlapping_snapshot_answers' if old_phase!=phase['id'] else 'duplicate_export_answers'
                record_exclusion(reason,phase['id'],sample,source,kept)
                continue
            seen[a['sample_id']]=(phase['id'],fingerprint,source)
            a.update(phase_id=phase['id'],question=questions[a['question_id']])
            a['locator']=source
            answers.append(a)
            for ci,c in enumerate(a.get('citations',[])):
                location=c.get('locator') or source+f'/citations/{ci}'
                raw_url=c.get('url')
                try:
                    canonical_url(raw_url)
                    key=canonical_url(raw_url,aliases)
                except (TypeError,ValueError):
                    record_exclusion('invalid_citation_rows',phase['id'],sample,location)
                    continue
                l=ledger.get(key);matched=bool(l and l['in_scope'])
                meta=l if matched else c
                rows.append({'phase_id':phase['id'],'sample_id':a['sample_id'],'date':a['date'],'entry':a['entry'],
                  'question_id':a['question_id'],'question':a['question'],'work_key':key,'url':c['url'],
                  'title':(meta.get('title')or c.get('title')or c['url']),
                  'citation_index':ci,'source_title':c.get('title') or c['url'],
                  'site':meta.get('site')or c.get('site')or urlsplit(c['url']).hostname,
                  'content_type':classify(meta),'form':meta.get('form','类型待核'),
                  'matched':matched,'scope_note':meta.get('scope_note',data.get('scope_note','指定台账URL／作品ID匹配范围'))if matched else'台账外',
                  'ledger_locator':l['locator'] if l else '',
                  'locator':location})
    if not answers:raise ValueError('No eligible Doubao answers; do not render a zero-data success report.')
    phase_meta=[p for p in phase_meta if p['end']<=cutoff or any(a['phase_id']==p['id']for a in answers)]
    snapshots=[]
    for i,p in enumerate(phase_meta):
        eligible={x['id']for x in phase_meta[:i+1]};aa=[a for a in answers if a['phase_id']in eligible];rr=[r for r in rows if r['phase_id']in eligible]
        snap=dict(p,**brief(aa,rr),period=brief([a for a in aa if a['phase_id']==p['id']],[r for r in rr if r['phase_id']==p['id']]))
        snap['sampled_questions']=snap['questions'];snap['questions']=len(questions);snap['coverage_pct']=ratio(snap['covered_questions'],len(questions))
        snapshots.append(snap)
    matched=[r for r in rows if r['matched']];works=group_works(matched,True);actual=group_works(matched);market=group_works(rows)
    metrics=brief(answers,rows);metrics['sampled_questions']=metrics['questions'];metrics['questions']=len(questions)
    metrics['coverage_pct']=ratio(metrics['covered_questions'],len(questions));all_days={a['date']for a in answers}
    brand_names=list(dict.fromkeys([data['brand'],*data.get('brand_aliases',[])]))
    metrics.update(top5_citations=sum(w['count']for w in actual[:5]),all_days_works=sum(set(w['dates'])==all_days for w in actual),
                   unique_work_audit_only=len(actual),mentioned_answers=sum(any(name in(a.get('body')or'')for name in brand_names)for a in answers)if all(a.get('body')is not None for a in answers)else None,
                   first_brand_answers=sum(a.get('first_brand')==data['brand']for a in answers)if all('first_brand'in a for a in answers)else None)
    types={t:sum(r['content_type']==t for r in rows)for t in TYPES}
    assert sum(types.values())==metrics['all_citations']
    assert sum(w['count']for w in works)==metrics['team_r']
    assert metrics['team_r']-metrics['work_records']==metrics['repeat_r']>=0
    assert metrics['team_r']<=metrics['all_citations']
    assert all(b['team_r']>=a['team_r']and b['work_records']>=a['work_records']for a,b in zip(snapshots,snapshots[1:]))
    question_rows=[]
    for q,text in questions.items():
        aa=[a for a in answers if a['question_id']==q];rr=[r for r in matched if r['question_id']==q]
        question_rows.append({'id':q,'question':text,'answers':len(aa),'citations':len(rr),'covered_answers':len({r['sample_id']for r in rr})})
    if any(not q['answers']for q in question_rows):warnings.append('部分原题在本轮没有有效回答，题库题数与实际采样题数分列。')
    if any(a.get('body')is None for a in answers):warnings.append('部分回答缺正文，不计算全样本正文提及率，也不编造标签摘录。')
    if excluded['overlapping_snapshot_answers']:
        warnings.append(f"已识别 {excluded['overlapping_snapshot_answers']} 份跨阶段重复导出，保留首次记录。")
    if excluded['invalid_citation_rows']:
        warnings.append(f"有 {excluded['invalid_citation_rows']} 条原引用缺少有效 HTTP(S) 地址，原值保留在回答明细和审计记录。")
    if types['待核类型']:warnings.append(f"有{types['待核类型']}次引用类型待核，保留在大盘总量和待核明细中。")
    return {'schema_version':'1.0','brand':data['brand'],'cutoff':cutoff,'scope_note':data.get('scope_note','指定台账URL／作品ID精确匹配范围，不等同于全部由团队发布'),
      'platform':'DOUBAO','brand_aliases':brand_names,'metrics':metrics,'snapshots':snapshots,'answers':answers,'citation_rows':rows,'team_works':works,'actual_team_works':actual,
      'market_works':market,'type_totals':types,'questions':question_rows,'baseline':data.get('baseline'),
      'tag_question_ids':data.get('tag_question_ids',[]),'warnings':warnings,
      'excluded':{key:value for key,value in excluded.items() if value},'excluded_records':excluded_records}

def write_csv(path,rows,headers=None):
    headers=headers or(list(rows[0])if rows else['记录'])
    with path.open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.DictWriter(f,headers,extrasaction='ignore');w.writeheader()
        for row in rows:w.writerow({k:json.dumps(v,ensure_ascii=False)if isinstance(v,(dict,list))else v for k,v in row.items()})

def exports(result,out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    (out/'analysis.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    matched=[r for r in result['citation_rows']if r['matched']]
    write_csv(out/'引用逐条比对.csv',matched,list(result['citation_rows'][0])if result['citation_rows']else['sample_id','url','matched','locator'])
    write_csv(out/'大盘引用分类.csv',result['citation_rows'],list(result['citation_rows'][0])if result['citation_rows']else['sample_id','url','matched','locator'])
    write_csv(out/'被引作品记录.csv',result['team_works'],['phase_id','key','title','url','site','content_type','form','count','repeat','question_count','days','dates','scope_note'])
    write_csv(out/'成果指标.csv',[{'指标':k,'数值':v}for k,v in result['metrics'].items()])
    write_csv(out/'问题覆盖.csv',result['questions'])
    write_csv(out/'原始数据源复核.csv',[{'sample_id':a['sample_id'],'phase_id':a['phase_id'],'date':a['date'],'platform':a['platform'],'locator':a['locator']}for a in result['answers']])
    write_csv(out/'首位提及原答.csv',[{'sample_id':a['sample_id'],'question':a['question'],'first_brand':a.get('first_brand'),'body':a.get('body')}for a in result['answers']if a.get('first_brand')==result['brand']])

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--input',required=True);p.add_argument('--out',required=True);args=p.parse_args()
    source=Path(args.input);result=analyze(json.loads(source.read_text(encoding='utf-8')),str(source));exports(result,args.out)
    (Path(args.out)/'input-audit.json').write_text(json.dumps({'source':str(source),'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'excluded':result['excluded'],'excluded_records':result['excluded_records'],'warnings':result['warnings']},ensure_ascii=False,indent=2))
    print(json.dumps(result['metrics'],ensure_ascii=False))
