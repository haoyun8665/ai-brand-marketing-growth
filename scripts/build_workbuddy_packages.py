#!/usr/bin/env python3
"""Build complete WorkBuddy packages with native display fields; no network or credentials."""
from pathlib import Path
import argparse,hashlib,json,re,zipfile

ROOT=Path(__file__).resolve().parents[1]

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--out',type=Path,default=ROOT/'dist');args=ap.parse_args()
    args.out.mkdir(parents=True,exist_ok=True);records=[]
    for profile_path in sorted((ROOT/'skills').glob('*/agents/workbuddy.json')):
        folder=profile_path.parents[1];profile=json.loads(profile_path.read_text('utf-8'))
        text=(folder/'SKILL.md').read_text('utf-8-sig').replace('\r\n','\n');m=re.match(r'^---\n([\s\S]*?)\n---\n?([\s\S]*)$',text)
        if not m:raise ValueError('Invalid SKILL frontmatter: '+str(folder))
        skill_id=re.search(r'^name:\s*([a-z0-9-]+)\s*$',m[1],re.M).group(1)
        version=(folder/'VERSION').read_text().strip()
        fields={k:v for k,v in profile.items() if k not in ('step','chinese_name','upstream_version')}
        fields['version']=version
        if any(re.search(r'^'+re.escape(k)+r'\s*:',m[1],re.M)for k in fields):raise ValueError('Duplicate host metadata: '+skill_id)
        front=m[1]+'\n'+'\n'.join(k+': '+json.dumps(v,ensure_ascii=False)for k,v in fields.items())
        entry=('---\n'+front+'\n---\n'+m[2]).encode('utf-8')
        archive=args.out/(skill_id+'-v'+version+'.zip');count=0
        with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED)as z:
            for p in sorted(folder.rglob('*')):
                if not p.is_file()or any(x in p.parts for x in ('__pycache__','.git','.DS_Store'))or p.suffix=='.pyc':continue
                if p.is_symlink():raise ValueError('Symlinks are not distributable: '+str(p))
                relative=p.relative_to(folder);data=entry if relative.as_posix()=='SKILL.md'else p.read_bytes()
                info=zipfile.ZipInfo(skill_id+'/'+relative.as_posix(),date_time=(2026,12,10,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16
                z.writestr(info,data);count+=1
        records.append({'step':profile['step'],'id':skill_id,'title':profile['display_name'],'description':profile['description_zh'],'version':version,'archive':archive.name,'files':count,'sha256':hashlib.sha256(archive.read_bytes()).hexdigest()})
    records.sort(key=lambda x:x['step']);(args.out/'workbuddy-packages.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(records,ensure_ascii=False))

if __name__=='__main__':main()
