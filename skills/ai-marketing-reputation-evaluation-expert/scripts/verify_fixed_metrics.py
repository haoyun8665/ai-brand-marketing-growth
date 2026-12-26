"""Verify the fixed three metrics, including independently measured products."""
from pathlib import Path
from lxml import html
import argparse,json,re

def verify(path,data=None,selected_brand=None):
    doc=html.parse(str(path))
    cards=doc.xpath('//*[@id="front-metrics"]//div[contains(concat(" ",normalize-space(@class)," ")," metric ")]')
    assert len(cards)==3,'核心比例必须保持3项'
    labels=[''.join(c.xpath('.//*[contains(concat(" ",normalize-space(@class)," ")," metric-label ")]/text()')).strip() for c in cards]
    assert labels==['内容引用率','品牌可见度','品牌前三推荐率'],f'指标名称或顺序被改变：{labels}'
    cells={};audits={}
    for card,key in zip(cards,['citation','visibility','top3']):
        values=card.xpath('.//*[@data-result]');assert values,f'{key}缺失'
        for el in values:
            assert el.get('data-result')==key
            bid=el.get('data-brand','');assert (key,bid) not in cells,'重复品牌指标行'
            cells[key,bid]=el
            status=el.get('data-status');assert status in ['available','unavailable']
            if status=='available':
                n=float(el.get('data-numerator'));d=float(el.get('data-denominator'))
                assert n.is_integer() and d.is_integer() and d>0 and 0<=n<=d
                display=el.text_content().strip();assert re.fullmatch(r'\d+(?:\.\d+)?%',display)
                assert abs(float(display[:-1])-100*n/d)<=0.011,'比例与分子分母不符'
            else:
                assert '%' not in el.text_content() and el.text_content().strip()!='0'
                assert el.get('data-numerator') in [None,'','null'],'未知分子不得补0'
            if key=='visibility':assert el.get('data-cohort')=='unbranded','可见度必须使用未点名问题'
    if data is not None:
        audits=data.get('metric_audits')
        if audits is None and 'visibility_audit' in data:
            available=[bid for key,bid in cells if key=='visibility']
            bid=selected_brand if selected_brand is not None else (available[0] if len(available)==1 else None)
            assert bid is not None,'多品牌请给metric_audits或用--brand指定单品牌底稿'
            audits={bid:data}
        assert audits,'缺少可核对的可见度底稿'
        for bid,audit in audits.items():
            assert ('visibility',bid) in cells,f'底稿品牌在HTML缺失：{bid}'
            aliases=audit.get('brand_aliases') or [audit['brand']];assert aliases and all(aliases)
            rows=audit['visibility_audit'];assert len({r['sample_id'] for r in rows})==len(rows),'样本身份重复'
            for row in rows:
                eligible=not any(alias.casefold() in row['question'].casefold() for alias in aliases)
                assert row['eligible']==eligible,'可见度原题过滤错误'
                assert row['visible'] in [True,False,None]
            pool=[r for r in rows if r['eligible'] and r['visible'] is not None];el=cells['visibility',bid]
            if pool:
                assert el.get('data-status')=='available'
                assert int(el.get('data-denominator'))==len(pool),'可见度分母错误'
                assert int(el.get('data-numerator'))==sum(r['visible'] is True for r in pool),'可见度分子错误'
            else:assert el.get('data-status')=='unavailable','没有泛需求原答时不可展示可见度比例'
    assert not doc.xpath('//a[@download]'),'默认单HTML不能依赖附件'
    assert not doc.xpath('//script[@src]|//link[@rel="stylesheet"]'),'不能依赖外部运行库或样式'
    assert all(h.startswith(('#','http://','https://')) for h in doc.xpath('//a/@href')),'存在本地文件依赖或不安全链接'
    assert not re.search(r'@@[A-Z_]+@@',Path(path).read_text(encoding='utf-8')),'存在未填插槽'
    return {'dimensions':3,'values':len(cells),'audited_visibility_brands':list(audits)}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--html',required=True,type=Path);p.add_argument('--analysis',type=Path);p.add_argument('--brand')
    a=p.parse_args();print(json.dumps(verify(a.html,json.loads(a.analysis.read_text(encoding='utf-8')) if a.analysis else None,a.brand),ensure_ascii=False))
