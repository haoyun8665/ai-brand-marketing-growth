"""Inspect every report text field and CSV for common decoding damage.

This is a blocking preflight, not an automatic text repair. Fix marked fields
against the original source; keep original workbooks and answers untouched.
"""
from pathlib import Path
from lxml import html
import argparse,csv,json,re

LATIN_BYTES=re.compile(r'[\u0080-\u00ff\u0152\u0153\u0160\u0161\u0178\u017d\u017e\u0192\u02c6\u02dc\u2013-\u2026\u2030\u2039\u203a\u20ac]{2,}')

def defects(text):
    reasons=[]
    if '\ufffd' in text:reasons.append('Unicode replacement character U+FFFD')
    if any(0x80<=ord(c)<=0x9f for c in text):reasons.append('C1 control character')
    if any(ord(c)<32 and c not in '\t\r\n' for c in text):reasons.append('unexpected control character')
    if any(0xd800<=ord(c)<=0xdfff for c in text):reasons.append('unpaired surrogate')
    if '锟斤拷' in text:reasons.append('common Chinese decoding artifact')
    for match in LATIN_BYTES.finditer(text):
        candidate=match.group()
        for codec in ['latin1','cp1252']:
            try:decoded=candidate.encode(codec).decode('utf-8','strict')
            except (UnicodeError,LookupError):continue
            if any('\u3400'<=c<='\u9fff' for c in decoded)or candidate.startswith(('â','ï','Ã'))and any('\u2000'<=c<='\u3000' for c in decoded):
                reasons.append('reversible UTF-8/Western-encoding mojibake')
                break
        if reasons and reasons[-1]=='reversible UTF-8/Western-encoding mojibake':break
    return list(dict.fromkeys(reasons))

def inspect(report,publications=None):
    report=Path(report);issues=[];fields=0;files=[]
    def check(value,path,location):
        nonlocal fields
        if not isinstance(value,str):return
        fields+=1;reasons=defects(value)
        if reasons:issues.append(dict(file=str(path),location=location,reasons=reasons,sample=value[:180]))
    def read(path):
        files.append(str(path))
        try:return path.read_bytes().decode('utf-8-sig','strict')
        except UnicodeDecodeError as e:
            issues.append(dict(file=str(path),location='file bytes',reasons=['not valid UTF-8'],sample=str(e)));return None
    text=read(report)
    if text is not None:
        root=html.fromstring(text)
        for i,node in enumerate(root.xpath('//text()[not(ancestor::script) and not(ancestor::style)]'),1):check(str(node),report,f'HTML text {i}')
        for node in root.iter():
            for name,value in node.attrib.items():check(value,report,f'{node.tag}@{name}')
    for path in sorted(report.parent.glob('*.csv')):
        text=read(path)
        if text is not None:
            for row,values in enumerate(csv.reader(text.splitlines()),1):
                for col,value in enumerate(values,1):check(value,path,f'CSV row {row}, column {col}')
    if publications:
        path=Path(publications);text=read(path)
        if text is not None:
            for row in json.loads(text):
                for key in ['topic','platform','published_at','updated_at']:check(row.get(key),path,f'publication {row.get("sequence")}.{key}')
    return dict(passed=not issues,files_checked=len(files),fields_checked=fields,issues=issues)

def assert_clean(report,publications=None):
    result=inspect(report,publications)
    if result['issues']:
        first=result['issues'][0]
        raise AssertionError(f'文本编码检查未通过，共{len(result["issues"])}处：{first["file"]} {first["location"]}；'+', '.join(first['reasons']))
    return {k:v for k,v in result.items()if k!='issues'}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--html',type=Path,required=True);p.add_argument('--publications',type=Path);p.add_argument('--out',type=Path);a=p.parse_args()
    result=inspect(a.html,a.publications)
    if a.out:a.out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False));raise SystemExit(0 if result['passed']else 1)
