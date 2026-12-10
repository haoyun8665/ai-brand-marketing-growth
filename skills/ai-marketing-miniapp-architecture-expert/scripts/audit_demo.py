#!/usr/bin/env python3
"""Read-only static resource/native structure audit; not visual or runtime proof."""
import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

class Audit:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.errors = []
        self.warnings = []
        self.checked = set()

    def local(self, value, parent, label):
        if not value or value.startswith(('data:', '#', 'mailto:', 'tel:')):
            return None
        parts = urlsplit(value)
        if parts.scheme or parts.netloc:
            self.warnings.append(label + ': 需要网络或特殊协议 ' + value[:120]); return None
        file = (self.root / unquote(parts.path).lstrip('/') if parts.path.startswith('/') else parent / unquote(parts.path)).resolve()
        try: file.relative_to(self.root)
        except ValueError:
            self.errors.append(label + ': 超出项目目录'); return None
        if not file.is_file(): self.errors.append(label + ': 缺少文件 ' + str(file.relative_to(self.root))); return None
        self.checked.add(str(file.relative_to(self.root)))
        return file

    def css(self, file):
        content = file.read_text(encoding='utf-8-sig')
        for match in re.finditer(r'url\(\s*(["\']?)(.*?)\1\s*\)', content, re.I | re.S):
            self.local(match.group(2).strip(), file.parent, 'CSS资源')
        if re.search(r'@import\b', content): self.warnings.append('CSS存在导入，需构建或离线打包检查其嵌套资源')

    def web(self, entry):
        file = self.local(entry, self.root, 'HTML入口')
        if not file: return
        audit = self
        class Scan(HTMLParser):
            def handle_starttag(self, tag, attrs):
                values = dict(attrs)
                refs = []
                if tag in {'script','img','audio','video','source','iframe'}: refs.append(('src', values.get('src')))
                if tag == 'video': refs.append(('poster', values.get('poster')))
                if tag == 'link' and any(x in values.get('rel','').split() for x in ['stylesheet','icon','apple-touch-icon']): refs.append(('href',values.get('href')))
                for attr, value in refs:
                    if value:
                        item = audit.local(value, file.parent, tag + '.' + attr)
                        if item and tag == 'link' and 'stylesheet' in values.get('rel','').split(): audit.css(item)
                if 'srcset' in values: audit.warnings.append('srcset候选图需要构建链和实际渲染检查')
        scanner = Scan(); scanner.feed(file.read_text(encoding='utf-8-sig'))
        manifest = self.root / 'assets.json'
        if manifest.is_file():
            value = json.loads(manifest.read_text(encoding='utf-8'))
            if not isinstance(value,dict) or not isinstance(value.get('files'),list): self.errors.append('assets.json必须包含files数组')
            else:
                for item in value['files']:
                    if not isinstance(item,str): self.errors.append('资产清单含非字符串条目')
                    else: self.local(item,self.root,'动态资产')
        self.warnings.append('静态检查不执行脚本，动态URL、API、CSS内联资源与交互须实际验证')

    def native(self):
        project_file = self.root / 'project.config.json'
        project = json.loads(project_file.read_text(encoding='utf-8'))
        subdir = project.get('miniprogramRoot', './')
        native = (self.root / subdir).resolve()
        try: native.relative_to(self.root)
        except ValueError: self.errors.append('miniprogramRoot超出工程目录'); return
        app_file = self.local(str((native / 'app.json').relative_to(self.root)), self.root, '原生配置')
        if not app_file: return
        app = json.loads(app_file.read_text(encoding='utf-8'))
        pages = list(app.get('pages',[]))
        for group in app.get('subPackages', app.get('subpackages', [])):
            pages.extend(group['root'].rstrip('/') + '/' + page for page in group.get('pages',[]))
        if not pages: self.errors.append('app.json未声明页面')
        for page in pages:
            for extension in ['.js','.json','.wxml','.wxss']:
                item = self.local(str((native / (page + extension)).relative_to(self.root)), self.root, '原生页面')
                if item and extension == '.json': json.loads(item.read_text(encoding='utf-8'))
        for tab in app.get('tabBar',{}).get('list',[]):
            if tab.get('pagePath') not in pages: self.errors.append('底栏引用未声明的页面: ' + str(tab.get('pagePath')))
            for field in ['iconPath','selectedIconPath']:
                if tab.get(field): self.local(str((native / tab[field]).relative_to(self.root)),self.root,'底栏图标')
        self.local(str((native / 'app.js').relative_to(self.root)),self.root,'原生入口')
        if not re.fullmatch(r'wx[a-zA-Z0-9]{16}',str(project.get('appid',''))): self.warnings.append('未绑定可识别的正式AppID，不能据此称已可上传')
        self.warnings.append('结构检查不等同于官方编译、完整打包、真机验证、云权限验证或审核发布')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',required=True)
    parser.add_argument('--entry',default='index.html')
    parser.add_argument('--native',action='store_true')
    args = parser.parse_args(); audit = Audit(args.root)
    try:
        audit.native() if args.native else audit.web(args.entry)
    except (OSError, UnicodeError, ValueError, KeyError, TypeError) as error:
        audit.errors.append(str(error))
    print(json.dumps({'ok':not audit.errors,'mode':'native' if args.native else 'web','checked_files':sorted(audit.checked),'errors':audit.errors,'warnings':list(dict.fromkeys(audit.warnings)),'visual_review':'required','runtime_interaction_review':'required'},ensure_ascii=False,indent=2))
    return 1 if audit.errors else 0
if __name__ == '__main__':
    raise SystemExit(main())
