"""Verify locked oral layout and reconcile supplied original monitoring records."""
from pathlib import Path
from lxml import html
from collections import Counter
from urllib.parse import unquote
import argparse,hashlib,json,re,zipfile
from rank_merge import merged_result
from apply_layout import question_order,percent
from text_encoding import assert_clean
from weekly_logic import publication_date

ROOT=Path(__file__).resolve().parents[1]
SECTIONS=['summary','team','team-articles','team-nonarticles','team-insights','market','market-articles','market-nonarticles','market-insights','competitors','overall-review','evidence','published-content']

def load(path):return json.loads(path.read_text())
def style_hash(doc):return hashlib.sha256(''.join(doc.xpath('//style/text()')).encode()).hexdigest()
def text_cells(row):return [c.text_content().strip() for c in row]

def verify(report,analysis=None,enriched=None,publications=None,archive=None):
    encoding=assert_clean(report,publications)
    # Parse already-decoded Unicode; do not let HTML encoding guesses corrupt titles.
    doc=html.fromstring(report.read_bytes().decode('utf-8-sig','strict')).getroottree();root=doc.getroot();ids=doc.xpath('//*[@id]/@id')
    assert len(ids)==len(set(ids)),'HTML锚点重复'
    assert doc.xpath('//section[contains(concat(" ",normalize-space(@class)," ")," panel ")]/@id')==SECTIONS,'章节顺序与锁定版不符'
    for sid in SECTIONS:
        children=list(root.get_element_by_id(sid))
        assert len(children)>1 and 'section-quote' in children[1].get('class','').split(),sid+'缺少开头价值判断'
    snapshot=load(ROOT/'references/weekly-style.json')
    assert style_hash(doc)==snapshot['styles_sha256'],'样式偏离批准母版；若用户要求新设计，先更新母版依据'
    for a in doc.xpath('//a[@href]'):
        href=a.get('href')
        if href.startswith('#'):assert href[1:] in ids,'原答或目录锚点缺失：'+href
        elif ':' not in href:assert (report.parent/unquote(href)).is_file(),'本地下载缺失：'+href
    for ident in ['phase-progress','phase-focus','paired-comparison','market-pending']:
        assert ident not in ids,'出现已移除展示：'+ident
    assert not doc.xpath('//th[text()="引用日期及次数"]')
    assert not doc.xpath('//td[contains(text(),"（台账URL结构）")]')
    for ident,expected in {
        'selected-questions':['题号／业务','原始问题','有效回答','引用台账回答','正文可见回答','前三（含分组）','整体前三','最佳排名'],
        'competitor-metrics':['排名','品牌','前三（含明确分组）','正文可见'],
        'specific-sources':['具体信源（中文）','引用／问题','信息任务与来源性质','值得补强什么'],
        'publication-details':['台账序号','发布平台','选题','发布时间','发布链接'],
    }.items():
        t=root.get_element_by_id(ident)
        assert text_cells(t.xpath('./thead/tr')[0])==expected,'表头不符：'+ident
        assert all(len(r)==len(expected) for r in t.xpath('./tbody/tr')),'列错位：'+ident
    for ident in ['team-types','team-sources']:
        rows=root.get_element_by_id(ident).xpath('./tbody/tr');values=[percent(r[-1].text_content()) for r in rows]
        assert values==sorted(values,reverse=True),'占比未降序：'+ident
    for ident in ['team-types','market-types']:
        assert all('待核类型' not in r.text_content() for r in root.get_element_by_id(ident).xpath('./tbody/tr'))
    for row in root.get_element_by_id('specific-sources').xpath('./tbody/tr'):
        assert re.fullmatch(r'\d+次\s*/\s*\d+题',row[1].text_content().strip()),'具体信源应仅引用/问题'
    cr=root.get_element_by_id('competitor-metrics').xpath('./tbody/tr')
    ranking_available = int(doc.xpath('//*[@data-result="top3"]/@data-denominator')[0]) > 0
    if ranking_available:
        values=[percent(r[2].text_content()) for r in cr]
        assert values==sorted(values,reverse=True),'品牌前三榜未降序'
    else:
        assert all(r[0].text_content()==r[2].text_content()=='—' for r in cr),'无可核分母时不得给出推荐率或名次'
    content_rows=root.get_element_by_id('competitor-citation-ranking').xpath('./tbody/tr')
    values=[int(r[3].text_content()) for r in content_rows];assert values==sorted(values,reverse=True),'品牌内容榜未降序'
    assert any('本品牌' in r[1].text_content() for r in content_rows),'本品牌未参与内容榜'
    assert len(root.get_element_by_id('report-downloads').xpath('./div//a[@download]'))==1
    assert len(root.get_element_by_id('client-data-downloads').xpath('.//a[@download]'))==3
    proof=dict(passed=True,locked_layout=True,sections=len(SECTIONS),arithmetic_checked=False,rank_sources_checked=False,publications_checked=False,zip_checked=False)
    if analysis:
        data=load(analysis);answers=data['answers'];rows=data['citation_rows'];m=data['metrics'];N=len(answers)
        assert len({a['sample_id'] for a in answers})==N
        hit=[r for r in rows if r['matched']];Q={r['question_id'] for r in hit}
        assert N==m['answers'] and len(rows)==m['all_citations'] and len(hit)==m['team_r']
        assert len(Q)==m['covered_questions'] and m['repeat_r']==m['team_r']-m['work_records']
        assert sum(w['count'] for w in data['team_works'])==len(hit)
        for key in ['team_r','repeat_r','work_records','covered_questions']:
            assert doc.xpath('//*[@data-metric=$key]/text()',key=key)==[str(m[key])],key+'与原始引用不符'
        bodies={c.get('id'):c.xpath('.//*[contains(@class,"body-text")]')[0].text_content() for c in doc.xpath('//details[contains(@class,"answer-card")]')}
        assert set(bodies)=={a['sample_id'] for a in answers}
        assert all(bodies[a['sample_id']]==(a['body'] if a['body'] is not None else '原始文件未提供正文') for a in answers),'原答正文改变'
        if enriched:
            info=load(enriched)
            counts = {}
            for question in info['questions']:
                group = question['group']
                counts[group] = counts.get(group, 0) + int(question['id'] in Q)
            coverage_note = root.xpath('//*[@data-metric="covered_questions"]/../p[@class="rate"]')[0]
            assert coverage_note.text_content() == ' · '.join(f'{group}{count}题' for group,count in counts.items()), '分业务覆盖题数与命中原题不符'
            review=info['review'];assert {r['sample_id'] for r in review}==set(bodies)
            numerators=dict(citation=len({r['sample_id'] for r in hit}),visibility=sum(r.get('visible') is True for r in review),top3=sum(r.get('top3') is True for r in review))
            # Complete-body runs share N. For incomplete runs require explicit review denominators.
            denominators=info.get('metric_denominators',{})
            available_bodies={a['sample_id'] for a in answers if a['body'] is not None}
            available=dict(citation=N,visibility=sum(r['sample_id'] in available_bodies and r.get('visible') is not None for r in review),top3=sum(r['sample_id'] in available_bodies and r.get('top3') is not None for r in review))
            for key,value in numerators.items():
                den=denominators.get(key,N)
                assert 0<=den<=N and value<=den and den==available[key]
                if available[key]<N:assert key in denominators,'缺正文/推荐位置时需显式提供可用分母'
                node=doc.xpath('//*[@data-result=$key]',key=key)[0]
                assert int(node.get('data-numerator'))==value and int(node.get('data-denominator'))==den
                assert node.text_content().strip()==(f'{100*value/den:.2f}%' if den else '—')
        proof.update(arithmetic_checked=True,questions=m['questions'],answers=N,team_citations=len(hit),entry_counts=dict(Counter(a['entry'] for a in answers)))
    if enriched:
        extra=load(enriched);questions=sorted(extra['questions'],key=question_order)
        rows=root.get_element_by_id('selected-questions').xpath('./tbody/tr')
        assert [r.get('data-question') for r in rows]==[q['id'] for q in questions]
        for row,q in zip(rows,questions):
            actual=row[-1];expected=html.fromstring('<td>'+merged_result(q['records'])['html']+'</td>')
            assert actual.text_content()==expected.text_content(),'最佳排名不符：'+q['id']
            assert actual.xpath('.//a/@href')==expected.xpath('.//a/@href'),'来源原答不符：'+q['id']
        proof['rank_sources_checked']=True
    if publications:
        records=load(publications);rows=root.get_element_by_id('publication-details').xpath('./tbody/tr')
        assert len(rows)==len(records)
        assert doc.xpath('//*[@data-project="published"]/text()')==[str(len(records))]
        for row,r in zip(rows,records):
            assert row[0].text_content()==str(r['sequence']) and row[1].text_content()==r['platform']
            assert row[-1].xpath('.//a/@href')==[r['url']]
            assert row[3].text_content()==publication_date(r)
        proof['publications_checked']=True
    if archive:
        with zipfile.ZipFile(archive) as z:
            assert set(z.namelist())=={report.name,*[f.name for f in report.parent.glob('*.csv')]},'ZIP须包含实际文件名及本次全部CSV'
            for name in z.namelist():assert z.read(name)==(report.parent/name).read_bytes(),'ZIP版本不同步：'+name
        proof['zip_checked']=True
    proof['text_encoding_checked']=True
    proof['text_encoding_scan']=encoding
    return proof

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for flag in ['html','analysis','enriched','publications','zip']:parser.add_argument('--'+flag,type=Path,required=flag=='html')
    args=parser.parse_args();print(json.dumps(verify(args.html,args.analysis,args.enriched,args.publications,args.zip),ensure_ascii=False))
