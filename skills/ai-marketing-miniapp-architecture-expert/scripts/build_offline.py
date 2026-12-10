#!/usr/bin/env python3
"""Package a buildless, classic-script demo. Never downloads resources.
Dynamic assets opt in via {"files":[...]} and demoAsset(path).
This is not a framework bundler or a runtime/aesthetic validator.
"""
import argparse
import base64
import hashlib
from html import escape
from html.parser import HTMLParser
import json
import mimetypes
from pathlib import Path
import re
import sys
import tempfile
from urllib.parse import unquote, urlsplit

class PackageError(ValueError):
    pass

def inside(root, path):
    resolved = path.resolve()
    try:
        resolved.relative_to(root)
    except ValueError:
        raise PackageError('资源超出项目目录，拒绝读取: ' + str(path))
    if not resolved.is_file():
        raise PackageError('资源文件不存在: ' + str(path))
    return resolved

def data_uri(blob, mime):
    return 'data:' + mime + ';base64,' + base64.b64encode(blob).decode('ascii')

class Builder:
    def __init__(self, root, max_bytes):
        self.root = root.resolve()
        self.max_bytes = max_bytes
        self.resources = {}
        self.dynamic = {}
        self.warnings = []

    def path(self, value, directory):
        parts = urlsplit(value)
        if parts.scheme or parts.netloc:
            raise PackageError('离线打包不读取远程或特殊协议资源: ' + value[:140])
        raw = unquote(parts.path)
        if not raw:
            raise PackageError('资源地址为空: ' + value)
        candidate = self.root / raw.lstrip('/') if raw.startswith('/') else directory / raw
        return inside(self.root, candidate)

    def read(self, path):
        blob = path.read_bytes()
        if len(blob) > self.max_bytes:
            raise PackageError('单个资源超过允许体积，请先优化素材: ' + str(path))
        self.resources[str(path.relative_to(self.root))] = hashlib.sha256(blob).hexdigest()
        return blob

    def asset(self, value, directory):
        if value.startswith(('data:', '#')):
            return value
        path = self.path(value, directory)
        blob = self.read(path)
        mime = mimetypes.guess_type(path.name)[0] or 'application/octet-stream'
        fragment = urlsplit(value).fragment
        return data_uri(blob, mime) + ('#' + fragment if fragment else '')

    def css_file(self, path, stack=()):
        if path in stack:
            raise PackageError('CSS @import 循环: ' + str(path))
        return self.css(self.read(path).decode('utf-8-sig'), path.parent, stack + (path,))

    def css(self, source, directory, stack=()):
        # Resolve imports before other url() references so imported paths keep their own base.
        imports = re.compile(r'@import\s+(?:url\(\s*["\']?([^"\')]+)["\']?\s*\)|["\']([^"\']+)["\'])\s*([^;]*);', re.I)
        def import_css(match):
            path = self.path((match.group(1) or match.group(2)).strip(), directory)
            condition = match.group(3).strip()
            if condition and re.search(r'\b(layer|supports)\b', condition):
                raise PackageError('复杂CSS导入条件需先由项目构建链处理')
            content = self.css_file(path, stack)
            return ('@media ' + condition + '{' + content + '}') if condition else content
        source = imports.sub(import_css, source)
        if re.search(r'@import\b', source, re.I):
            raise PackageError('存在未处理的CSS @import，请先构建样式')
        pattern = re.compile(r'url\(\s*(["\']?)(.*?)\1\s*\)', re.I | re.S)
        return pattern.sub(lambda m: 'url("' + self.asset(m.group(2).strip(), directory) + '")', source)

    def manifest(self, filename):
        path = self.path(filename, self.root)
        value = json.loads(path.read_text(encoding='utf-8'))
        if not isinstance(value, dict) or not isinstance(value.get('files'), list):
            raise PackageError('资产清单格式应为 {"files":["assets/image.jpg"]}')
        for name in value['files']:
            if not isinstance(name, str):
                raise PackageError('资产清单条目必须是字符串')
            self.dynamic[name] = self.asset(name, self.root)

    def bootstrap(self):
        if not self.dynamic:
            return ''
        code = 'window.__DEMO_ASSETS__=' + json.dumps(self.dynamic, ensure_ascii=False, separators=(',', ':')) + ';'
        return '<script src="' + data_uri(code.encode('utf-8'), 'text/javascript') + '"></script>'

class Document(HTMLParser):
    def __init__(self, builder, entry):
        super().__init__(convert_charrefs=False)
        self.builder = builder
        self.directory = entry.parent
        self.parts = []
        self.style = None
        self.booted = False

    def markup(self, tag, attrs, closing=False):
        suffix = ''.join(' ' + key if val is None else ' ' + key + '="' + escape(val, quote=True) + '"' for key, val in attrs)
        return '<' + tag + suffix + ('/>' if closing else '>')

    def handle_starttag(self, tag, attrs):
        self.start(tag, attrs, False)

    def handle_startendtag(self, tag, attrs):
        self.start(tag, attrs, True)

    def start(self, tag, attrs, closing):
        values = dict(attrs)
        if tag == 'base':
            raise PackageError('带base的页面请先通过项目构建链生成可离线入口')
        if tag == 'meta' and values.get('http-equiv', '').lower() == 'content-security-policy':
            raise PackageError('页面有CSP，请在原构建链生成与策略兼容的离线包；不会自动放宽策略')
        if tag == 'iframe' or ('srcset' in values):
            raise PackageError('iframe/srcset需先由项目构建链处理；未生成不完整的离线包')
        if tag == 'script' and values.get('type', '').lower() == 'module':
            raise PackageError('模块脚本需先构建为离线可用资源；本工具不是模块打包器')
        if values.get('integrity'):
            raise PackageError('有SRI完整性声明，请由原构建链重新生成匹配的离线资源')
        if tag == 'script' and not self.booted:
            self.parts.append(self.builder.bootstrap())
            self.booted = True
        changed = []
        for key, value in attrs:
            if value is None:
                changed.append((key, value)); continue
            if tag == 'link' and key == 'href' and 'stylesheet' in values.get('rel', '').split():
                if value.startswith('data:'):
                    pass
                else:
                    source = self.builder.css_file(self.builder.path(value, self.directory))
                    value = data_uri(source.encode('utf-8'), 'text/css')
            elif tag == 'script' and key == 'src':
                if not value.startswith('data:'):
                    source = self.builder.read(self.builder.path(value, self.directory))
                    value = data_uri(source, 'text/javascript')
            elif key == 'src' and tag in {'img', 'source', 'audio', 'video', 'input'}:
                value = self.builder.asset(value, self.directory)
            elif key == 'poster' and tag == 'video':
                value = self.builder.asset(value, self.directory)
            elif tag == 'link' and key == 'href' and any(x in values.get('rel', '').split() for x in ['icon', 'apple-touch-icon']):
                value = self.builder.asset(value, self.directory)
            elif key == 'style':
                value = self.builder.css(value, self.directory)
            changed.append((key, value))
        self.parts.append(self.markup(tag, changed, closing))
        if tag == 'style':
            self.style = []

    def handle_endtag(self, tag):
        if tag == 'style' and self.style is not None:
            self.parts.append(self.builder.css(''.join(self.style), self.directory))
            self.style = None
        self.parts.append('</' + tag + '>')

    def handle_data(self, data):
        (self.style if self.style is not None else self.parts).append(data)

    def handle_entityref(self, name):
        self.handle_data('&' + name + ';')

    def handle_charref(self, name):
        self.handle_data('&#' + name + ';')

    def handle_comment(self, data):
        self.handle_data('<!--' + data + '-->')

    def handle_decl(self, decl):
        self.parts.append('<!' + decl + '>')

def build(root, entry, output, manifest=None, max_bytes=25 * 1024 * 1024):
    builder = Builder(Path(root), max_bytes)
    entry_path = builder.path(entry, builder.root)
    target = Path(output).resolve()
    if target == entry_path:
        raise PackageError('输出不得覆盖源入口')
    if manifest:
        builder.manifest(manifest)
    source = entry_path.read_text(encoding='utf-8-sig')
    document = Document(builder, entry_path)
    document.feed(source)
    document.close()
    result = ''.join(document.parts)
    if not document.booted and builder.dynamic:
        raise PackageError('动态资产清单存在，但页面没有脚本；请检查入口与清单')
    # All processing succeeds before touching the output.
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=target.parent, prefix=target.name + '.', suffix='.tmp', delete=False) as stream:
        stream.write(result)
        temporary = Path(stream.name)
    try:
        temporary.replace(target)
    finally:
        temporary.unlink(missing_ok=True)
    return {'output': str(target), 'bytes': target.stat().st_size, 'resources': builder.resources, 'dynamic_assets': len(builder.dynamic), 'runtime_verification': 'required; packaging does not verify business APIs, dynamic URLs or visual quality'}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', required=True)
    parser.add_argument('--entry', default='index.html')
    parser.add_argument('--output', required=True)
    parser.add_argument('--asset-manifest')
    args = parser.parse_args()
    try:
        report = build(args.root, args.entry, args.output, args.asset_manifest)
    except (PackageError, OSError, UnicodeError, json.JSONDecodeError) as error:
        print(json.dumps({'ok': False, 'error': str(error)}, ensure_ascii=False), file=sys.stderr)
        return 1
    print(json.dumps({'ok': True, **report}, ensure_ascii=False, indent=2))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
