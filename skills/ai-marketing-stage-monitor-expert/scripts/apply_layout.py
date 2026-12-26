"""Apply approved presentation rules to an already evidence-backed oral report."""
from pathlib import Path
from lxml import html
import argparse,json,re,os
from rank_merge import merged_result,export_merged_rankings

def cells(row):
    return [c.text_content().strip() for c in row]

def percent(value):
    found=re.search(r'(\d+(?:\.\d+)?)\s*%',value)
    if not found:raise ValueError('缺少可核对占比：'+value)
    return float(found[1])

def question_order(q):
    ranks=[r['overall_rank'] for r in q['records'] if r.get('overall_rank') is not None]
    return (min(ranks) if ranks else 100,-q['strict_answers'],-q['top3_answers'],-q['visible_answers'],q['id'])

def set_markup(cell,markup):
    fragment=html.fromstring('<td>'+markup+'</td>')
    for child in list(cell):cell.remove(child)
    cell.text=fragment.text
    for child in list(fragment):cell.append(child)

def apply(doc,enriched=None):
    changes=[]
    for ident in ['team-types','team-sources']:
        tbody=doc.get_element_by_id(ident).find('tbody')
        tbody[:]=sorted(tbody,key=lambda row:percent(row[-1].text_content()),reverse=True)
    for header in list(doc.xpath('//table/thead/tr/th[text()="引用日期及次数"]')):
        index=header.getparent().index(header)
        for row in header.xpath('ancestor::table[1]')[0].xpath('./thead/tr|./tbody/tr'):
            row.remove(row[index])
        changes.append('引用日期及次数')
    for cell in doc.xpath('//td[not(ancestor::details[contains(@class,"answer-card")])]'):
        if cell.text:cell.text=cell.text.replace('（台账URL结构）','')
    source=doc.get_element_by_id('specific-sources')
    source.xpath('./thead/tr/th')[1].text='引用／问题'
    for row in source.xpath('./tbody/tr'):
        parts=re.split(r'\s*/\s*',row[1].text_content().strip())
        if len(parts)==3:row[1].text=parts[0]+' / '+parts[2]
        elif len(parts)!=2:raise ValueError('具体信源计数须为引用/回答/问题或引用/问题')
    table=doc.get_element_by_id('competitor-metrics')
    headers=table.xpath('./thead/tr/th')
    indices=[i for i,c in enumerate(headers) if c.text_content() in ['严格整体前三','整体首位']]
    for row in table.xpath('./thead/tr|./tbody/tr'):
        for index in sorted(indices,reverse=True):row.remove(row[index])
    for p in doc.xpath('//p[contains(@class,"data-note")]'):
        if p.text_content().startswith('按前三率降序') and '整体首位' in p.text_content():
            p.text='按前三推荐率从高到低排列。'
    matrix=doc.get_element_by_id('selected-questions')
    if enriched is None:
        if any('位置／原答' in c.text_content() for c in matrix.xpath('./thead/tr/th')):
            raise ValueError('合并APP/WEB排名需要 --enriched 原答复核数据')
    else:
        questions={q['id']:q for q in enriched['questions']}
        head=matrix.xpath('./thead/tr')[0]
        remove=[i for i,c in enumerate(head) if c.text_content() in ['APP位置／原答','WEB位置／原答']]
        for row in matrix.xpath('./thead/tr|./tbody/tr'):
            for index in sorted(remove,reverse=True):row.remove(row[index])
        labels=cells(head)
        if '最佳排名' not in labels:
            if len(labels)!=7:raise ValueError('逐题表列结构与母版不符')
            th=html.Element('th');th.text='最佳排名';head.append(th)
            for row in matrix.xpath('./tbody/tr'):row.append(html.Element('td'))
        index=cells(head).index('最佳排名');tbody=matrix.find('tbody')
        for row in tbody:
            qid=row.get('data-question') or re.search(r'Q\d+',row[0].text_content())[0]
            if qid not in questions:raise ValueError('缺少题目复核记录：'+qid)
            set_markup(row[index],merged_result(questions[qid]['records'])['html'])
            row.set('data-question',qid);row.set('data-best-rank',str(question_order(questions[qid])[0]))
        if len(tbody)!=len(questions):raise ValueError('逐题表与复核题库数量不一致')
        tbody[:]=sorted(tbody,key=lambda r:question_order(questions[r.get('data-question')]))
        review={r['sample_id']:r for r in enriched['review']}
        cards=doc.xpath('//details[contains(concat(" ",normalize-space(@class)," ")," answer-card ")]')
        if cards:
            parent=cards[0].getparent();position=min(parent.index(c) for c in cards)
            if any(c.getparent() is not parent for c in cards):raise ValueError('原答容器与母版不符')
            def key(card):
                r=review[card.get('id')]
                return (r['overall_rank'] if r.get('overall_rank') is not None else 100 if r['supplement_only'] else 101,r['sample_id'])
            for card in cards:parent.remove(card)
            for offset,card in enumerate(sorted(cards,key=key)):
                card.set('data-overall-rank',str(key(card)[0]));parent.insert(position+offset,card)
    return changes

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--html',required=True,type=Path)
    parser.add_argument('--out',type=Path)
    parser.add_argument('--enriched',type=Path)
    parser.add_argument('--best-csv',type=Path)
    args=parser.parse_args()
    if args.best_csv and not args.enriched:parser.error('--best-csv 需要 --enriched')
    doc=html.fromstring(args.html.read_text())
    data=json.loads(args.enriched.read_text()) if args.enriched else None
    changes=apply(doc,data);target=args.out or args.html
    if args.best_csv:
        export_merged_rankings(args.best_csv,data['questions'])
        for a in doc.xpath('//*[@id="client-data-downloads"]//a[@download]'):
            if '最佳排名' in a.text_content():a.set('href',os.path.relpath(args.best_csv,target.parent))
    target.write_text('<!doctype html>\n'+html.tostring(doc,encoding='unicode',method='html'))
    print(json.dumps(dict(updated=str(target),removed_columns=changes),ensure_ascii=False))

if __name__=='__main__':main()
