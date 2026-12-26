"""Calculate the weekly view from source-linked answers and a reviewed candidate order."""
from collections import Counter, defaultdict
import re

from report_engine import analyze, canonical_url, group_works

FRONT = (
    ('citation', '内容引用率', '至少引用一条台账内作品的回答÷有效回答。同一回答只计一次。'),
    ('visibility', '品牌可见度', '正文出现品牌或已确认别名的回答÷可核实正文的回答。'),
    ('top3', '品牌前三推荐率', '正文中进入整体前三或原答明确私立分组前三的回答÷可核实位置的回答。'),
)


def percent(n, d):
    return f'{100*n/d:.2f}%' if d else '—'


def publication_date(row):
    value=row['published_at']
    if row.get('updated_at') and not re.match(r'^\d{4}[-/]\d{1,2}[-/]\d{1,2}',value):
        return row['updated_at']+'（页面更新）'
    return value


def planned_entries(entries):
    if not isinstance(entries, list) or not entries or any(not isinstance(e, str) or not e.strip() for e in entries):
        raise ValueError('计划入口须为非空的入口名称数组')
    names = [entry.strip().upper() for entry in entries]
    if len(set(names)) != len(names):
        raise ValueError('计划入口存在重复')
    return names


def normalize_review(answers, review, brand_key):
    if len(review) != len({r['sample_id'] for r in review}):
        raise ValueError('逐答复核含重复编号')
    index = {r['sample_id']: r for r in review}
    if set(index) != {a['sample_id'] for a in answers}:
        raise ValueError('逐答复核必须覆盖本期有效回答，可明确将位置标为未知')
    output = []
    for answer in answers:
        r = index[answer['sample_id']]
        rank_known = r.get('rank_known', answer.get('body') is not None)
        if type(rank_known) is not bool:
            raise ValueError('rank_known 必须为布尔值')
        if rank_known and 'candidates' not in r:
            raise ValueError('需提供已判定的主候选顺序：'+answer['sample_id'])
        overall = r.get('candidates', [])
        private = r.get('private_candidates', [])
        if not isinstance(overall,list) or not isinstance(private,list):
            raise ValueError('主候选和私立候选必须是机构键列表')
        if len(set(overall)) != len(overall) or len(set(private)) != len(private) or not set(private) <= set(overall):
            raise ValueError('同机构候选须去重，私立组须属于主候选：'+answer['sample_id'])
        if [b for b in overall if b in private] != private:
            raise ValueError('私立分组与主候选的原文顺序冲突：'+answer['sample_id'])
        visible = r['visible']
        if visible is not None and type(visible) is not bool:
            raise ValueError('visible 只接受 true、false 或 null')
        if not answer.get('body') and (visible is not None or rank_known):
            raise ValueError('缺正文的可见度与推荐位置均为未知')
        overall_rank = overall.index(brand_key)+1 if rank_known and brand_key in overall else None
        private_rank = private.index(brand_key)+1 if rank_known and brand_key in private else None
        if overall_rank and visible is not True:
            raise ValueError('品牌入选时须确认正文可见：'+answer['sample_id'])
        strict = (overall_rank is not None and overall_rank <= 3) if rank_known else None
        top3 = (strict or private_rank is not None and private_rank <= 3) if rank_known else None
        output.append(dict(sample_id=answer['sample_id'],question_id=answer['question_id'],question=answer['question'],
            entry=answer['entry'],locator=answer['locator'],visible=visible,rank_known=rank_known,
            overall_rank=overall_rank,private_rank=private_rank,top3_overall=strict,top3=top3,
            candidates=overall,private_candidates=private,supplement_only=rank_known and visible is True and overall_rank is None))
    return output


def totals(records, hit_ids, citations):
    return dict(answers=len(records),citation_answers=sum(r['sample_id'] in hit_ids for r in records),
        visible_answers=sum(r['visible'] is True for r in records),visibility_den=sum(r['visible'] is not None for r in records),
        top3_answers=sum(r['top3'] is True for r in records),top3_den=sum(r['top3'] is not None for r in records),
        strict_answers=sum(r['top3_overall'] is True for r in records),team_citations=len(citations))


def compute(data, reviews, editorial, publications):
    if len(data.get('phases', [])) != 1:
        raise ValueError('周报以一批真实样本为单位；多阶段累计走原累计入口')
    original_ledger = data['ledger']
    aliases = data.get('url_aliases', {})
    if any(type(r.get('sequence')) is not int or r['sequence'] < 1 for r in original_ledger):
        raise ValueError('每条台账记录须提供原台账的正整数序号 sequence')
    sequence_by_key = {canonical_url(r['url'],aliases): r['sequence'] for r in original_ledger}
    if len(sequence_by_key) != len(original_ledger) or len(set(sequence_by_key.values())) != len(sequence_by_key):
        raise ValueError('台账存在重复发布序号或作品ID，先核对重复记录；不得自动把它们相加')
    d = analyze(data)
    original = {}
    for answer in d['answers']:
        occurrences = [c.get('locator') for c in answer.get('citations', [])]
        if not all(occurrences):
            raise ValueError('每次引用须保留原表位置 locator：'+answer['sample_id'])
        if len(occurrences) != len(set(occurrences)):
            raise ValueError('同答的逐次引用源行重复')
        for cite in answer.get('citations', []):
            original[(answer['sample_id'],cite['locator'])] = cite.get('title') or cite['url']
    for row in d['citation_rows']:
        row['title'] = original[(row['sample_id'],row['locator'])]
    hits = [r for r in d['citation_rows'] if r['matched']]
    d.update(team_works=group_works(hits,True),market_works=group_works(d['citation_rows']),actual_team_works=group_works(hits))
    hit_ids = {r['sample_id'] for r in hits}
    brand_key = editorial['brand_key']
    rv = normalize_review(d['answers'],reviews,brand_key)
    for a,r in zip(d['answers'],rv):
        if r['rank_known']:
            first = r['candidates'][0] if r['candidates'] else None
            a['first_brand'] = d['brand'] if first == brand_key else first
        else:
            a.pop('first_brand', None)
    d['metrics']['first_brand_answers'] = (
        sum(a.get('first_brand') == d['brand'] for a in d['answers'])
        if all(r['rank_known'] for r in rv) else None
    )
    d['metrics']['mentioned_answers']=sum(r['visible'] is True for r in rv) if all(r['visible'] is not None for r in rv) else None
    qs = []
    for q in data['questions']:
        records = [r for r in rv if r['question_id']==q['id']]
        group = q.get('group') or editorial.get('question_groups',{}).get(q['id'],'综合')
        qs.append(dict(id=q['id'],question=q['text'],group=group,records=records,
            **totals(records,hit_ids,[r for r in hits if r['question_id']==q['id']])))
    expect = planned_entries(data.get('expected_entries', editorial.get('expected_entries', ['APP', 'WEB'])))
    if 'expected_entries' in editorial and planned_entries(editorial['expected_entries']) != expect:
        raise ValueError('采集计划与编辑文件指定的入口不同，请核对本期原计划')
    missing = [dict(题号=q['id'],问题=q['question'],入口=en,说明='输入原表无对应有效回答，缺测原因以任务日志为准')
        for q in qs for en in expect if en not in {r['entry'] for r in q['records']}]
    scenarios = []
    for g in dict.fromkeys(q['group'] for q in qs):
        qids = {q['id'] for q in qs if q['group']==g}
        covered = sum(q['team_citations'] > 0 for q in qs if q['id'] in qids)
        scenarios.append(dict(group=g,questions=len(qids),covered_questions=covered,**totals([r for r in rv if r['question_id'] in qids],hit_ids,[r for r in hits if r['question_id'] in qids])))
    entries = [dict(entry=en,**totals([r for r in rv if r['entry']==en],hit_ids,[r for r in hits if r['entry']==en]))
        for en in dict.fromkeys([*expect,*[r['entry'] for r in rv]])]
    total = totals(rv,hit_ids,hits)
    nums = [total['citation_answers'],total['visible_answers'],total['top3_answers']]
    dens = [total['answers'],total['visibility_den'],total['top3_den']]
    front = [dict(key=k,label=l,numerator=num,denominator=den,definition=definition)
        for (k,l,definition),num,den in zip(FRONT,nums,dens)]
    aliases_by_brand = editorial['brand_aliases']
    focus = editorial['tracked_brands']
    if brand_key not in focus or len(focus)!=len(set(focus)) or any(not aliases_by_brand.get(b) for b in focus):
        raise ValueError('竞品榜须包含本品牌，每个参照品牌须给出别名')
    def tags(text):
        text = re.sub(r'\s+','',text or '')
        return {b for b,matches in aliases_by_brand.items() if any(re.sub(r'\s+','',a) in text for a in matches if a.strip())}
    work_tags = defaultdict(set)
    for r in d['citation_rows']:
        work_tags[r['work_key']].update(tags(r['title']))
    tagged_bodies = {a['sample_id']:tags(a['body']) for a in d['answers']}
    comp = []
    for b in focus:
        single = [w for w in d['market_works'] if work_tags[w['key']]=={b}]
        shared = [w for w in d['market_works'] if b in work_tags[w['key']] and len(work_tags[w['key']])>1]
        comp.append(dict(brand=b,visible=sum((r['visible'] is True if b==brand_key else b in tagged_bodies[r['sample_id']]) for r in rv if r['visible'] is not None),
            top3=sum(b in r['candidates'][:3] or b in r['private_candidates'][:3] for r in rv if r['rank_known']),
            strict=sum(b in r['candidates'][:3] for r in rv if r['rank_known']),single_works=len(single),
            single_citations=sum(w['count'] for w in single),single_repeat=sum(w['repeat'] for w in single),
            shared_citations=sum(w['count'] for w in shared)))
    competitors = sorted(comp,key=lambda r:(-r['top3'],-r['strict'],-r['visible'],focus.index(r['brand'])))
    content_rank = sorted(comp,key=lambda r:(-r['single_citations'],-r['single_works'],focus.index(r['brand'])))
    assert next(r for r in competitors if r['brand']==brand_key)['top3'] == front[2]['numerator']
    sites = [{'中文站名':name,'引用次数':count} for name,count in Counter(r['site'] for r in d['citation_rows']).most_common()]
    publication_lookup = {r['sequence']:r for r in publications}
    if len(publication_lookup)!=len(publications) or set(publication_lookup)-set(sequence_by_key.values()):
        raise ValueError('发布明细必须对应本期台账且序号唯一')
    by_work = {w['key']:w for w in d['actual_team_works']}
    pub = []
    for l in original_ledger:
        seq,url = l['sequence'],l['url']
        row = publication_lookup.get(seq,{})
        if row.get('url',url)!=url or row.get('platform',l['site'])!=l['site']:
            raise ValueError('发布明细与原台账链接或平台不一致：'+str(seq))
        w = by_work.get(canonical_url(url,aliases),{})
        pub.append(dict(row,sequence=seq,platform=l['site'],url=url,topic=row.get('topic') or l.get('topic') or l.get('title') or '未取得选题',
            published_at=row.get('published_at') or l.get('published_at') or '未取得首发时间',monitoring_citations=w.get('count',0),
            monitoring_questions=w.get('question_count',0),in_scope=l['in_scope']))
    prior = editorial.get('prior_ledger_urls')
    prior_keys = {canonical_url(u,aliases) for u in prior} if prior is not None else None
    new = [p for p in pub if canonical_url(p['url'],aliases) not in prior_keys] if prior_keys is not None else []
    x = dict(front=front,metric_denominators=dict(zip(('citation','visibility','top3'),dens)),review=rv,questions=qs,
        missing=missing,scenarios=scenarios,entries=entries,competitors=competitors,content_rank=content_rank,
        sites=sites,strict=total['strict_answers'],new=new,prior_ledger_supplied=prior_keys is not None)
    return d,x,pub,work_tags
