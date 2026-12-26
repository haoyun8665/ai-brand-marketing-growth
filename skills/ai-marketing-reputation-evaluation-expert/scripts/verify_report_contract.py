"""Verify locked design and original record preservation, not factual causality."""
from pathlib import Path
from lxml import html
import argparse,json
from render_report import web_url,ORDER
from verify_fixed_metrics import verify
from reputation import summarize

ROOT=Path(__file__).resolve().parents[1]


def check_reputation(doc,config):
    reviews=summarize(config)
    panels=doc.xpath('//*[@data-review-status]')
    assert [panel.get('id') for panel in panels]==['reputation-'+review['id'] for review in reviews]
    for panel,review in zip(panels,reviews):
        assert panel.get('data-review-status')==review['status']
        assert panel.getparent().get('id')=='overall-review','舆情维度离开了初监整体洞察'
        theme_rows=panel.xpath('.//table[@data-risk-table]/tbody/tr')
        actual=[[cell.text_content() for cell in row.xpath('./td')] for row in theme_rows]
        expected=[[str(v) for v in (pos,theme['title'],theme['total'],*theme['counts'])]
                  for pos,theme in enumerate(review['themes'],1)]
        assert actual==expected,'舆情表分项与原始片段不一致'
        bars=panel.xpath('.//ul[@data-risk-chart]/li')
        assert [(bar.xpath('./span[1]')[0].text_content(),bar.get('data-risk-count'),bar.xpath('./strong')[0].text_content())
                for bar in bars]==[(theme['title'],str(theme['total']),str(theme['total'])) for theme in review['themes']]
        refs=panel.xpath('.//ul[@data-risk-evidence]/li')
        expected_refs=[('#'+e['target'],e['excerpt']) for theme in review['themes'] for e in theme['evidence']]
        assert len(refs)==len(expected_refs)
        for node,(target,excerpt) in zip(refs,expected_refs):
            assert node.xpath('./a/@href')==[target] and node.text_content().endswith(excerpt)
    return len(reviews)

def check(path,config):
    doc=html.fromstring(Path(path).read_text(encoding='utf-8'));verify(path)
    ids=doc.xpath('//*[@id]/@id');assert len(ids)==len(set(ids)),'ID重复'
    assert all(h[1:] in ids for h in doc.xpath('//a/@href') if h.startswith('#') and h!='#'),'内部锚点缺失'
    assert not doc.xpath('//script[@src]|//link[@rel="stylesheet"]|//iframe'),'外部运行依赖'
    assert not any(s.startswith(('http://','https://')) for s in doc.xpath('//img/@src|//video/@src|//audio/@src')),'媒体未内嵌'
    template=html.fromstring((ROOT/'assets/report-template.html').read_text(encoding='utf-8'))
    assert doc.xpath('//style')[0].text==template.xpath('//style')[0].text,'锁定CSS发生漂移'
    assert doc.xpath('//script')[0].text==template.xpath('//script')[0].text,'锁定交互发生漂移'
    sig=doc.xpath('//*[contains(concat(" ",normalize-space(@class)," ")," creator-name ")]')[0]
    assert sig.text_content()=='@星辰AI营销院','顶部右侧署名不符'
    assert '星辰AI营销专家团 出品' in doc.xpath('//footer')[0].text_content()
    assert doc.xpath('//*[contains(concat(" ",normalize-space(@class)," ")," wordmark ")]/strong')[0].text_content()==config['brand_display']
    body=doc.xpath('//body')[0];children=list(body);cover=doc.get_element_by_id('report-cover')
    band=doc.xpath('//*[contains(concat(" ",normalize-space(@class)," ")," baseline-band ")]')[0];main=doc.xpath('//main')[0]
    assert children.index(cover)<children.index(band)<children.index(main),'封面、基线、分析顺序错误'
    assert [s.get('id') for s in main if s.tag=='section']==ORDER+['question-register','evidence'],'章节顺序漂移'
    qids={q['id'] for q in config['questions']}
    detail=doc.xpath('//details[contains(concat(" ",normalize-space(@class)," ")," question-gap ")]')
    assert {d.get('id') for d in detail}=={'gap-'+q for q in qids} and len(detail)==len(qids),'漏题或重复诊断'
    folds=doc.xpath('//details[contains(concat(" ",normalize-space(@class)," ")," stage-question-fold ")]')
    assert not any('open' in d.attrib for d in detail+folds),'题目与阶段明细默认应收起'
    qrows=doc.xpath('//*[@id="selected-questions"]/tbody/tr');assert len(qrows)==len(config['questions'])
    for row,q in zip(qrows,config['questions']):assert row.xpath('./td')[1].text_content()==q['text'],'原题被改写'
    cards=doc.xpath('//details[contains(concat(" ",normalize-space(@class)," ")," answer-card ")]')
    assert len(cards)==len(config['answers']);valid_count=0
    for answer in config['answers']:
        el=doc.get_element_by_id(answer['id'])
        assert el.xpath('.//pre')[0].text_content()==answer['raw'],f'原答被改写：{answer["id"]}'
        expected=[c['url'] for c in answer.get('citations',[]) if web_url(c.get('url',''))]
        actual=el.xpath('.//tbody/tr[@data-citation="valid"]//a/@href')
        assert actual==expected,'引用次数、次序或原始URL发生变化';valid_count+=len(actual)
    spec=next(s for s in config['sections'] if s['id']=='competitors')
    expected=sorted(spec['rows'],key=lambda r:-(r['visibility']['numerator']/r['visibility']['denominator']) if r.get('visibility') else float('inf'))
    rows=doc.xpath('//*[@id="competitor-merged"]/tbody/tr')
    assert [r.get('data-brand') for r in rows]==[r['id'] for r in expected],'竞品未按可见度降序或并列顺序不稳定'
    owned={p['id'] for p in config['products']}
    for row in rows:assert ('owned-brand' in row.get('class','').split())==(row.get('data-brand') in owned),'自有品牌高亮错误'
    assert doc.xpath('//*[@id="competitor-merged"]//th[@aria-sort="descending"]')
    for key,spec in config['metrics'].items():
        actual=doc.xpath(f'//*[@data-result="{key}"]');assert len(actual)==len(spec['values'])
        for cell,v in zip(actual,spec['values']):
            assert cell.get('data-status')==v['status']
            assert cell.get('data-numerator')==str(v['numerator'] if v.get('numerator') is not None else '')
            assert cell.get('data-denominator')==str(v['denominator'] if v.get('denominator') is not None else '')
    if config.get('metric_audits'):
        byid={a['id']:a for a in config['answers']};byq={q['id']:q for q in config['questions']}
        for audit in config['metric_audits'].values():
            records=audit['visibility_audit']
            assert {r['sample_id'] for r in records}==set(byid),'可见度底稿未覆盖全部原答'
            for record in records:
                assert record['question']==byq[byid[record['sample_id']]['qid']]['text'],'可见度底稿改写了原题'
    audits=verify(path,config) if config.get('metric_audits') else None
    review_count=check_reputation(doc,config)
    return {'questions':len(qids),'raw_answers':len(cards),'citation_occurrences':valid_count,'style_locked':True,'raw_text_preserved':True,'multi_brand_audit':audits,'reputation_reviews':review_count}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--html',required=True,type=Path);p.add_argument('--config',required=True,type=Path)
    a=p.parse_args();print(json.dumps(check(a.html,json.loads(a.config.read_text(encoding='utf-8'))),ensure_ascii=False))
