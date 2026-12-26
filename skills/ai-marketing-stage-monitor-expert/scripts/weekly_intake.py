"""Read the Doubao Excel export and ledger without editing either workbook."""
import argparse
from collections import defaultdict
from datetime import date, datetime
from hashlib import sha256
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

from openpyxl import load_workbook
from openpyxl.utils import get_column_letter
from report_engine import platform
from weekly_logic import planned_entries

COLUMNS = ('采集时间','平台','采集渠道','问题','回答','Run 编号','Job 编号','Attempt 编号','引用标题','地址')


def text(value):
    return str(value or '').strip()


def ledger_url(value):
    url=text(value)
    match=re.fullmatch(r'=HYPERLINK\(\s*"((?:[^"]|"")*)"\s*[,;].*\)',url,re.I)
    return match[1].replace('""','"') if match else url


def loaded_rows(path,sheet,data_only):
    book=load_workbook(path,read_only=True,data_only=data_only)
    try:
        yield from book[sheet].iter_rows(values_only=True)
    finally:
        book.close()


def useful_url(url):
    q=urlsplit(url)
    return q.scheme in ('http','https') and bool(q.hostname)


def kind(url):
    q=urlsplit(url)
    host=(q.hostname or '').lower()
    path=q.path.lower()
    if any(host==h or host.endswith('.'+h) for h in ['douyin.com','iesdouyin.com']):
        form='抖音图文' if '/note/' in path else '抖音视频' if path.startswith('/video/') else '抖音作品'
        return '抖音','非文章类',form
    if (host=='sohu.com' or host.endswith('.sohu.com')) and re.search(r'/a/\d+',path):
        return '搜狐','文章类','平台文章'
    if (host=='zhihu.com' or host.endswith('.zhihu.com')) and re.search(r'/p/\d+',path):
        return '知乎','文章类','专栏文章'
    return host.removeprefix('www.'),'待核类型','页面类型未核定'


def date_of(value):
    if isinstance(value,(date,datetime)):return value.isoformat()[:10]
    return date.fromisoformat(text(value)[:10]).isoformat()


def ingest(collector,ledger,config,output):
    aliases=config.get('url_aliases',{})
    sources=config.get('source_annotations',{})
    question_list=config['questions']
    by_question={q['text']:q['id'] for q in question_list}
    if len(by_question)!=len(question_list) or len({q['id'] for q in question_list})!=len(question_list):
        raise ValueError('固定题库的原始题干和题号必须一一对应')
    def source_fields(url):
        target=aliases.get(url,url)
        label,typ,form=kind(target)
        row=dict(site=label,content_type=typ,form=form)
        row.update({k:v for k,v in sources.get(url,sources.get(target,{})).items() if k in row})
        return row
    collector_sheet=config.get('collector_sheet','已完成结果')
    source=loaded_rows(collector,collector_sheet,True)
    header=next(source)
    if not set(COLUMNS)<=set(header):
        raise ValueError('采集表缺少这些表头：'+', '.join(set(COLUMNS)-set(header)))
    if len([h for h in header if h])!=len(set(h for h in header if h)):
        raise ValueError('采集表表头重复')
    col={name:get_column_letter(header.index(name)+1) for name in ('回答','引用标题','地址')}
    groups={}
    issues=[]
    run_ids=set()
    excluded=defaultdict(int)
    next_sample=1
    for index,values in enumerate(source,2):
        if not any(v is not None for v in values):continue
        row=dict(zip(header,values))
        if platform(row['平台'])!='DOUBAO':
            excluded['其他平台行']+=1
            continue
        run=text(row['Run 编号'])
        if config.get('run_id') and str(config['run_id'])!=run:
            excluded['其他批次行']+=1
            continue
        key=tuple(text(row[h]) for h in ('Run 编号','Job 编号','Attempt 编号','采集渠道'))
        if not all(key):
            raise ValueError(f'采集表第{index}行的 Run/Job/Attempt 或入口不全')
        run_ids.add(run)
        question=text(row['问题'])
        if question not in by_question:
            if config.get('exclude_questions') and question in config['exclude_questions']:
                excluded['经指定排除题目的来源行']+=1
                continue
            raise ValueError(f'固定题库找不到采集表第{index}行原题')
        body=row['回答'] if isinstance(row['回答'],str) and row['回答'].strip() else None
        day=date_of(row['采集时间'])
        timestamp=text(row['采集时间'])
        if key not in groups:
            groups[key]=dict(sample_id=f'DB{run}-{next_sample:02}',question_id=by_question[question],
                entry=key[3].upper(),date=day,platform='DOUBAO',body=body,locator=f'{collector.name}#{collector_sheet}!{col["回答"]}{index}',
                citations=[],raw_task=dict(run=run,job=key[1],attempt=key[2],timestamp=timestamp,first_source_row=index,last_source_row=index))
            next_sample+=1
        a=groups[key]
        if (a['question_id'],a['body'],a['date'])!=(by_question[question],body,day):
            raise ValueError(f'采集表第{index}行的同一任务正文、题号或日期不一致')
        a['raw_task']['last_source_row']=index
        url=text(row['地址'])
        if useful_url(url):
            a['citations'].append(dict(url=url,title=row['引用标题'] or url,locator=f'{collector.name}#{collector_sheet}!{col["引用标题"]}{index}:{col["地址"]}{index}',**source_fields(url)))
        elif text(row['引用标题']) or url:
            issues.append(dict(原表行=index,回答编号=a['sample_id'],引用标题=row['引用标题'],地址=url,说明='缺有效地址，保留证据行'))
    empty=[k for k,a in groups.items() if a['body'] is None and not a['citations']]
    for k in empty:
        a=groups.pop(k)
        task=a['raw_task']
        issues.append(dict(原表行=task['first_source_row'],回答编号=a['sample_id'],说明='任务既无正文也无可核引用，保留待复核记录'))
    excluded['无正文且无可核引用的任务数']=len(empty)
    if len(run_ids)!=1 or not groups:
        raise ValueError('单期周报必须选中一个有真实回答的 Run')
    ledger_sheet=config.get('ledger_sheet','已发布台账')
    published=[]
    rows=loaded_rows(ledger,ledger_sheet,False)
    header_regex={'序号','平台','链接'}
    columns=None
    for index,row in enumerate(rows,1):
        if columns is None:
            if header_regex<=set(row):
                columns={k:row.index(k) for k in header_regex}
                for optional in ('选题', '发布时间'):
                    if optional in row:
                        columns[optional] = row.index(optional)
            continue
        if not any(v is not None for v in row):continue
        seq=int(row[columns['序号']])
        url=ledger_url(row[columns['链接']])
        if not useful_url(url):
            raise ValueError(f'台账第{index}行链接为空或解析失败')
        site=text(row[columns['平台']])
        meta=source_fields(url)
        override=config.get('ledger_annotations',{}).get(str(seq),{})
        topic = text(row[columns['选题']]) if '选题' in columns else ''
        published_at = text(row[columns['发布时间']]) if '发布时间' in columns else ''
        published.append(dict(title=override.get('title',''),topic=topic,published_at=published_at,sequence=seq,url=url,site=site,content_type=override.get('content_type',meta['content_type']),
            form=override.get('form',meta['form']),in_scope=seq not in config.get('out_of_scope_sequences',[]),
            publisher_role='team',locator=f'{config.get("ledger_locator_prefix","金山台账")}#{ledger_sheet}!{get_column_letter(columns["链接"]+1)}{index}',scope_note='指定发布台账，按链接或作品ID匹配'))
    if not published:
        raise ValueError('指定发布台账没有可核记录')
    answers=list(groups.values())
    cutoff=max(a['date'] for a in answers)
    entries=planned_entries(config.get('expected_entries',['APP','WEB']))
    normalized=dict(brand=config['brand'],brand_aliases=config.get('brand_aliases',[]),platform='DOUBAO',cutoff=cutoff,
        scope_note=config.get('scope_note',f'{cutoff}豆包真实入口监测，{len(question_list)}题、{len(answers)}份回答。'),
        expected_entries=entries,url_aliases=aliases,questions=question_list,ledger=published,phases=[dict(id='run'+next(iter(run_ids)),label=cutoff+'监测',end=cutoff,answers=answers)],
        input_files=[dict(文件=p.name,SHA256=sha256(p.read_bytes()).hexdigest(),来源=origin,工作表=sheet,字段=fields)
            for p,origin,sheet,fields in [(collector,'用户指定采集原件',collector_sheet,'按表头读取任务编号、题库、正文及逐次引用'),
                (ledger,config.get('ledger_source','用户指定发布清单'),ledger_sheet,'序号、平台、链接')]])
    matrix=dict()
    for q in question_list:
        for entry in entries:
            matrix[q['id']+' '+entry]=sum(a['question_id']==q['id'] and a['entry']==entry for a in answers)
    audit=dict(入口矩阵=matrix,缺失和异常引用行=issues,排除行数=dict(excluded),回答任务=[dict(回答编号=a['sample_id'],**a['raw_task']) for a in answers])
    output.mkdir(parents=True,exist_ok=True)
    for name,doc in [('normalized.json',normalized),('intake-audit.json',audit)]:
        (output/name).write_text(json.dumps(doc,ensure_ascii=False,indent=2),encoding='utf-8')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ('collector','ledger','profile','out'):
        parser.add_argument('--'+arg,type=Path,required=True)
    args=parser.parse_args()
    ingest(args.collector,args.ledger,json.loads(args.profile.read_text(encoding='utf-8-sig')),args.out)
