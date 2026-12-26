from html import escape
from pathlib import Path
import csv

def best(records,field):
    valid=[r for r in records if r.get(field)is not None]
    if not valid:return None,[]
    rank=min(r[field]for r in valid)
    return rank,sorted([r for r in valid if r[field]==rank],key=lambda r:({'APP':0,'WEB':1}.get(r['entry'],2),r['sample_id']))
def source_html(records):
    return''.join('（<a href="#'+escape(r['sample_id'],quote=True)+'">'+escape(r['entry'])+'</a>）'for r in records)
def source_text(records):return''.join('（'+r['entry']+'）'for r in records)
def merged_result(records):
    overall,ors=best(records,'overall_rank');private,prs=best(records,'private_rank')
    if overall is not None:label='整体第'+str(overall)
    else:
        ors=sorted([r for r in records if r['visible']],key=lambda r:({'APP':0,'WEB':1}.get(r['entry'],2),r['sample_id']))
        label=('无有效回答' if not records else '尚无可核排名' if any(r.get('rank_known') is False or r.get('visible') is None for r in records) else '补充提及' if ors else '正文未出现')
        if not ors:ors=sorted(records,key=lambda r:({'APP':0,'WEB':1}.get(r['entry'],2),r['sample_id']))
    markup=escape(label)+source_html(ors);text=label+source_text(ors)
    show_private=private is not None and(overall is None or private<overall)
    if show_private:
        p='私立第'+str(private);markup+='<span class="small">'+p+source_html(prs)+'</span>';text+='；'+p+source_text(prs)
    return dict(html=markup,text=text,overall=overall,overall_sources=[r['entry']for r in ors],private=private if show_private else None,private_sources=[r['entry']for r in prs]if show_private else[],overall_ids=[r['sample_id']for r in ors],private_ids=[r['sample_id']for r in prs]if show_private else[])
def export_merged_rankings(path,questions):
    def order(q):
        ranks=[r['overall_rank']for r in q['records']if r['overall_rank']is not None]
        return(min(ranks)if ranks else 100,-q['strict_answers'],-q['top3_answers'],-q['visible_answers'],q['id'])
    rows=[]
    for q in sorted(questions,key=order):
        r=merged_result(q['records']);rows.append(dict(题号=q['id'],业务=q['group'],原始问题=q['question'],最佳排名=r['text'],最佳整体名次=r['overall']if r['overall']is not None else'',整体排名来源='、'.join(r['overall_sources']),最佳私立分组名次=r['private']if r['private']is not None else'',私立分组来源='、'.join(r['private_sources'])))
    with Path(path).open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
