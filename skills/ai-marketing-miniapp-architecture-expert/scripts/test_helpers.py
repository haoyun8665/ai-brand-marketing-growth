#!/usr/bin/env python3
"""Maintenance tests for helper invariants, never a visual quality score."""
import base64
from html.parser import HTMLParser
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from build_offline import build, PackageError
from audit_demo import Audit

class Tags(HTMLParser):
    def __init__(self): super().__init__(); self.tags = []
    def handle_starttag(self, tag, attrs): self.tags.append((tag,dict(attrs)))

def decoded(value):
    return base64.b64decode(value.split(',',1)[1])

class Helpers(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='miniapp-helper-test-')
        self.root = Path(self.temp.name) / 'project'; self.root.mkdir()
        self.output = Path(self.temp.name) / 'offline.html'
    def tearDown(self): self.temp.cleanup()
    def write(self, name, data):
        file = self.root / name; file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(data if isinstance(data,bytes) else data.encode('utf-8')); return file
    def document(self, html): self.write('index.html', html)
    def parse_output(self):
        tags = Tags(); tags.feed(self.output.read_text()); return tags.tags

    def test_static_dynamic_images_and_script_order_are_preserved(self):
        image = b'<svg xmlns="http://www.w3.org/2000/svg"><rect width="20" height="20"/></svg>'
        self.write('assets/图一.svg',image)
        first = 'window.order=["first"];'; second = 'window.order.push("second");'
        self.write('one.js',first); self.write('two.js',second)
        self.write('assets.json',json.dumps({'files':['assets/图一.svg']},ensure_ascii=False))
        self.document('<!doctype html><html><body><img src="assets/图一.svg?v=1"><script src="one.js"></script><script src="two.js"></script></body></html>')
        report = build(self.root,'index.html',self.output,'assets.json')
        tags = self.parse_output(); images=[a['src'] for t,a in tags if t=='img']
        self.assertEqual(decoded(images[0]),image)
        scripts=[decoded(a['src']).decode() for t,a in tags if t=='script']
        self.assertEqual(scripts[-2:],[first,second])
        mapping=json.loads(scripts[0].split('=',1)[1].rstrip(';'))
        self.assertEqual(decoded(mapping['assets/图一.svg']),image)
        self.assertEqual(report['dynamic_assets'],1)

    def test_nested_css_images_fonts_and_media_import(self):
        self.write('styles/base.css','@import "nested.css" screen;body{background:url("../assets/bg.svg")}')
        self.write('styles/nested.css','@font-face{font-family:test;src:url("../assets/font.woff2")}')
        self.write('assets/bg.svg','<svg/>'); self.write('assets/font.woff2',b'font-test')
        self.document('<html><head><link rel="stylesheet" href="styles/base.css"></head><body></body></html>')
        build(self.root,'index.html',self.output)
        css=decoded(next(a['href'] for t,a in self.parse_output() if t=='link')).decode()
        self.assertIn('@media screen{',css)
        self.assertNotIn('../assets/',css)
        self.assertIn(base64.b64encode(b'font-test').decode(),css)
        self.assertIn(base64.b64encode(b'<svg/>').decode(),css)

    def test_missing_asset_does_not_replace_previous_output(self):
        self.document('<img src="missing.png">'); self.output.write_text('previous')
        with self.assertRaises(PackageError): build(self.root,'index.html',self.output)
        self.assertEqual(self.output.read_text(),'previous')

    def test_path_escape_and_symlink_escape_are_rejected(self):
        outside=Path(self.temp.name)/'private.txt'; outside.write_text('not-for-output')
        for ref in ['../private.txt','assets/private.txt']:
            if ref.startswith('assets/'):
                (self.root/'assets').mkdir(exist_ok=True); (self.root/ref).symlink_to(outside)
            self.document('<img src="'+ref+'">')
            with self.assertRaises(PackageError): build(self.root,'index.html',self.output)
        self.assertFalse(self.output.exists())

    def test_remote_resource_is_not_fetched_or_silently_left(self):
        self.document('<script src="https://example.invalid/app.js"></script>')
        with self.assertRaises(PackageError): build(self.root,'index.html',self.output)
        self.assertFalse(self.output.exists())

    def test_module_scripts_require_build_chain(self):
        self.document('<script type="module">import x from "./x.js";</script>')
        with self.assertRaises(PackageError): build(self.root,'index.html',self.output)

    def test_csp_and_integrity_are_not_weakened(self):
        for html in ['<meta http-equiv="Content-Security-Policy" content="script-src \'self\'">','<script src="x.js" integrity="sha256-test"></script>']:
            self.document(html)
            with self.assertRaises(PackageError): build(self.root,'index.html',self.output)

    def test_css_import_cycle_is_rejected(self):
        self.write('a.css','@import "b.css";'); self.write('b.css','@import "a.css";')
        self.document('<link rel="stylesheet" href="a.css">')
        with self.assertRaises(PackageError): build(self.root,'index.html',self.output)

    def test_source_entry_cannot_be_overwritten(self):
        self.document('<h1>keep</h1>')
        with self.assertRaises(PackageError): build(self.root,'index.html',self.root/'index.html')
        self.assertEqual((self.root/'index.html').read_text(),'<h1>keep</h1>')

    def test_web_audit_distinguishes_missing_and_network_dependencies(self):
        self.document('<img src="missing.png"><script src="https://example.invalid/x.js"></script>')
        audit=Audit(self.root); audit.web('index.html')
        self.assertEqual(len(audit.errors),1)
        self.assertTrue(any('example.invalid' in item for item in audit.warnings))

    def test_native_structure_and_upload_limitations(self):
        self.write('project.config.json',json.dumps({'miniprogramRoot':'mini/','appid':''}))
        self.write('mini/app.json',json.dumps({'pages':['pages/home/index'],'tabBar':{'list':[{'pagePath':'pages/home/index','iconPath':'icon.png'}]}}))
        self.write('mini/app.js','App({});');self.write('mini/icon.png',b'icon')
        for ext,body in [('js','Page({});'),('json','{}'),('wxml','<view/>'),('wxss','')]: self.write('mini/pages/home/index.'+ext,body)
        audit=Audit(self.root);audit.native();self.assertEqual(audit.errors,[])
        self.assertTrue(any('AppID' in item for item in audit.warnings))
        (self.root/'mini/pages/home/index.wxml').unlink()
        audit=Audit(self.root);audit.native();self.assertTrue(audit.errors)

    def test_cli_failure_returns_nonzero_and_json(self):
        self.document('<img src="missing.png">')
        command=[sys.executable,str(Path(__file__).with_name('build_offline.py')),'--root',str(self.root),'--output',str(self.output)]
        result=subprocess.run(command,text=True,capture_output=True)
        self.assertNotEqual(result.returncode,0);self.assertFalse(json.loads(result.stderr)['ok'])

if __name__ == '__main__':
    unittest.main(verbosity=2)
