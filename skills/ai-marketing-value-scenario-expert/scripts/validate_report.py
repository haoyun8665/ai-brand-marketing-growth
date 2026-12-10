#!/usr/bin/env python3
"""Check report structure and references; this does not verify evidence or reasoning."""
from __future__ import annotations

import argparse
from html.parser import HTMLParser
from pathlib import Path
import re
import sys

FIELDS = ('购买任务与触发', '为什么考虑该品牌', '选择取舍与不适合', 'AI介入与下一步')
OPENING = ('整体概述', '行业篇', '用户篇', '地域市场篇')
VOID = {'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}


class Node:
    def __init__(self, tag='', attrs=()):
        self.tag, self.attrs, self.children = tag, dict(attrs), []

    def text(self):
        return ''.join(x.text() if isinstance(x, Node) else x for x in self.children)

    def all(self, tag=None, cls=None):
        result=[]
        for child in self.children:
            if isinstance(child, Node):
                if (tag is None or child.tag == tag) and (cls is None or cls in (child.attrs.get('class') or '').split()):
                    result.append(child)
                result.extend(child.all(tag, cls))
        return result


class Document(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.root=Node()
        self.stack=[self.root]
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        node=Node(tag, attrs)
        self.stack[-1].children.append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        for i in range(len(self.stack)-1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        self.stack[-1].children.append(data)


def norm(text):
    return re.sub(r'\s+', '', text)


def validate(path: Path, expected_brand: str, *, allow_test_fixture=False) -> list[str]:
    html=path.read_text(encoding='utf-8-sig')
    doc=Document(html).root
    errors=[]
    if not expected_brand.strip():
        errors.append('missing expected brand; use --brand')
    else:
        expected=norm(expected_brand)+'GEO高价值决策场景卡'
        for tag in ('title','h1'):
            nodes=doc.all(tag)
            if len(nodes)!=1 or norm(nodes[0].text())!=expected:
                errors.append('brand mismatch in '+tag)
    if 'FORMAT_TEST_ONLY' in html and not allow_test_fixture:
        errors.append('installation fixture cannot be delivered as a customer report')
    if not re.search(r'<!doctype\s+html',html,re.I):
        errors.append('missing HTML doctype')
    if not doc.all('html') or doc.all('html')[0].attrs.get('lang')!='zh-CN':
        errors.append('missing zh-CN language')
    if not any((n.attrs.get('charset') or '').lower()=='utf-8' for n in doc.all('meta')):
        errors.append('missing UTF-8 charset')
    if not any(n.attrs.get('name')=='viewport' for n in doc.all('meta')):
        errors.append('missing viewport metadata')
    if 'GEO高价值场景本质' not in doc.text():
        errors.append('missing commercial essence')
    headings=[n.text().strip() for n in doc.all('h3')]
    if headings[:4]!=list(OPENING):
        errors.append('missing or reordered background chapters')
    if re.search(r'\{\{[^}]+\}\}',html):
        errors.append('unresolved template token')
    for n in doc.all():
        if n.tag in {'script','link','iframe','object','embed','base'}:
            errors.append('executable or external resource element: '+n.tag)
        if any(k.startswith('on') for k in n.attrs):
            errors.append('event handler found')
        for k,v in n.attrs.items():
            if k in {'src','srcset','poster','data'} and v and not v.startswith('data:'):
                errors.append('report loads a non-embedded resource')
            if k=='href' and v and re.sub(r'\s+','',v).lower().startswith(('javascript:','data:')):
                errors.append('executable hyperlink found')
        classes=(n.attrs.get('class') or '').split()
        if {'value-bars','value-bar','bar-fill','ring'} & set(classes) or 'data-score' in n.attrs:
            errors.append('unsupported score or value bar')
    css=''.join(n.text() for n in doc.all('style'))
    if re.search(r'@import\b|url\s*\(',css,re.I):
        errors.append('non-self-contained CSS resource')
    ids=[n.attrs['id'] for n in doc.all() if n.attrs.get('id')]
    if len(ids)!=len(set(ids)):
        errors.append('duplicate HTML IDs')
    footers=doc.all(cls='closing-note')
    if len(footers)!=1:
        errors.append('expected one closing note')
    catalog=footers[0].all(cls='sources-list') if footers else []
    source_ids={n.attrs.get('id') for group in catalog for n in group.all('li') if re.fullmatch(r'S\d{2,}',n.attrs.get('id',''))}
    if not source_ids:
        errors.append('missing source records with S01-style IDs')
    all_refs=doc.all('a','source-ref')
    for ref in all_refs:
        href=ref.attrs.get('href','')
        if not href.startswith('#') or href[1:] not in source_ids:
            errors.append('unresolved source reference: '+href)
    cards=doc.all('article','scenario-card')
    if not 1<=len(cards)<=6:
        errors.append('expected 1–6 supported scenario cards')
    for i,card in enumerate(cards,1):
        sid=f'G{i:02}'
        labels=card.all(cls='scenario-id')
        if len(labels)!=1 or labels[0].text().strip()!=sid:
            errors.append(sid+' missing or nonconsecutive scenario ID')
        logic=card.all(cls='commercial-logic')
        if len(logic)!=1 or '为什么是这个场景' not in logic[0].text() or not norm(logic[0].text().replace('为什么是这个场景','')):
            errors.append(sid+' missing business rationale')
        boxes=card.all(cls='meta-box')
        if len(boxes)!=4:
            errors.append(sid+' must have four decision fields')
        for field in FIELDS:
            found=[b for b in boxes if any(n.text().strip()==field for n in b.all(cls='label'))]
            if len(found)!=1 or not found[0].all(cls='value') or not found[0].all(cls='value')[0].text().strip():
                errors.append(sid+' missing field content: '+field)
        brand_box=[b for b in boxes if any(n.text().strip()=='为什么考虑该品牌' for n in b.all(cls='label'))]
        if not brand_box or not brand_box[0].all('a','source-ref'):
            errors.append(sid+' missing source reference beside brand rationale')
    return list(dict.fromkeys(errors))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('report',type=Path)
    parser.add_argument('--brand',required=True)
    args=parser.parse_args()
    try:
        errors=validate(args.report,args.brand)
    except (OSError,UnicodeError) as e:
        print('ERROR: '+str(e),file=sys.stderr)
        return 2
    for error in errors:
        print('ERROR: '+error)
    if errors:
        return 1
    print('PASS: report structure and source references validated; evidence and reasoning require review')
    return 0


if __name__=='__main__':
    raise SystemExit(main())
