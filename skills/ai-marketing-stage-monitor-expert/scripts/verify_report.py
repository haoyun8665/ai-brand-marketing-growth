from pathlib import Path
from html.parser import HTMLParser
import argparse,hashlib,json,re,subprocess
from report_engine import brief

class Audit(HTMLParser):
    def __init__(self):super().__init__();self.ids=[];self.hrefs=[];self.sections=[];self.css=[];self.style=False;self.scripts=[];self.script=False
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id'in a:self.ids.append(a['id'])
        if tag=='a'and'href'in a:self.hrefs.append(a['href'])
        if tag=='section':self.sections.append(a.get('id'))
        if tag=='style':self.style=True
        if tag=='script':self.script=True;self.scripts.append('')
    def handle_endtag(self,tag):
        if tag=='style':self.style=False
        if tag=='script':self.script=False
    def handle_data(self,value):
        if self.style:self.css.append(value)
        if self.script:self.scripts[-1]+=value

def verify(directory,analysis=None,node=None):
    directory=Path(directory);p=directory/'report.html';text=p.read_text();manifest=json.loads((directory/'report-manifest.json').read_text());d=Audit();d.feed(text)
    for source in [p,*directory.glob('*.csv')]:
        full=source.read_bytes().decode('utf-8-sig','strict')
        assert not re.search(r'[\u0080-\u009f\ufffd\x00-\x08\x0b\x0c\x0e-\x1f]',full),'Damaged encoding or control character: '+source.name
    if manifest.get('simulation'):assert '模拟演示' in text,'Simulation must be visible in the report'
    assert len(d.ids)==len(set(d.ids)),'Duplicate HTML anchors'
    assert d.sections==manifest['sections'],'Section order changed'
    for h in d.hrefs:
        if h.startswith('#'):assert h[1:]in d.ids,h
        elif ':'not in h:assert(directory/h).is_file(),h
        else:assert h.startswith(('https://','http://')),h
    assert hashlib.sha256(''.join(d.css).encode()).hexdigest()==manifest['css_sha256'],'Locked CSS changed'
    assert hashlib.sha256(p.read_bytes()).hexdigest()==manifest['report_sha256']
    for key,value in manifest['hero_metrics'].items():
        match=re.search(r'data-metric="'+key+r'">(\d+)',text);assert match and int(match[1])==value,key
    if analysis:
        data=json.loads(Path(analysis).read_text());raw=brief(data['answers'],data['citation_rows'])
        assert all(raw[key]==value for key,value in manifest['hero_metrics'].items()),'Hero does not reconcile to citation rows'
        assert sum(data['type_totals'].values())==raw['all_citations']
    if manifest['mode']=='overall':
        assert 'evidence'not in d.sections and d.sections[-1]=='next'
        assert '下一轮重点核对什么'not in text
        assert re.search(r'</tbody></table></div></div></section></div></main>',text),'Overall report does not end at implementation loop'
        hero=text.split('id="hero-cumulative"',1)[1].split('hero-basis',1)[0]
        assert 'class="rate"'not in hero,'Overall hero must omit metric subtitles'
    if node:
        for i,s in enumerate(d.scripts):
            path=directory/f'.verify-{i}.js';path.write_text(s)
            try:subprocess.run([node,'--check',str(path)],check=True,capture_output=True)
            finally:path.unlink()
    return {'passed':True,'mode':manifest['mode'],'hero_metrics':manifest['hero_metrics'],'section_count':len(d.sections),'locked_css':True,'arithmetic_reconciles':bool(analysis),'browser_visual_check_performed':False}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--report-dir',required=True);p.add_argument('--analysis');p.add_argument('--node');a=p.parse_args();r=verify(a.report_dir,a.analysis,a.node)
    (Path(a.report_dir)/'validation.json').write_text(json.dumps(r,ensure_ascii=False,indent=2));print(json.dumps(r,ensure_ascii=False))
