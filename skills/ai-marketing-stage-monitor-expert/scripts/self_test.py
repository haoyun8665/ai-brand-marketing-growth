from pathlib import Path
from copy import deepcopy
import json,tempfile
from report_engine import analyze,canonical_url,exports
from render_report import render,STEPS,LABELS,ROOT
from verify_report import verify
import hashlib

def fixture():
    return {'brand':'示例品牌','platform':'DOUBAO','cutoff':'2026-11-02','questions':[{'id':'q1','text':'任务监督怎么选？'},{'id':'q2','text':'服务怎样核实？'}],
      'ledger':[{'url':'https://www.sohu.com/a/100_123','title':'服务过程说明','in_scope':True,'content_type':'文章类','site':'示例平台','form':'平台文章','locator':'ledger.json#/0'},
                {'url':'https://www.douyin.com/note/1234567890123456789','title':'服务记录','in_scope':True,'content_type':'非文章类','site':'抖音','form':'图文','locator':'ledger.json#/1'}],
      'phases':[{'id':'p1','label':'第一阶段','end':'2026-11-01','answers':[
        {'sample_id':'a1','question_id':'q1','platform':'DOUBAO','date':'2026-11-01','body':'示例品牌执行任务核查。','citations':[{'url':'https://news.sohu.com/a/100_123'},{'url':'https://www.sohu.com/a/100_123'},{'url':'https://example.org/item?id=1'}]},
        {'sample_id':'a2','question_id':'q2','platform':'DOUBAO','date':'2026-11-01','body':'当前回答没有给出品牌。','citations':[]}]},
       {'id':'p2','label':'第二阶段','end':'2026-11-02','answers':[
        {'sample_id':'b1','question_id':'q2','platform':'DOUBAO','date':'2026-11-02','body':'示例品牌提供任务跟进。','citations':[{'url':'https://m.sohu.com/a/100_123'},{'url':'https://www.douyin.com/video/1234567890123456789'}]},
        {'sample_id':'yb','question_id':'q1','platform':'YUANBAO','date':'2026-11-02','body':'其他平台','citations':[{'url':'https://www.sohu.com/a/100_123'}]}]}]}

def editorial(d):
    ev={'answer_ids':['a1']};insight={'title':'将已被引用的过程解释继续补强','finding':'同一内容在两个阶段被再次引用。','meaning':'过程解释提供可核对的服务细节。','action':'补充同一案例的任务记录与后续跟进。','evidence':ev}
    return {'headline':'让服务过程，成为可以核对的选择理由。','lead':'本报告为离线合成测试，检查真实记录与累计口径的勾稽。','campaign_tag':'任务跟进',
      'team_insights':[insight],'market_insights':[dict(insight,title='参考被实际引用的解释方式')],
      'question_intents':[{'question_id':q['id'],'intent':'核对服务过程','directions':['查看任务记录与适用范围']}for q in d['questions']],
      'value':{'tag_evidence':[{'title':'原答描述任务核查','quote':'执行任务核查','answer_id':'a1','meaning':'这是AI描述，服务事实仍需原始材料核实。'}]},
      'next':{'lead':'围绕真实服务记录部署下一轮内容。','labels':[{'name':'任务跟进','role':'解释执行过程','evidence':[{'title':'任务记录','record':'同一案例的任务与跟进记录'}]}],
        'questions':[{'question':'怎样核对服务的实际过程？','intents':['查看服务记录']}],
        'actions':[{'step':step,'action':'依据本轮记录确定本环节的实际动作。','handoff':'把本环节记录交给下一环节复核。'}for step in STEPS]}}

def must_fail(data):
    try:analyze(data)
    except ValueError:return
    raise AssertionError('Invalid input was silently accepted')

def main():
    d=fixture();a=analyze(d);m=a['metrics']
    expected={'answers':3,'all_citations':5,'team_r':4,'work_records':3,'repeat_r':1,'covered_questions':2,'unique_work_audit_only':2,'all_days_works':1,'top5_citations':4}
    assert all(m[k]==v for k,v in expected.items()),m
    assert a['excluded']['other_platform_answers']==1
    assert [s['team_r']for s in a['snapshots']]==[2,4]
    assert [s['work_records']for s in a['snapshots']]==[1,3]
    assert a['type_totals']['待核类型']==1
    q=deepcopy(d);q['questions'].append({'id':'q3','text':'本轮未采样原题'});assert analyze(q)['metrics']['coverage_pct']==round(200/3,6)
    copy=deepcopy(d);duplicate=deepcopy(copy['phases'][0]['answers'][0]);duplicate['locator']='different_export.xlsx#9';copy['phases'][0]['answers'].append(duplicate)
    assert analyze(copy)['metrics']['team_r']==4 and analyze(copy)['excluded']['duplicate_export_answers']==1
    q=deepcopy(d)
    q['phases'][1]['answers'].append(dict(deepcopy(q['phases'][0]['answers'][0]),platform='豆包',locator='later.xlsx#A3'))
    overlap=analyze(q)
    assert overlap['metrics']==m and overlap['excluded']['overlapping_snapshot_answers']==1
    assert overlap['excluded_records'][-1]['kept_locator'].endswith('/phases/0/answers/0')
    q['phases'][1]['answers'][-1]['body']='不同正文'
    must_fail(q)
    q=deepcopy(d);q.pop('ledger');must_fail(q)
    q=deepcopy(d);q['phases'][0]['answers'][0]['citations'].append({'url':'待核地址','title':'原始缺地址条目'})
    invalid=analyze(q)
    assert invalid['metrics']==m and invalid['excluded']['invalid_citation_rows']==1
    assert '原始缺地址条目' in render(invalid,editorial(q),'stage')[0]
    q=deepcopy(d);z=deepcopy(q['phases'][0]['answers'][0]);z['body']='changed';q['phases'][0]['answers'].append(z);must_fail(q)
    q=deepcopy(d);q['phases'][0]['answers'][0]['platform']='';must_fail(q)
    q=deepcopy(d);q['ledger'][0]['publisher_role']='third_party_mentions';must_fail(q)
    q=deepcopy(d);q['ledger'][0]['in_scope']='false';must_fail(q)
    assert canonical_url('https://notdouyin.com/video/1234567890123456789')!='dy:1234567890123456789'
    assert canonical_url('https://example.org/item?id=1')!=canonical_url('https://example.org/item?id=2')
    assert canonical_url('https://v.douyin.com/short/')!='dy:1234567890123456789'
    assert canonical_url('https://www.iesdouyin.com/share/video/1234567890123456789/')=='dy:1234567890123456789'
    assert canonical_url('https://c.m.163.com/news/a/L94P1E0B05529X6T.html')==canonical_url('https://www.163.com/dy/article/L94P1E0B05529X6T.html')
    q=deepcopy(d);q['phases'][1]['answers'][0].pop('body');assert analyze(q)['metrics']['mentioned_answers']is None
    q=deepcopy(d);z=deepcopy(q['phases'][0]['answers'][0]);z['sample_id']='a3';q['phases'][0]['answers'].append(z);assert analyze(q)['metrics']['team_r']==6
    ed=editorial(d);profile=json.loads((ROOT/'assets/profile.json').read_text());mode=profile['mode']
    broken=deepcopy(ed)
    broken['team_insights'][0]['evidence']={'source_locators':['missing.xlsx#A1']}
    try:
        render(a,broken,mode)
    except ValueError:
        pass
    else:
        raise AssertionError('Unchecked source reference was accepted')
    with tempfile.TemporaryDirectory(prefix='geo-skill-selftest-')as temp:
        out=Path(temp);exports(a,out);result,sections=render(a,ed,mode);(out/'report.html').write_text(result)
        manifest={'mode':mode,'sections':sections,'hero_metrics':{k:m[k]for k,_,_ in LABELS},'css_sha256':hashlib.sha256((ROOT/'assets/report.css').read_bytes()).hexdigest(),'report_sha256':hashlib.sha256(result.encode()).hexdigest()}
        (out/'report-manifest.json').write_text(json.dumps(manifest));verify(out,out/'analysis.json')
        ed['value']['tag_evidence'][0]['quote']='不存在的原答'
        if mode=='overall':
            try:render(a,ed,mode)
            except ValueError:pass
            else:raise AssertionError('Fabricated quotation accepted')
    print(json.dumps({'passed':True,'mode':mode,'hand_counted_fixture':expected,'checks':['豆包筛选','按引用次数累计','同回答重复引用','作品跨阶段不去重','累计快照精确去重与保留原行','引用坏地址留档','洞察源记录有效','重复导出识别','ID冲突拒绝','台账范围确认','URL身份边界','未采样题保留分母','缺正文不算提及率','渲染与勾稽','无关网页不发布']},ensure_ascii=False))
if __name__=='__main__':main()
