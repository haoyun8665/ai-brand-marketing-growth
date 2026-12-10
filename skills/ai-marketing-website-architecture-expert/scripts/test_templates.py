#!/usr/bin/env python3
"""Offline UI regressions; run `python scripts/test_templates.py` (stdlib only).

Never fetches image URLs. Browser layout, keyboard behaviour and image-error
behaviour also need visual QA.
"""
import copy
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('website_generator', ROOT / 'scripts/generate_website.py')
GENERATOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(GENERATOR)
TEMPLATES = ('editorial', 'quiet_luxury', 'institutional', 'clinical', 'signal', 'cultural', 'material', 'spatial', 'architectural', 'organic', 'apple_glass', 'atelier', 'swiss_poster', 'architecture', 'color_pop')


class Document(HTMLParser):
    def __init__(self, markup):
        super().__init__(convert_charrefs=True)
        self.elements, self.copy, self.stack = [], [], []
        self.feed(markup)

    def handle_starttag(self, tag, attrs):
        self.elements.append((tag, dict(attrs)))
        if tag not in {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.elements.append((tag, dict(attrs)))

    def handle_endtag(self, tag):
        if tag in self.stack:
            self.stack = self.stack[:len(self.stack) - 1 - self.stack[::-1].index(tag)]

    def handle_data(self, data):
        if not {'style', 'script'}.intersection(self.stack):
            self.copy.append(data)

    @property
    def text(self):
        return ' '.join(self.copy)

    def by_class(self, name):
        return [(tag, attrs) for tag, attrs in self.elements if name in attrs.get('class', '').split()]


def render(data):
    return GENERATOR.generate_html(
        data['brand'], data['pain_points'], data['services'], data.get('solution_steps', []),
        data.get('advantages', []), data.get('packages', []), data.get('cases', []), data['contact'],
        GENERATOR.get_style_config(data), data.get('hero_image_url'), GENERATOR.resolve_template(data), data.get('media', {}))


def contrast(a, b):
    """Independent sRGB luminance calculation, not the generator's own helper."""
    def luminance(color):
        digits = color.lstrip('#')
        if len(digits) == 3:
            digits = ''.join(c * 2 for c in digits)
        channels = [int(digits[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        channels = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in channels]
        return sum(v * weight for v, weight in zip(channels, (.2126, .7152, .0722)))
    high, low = sorted((luminance(a), luminance(b)), reverse=True)
    return (high + .05) / (low + .05)


class WebsiteRegressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT / 'examples/brand_data.json').read_text(encoding='utf-8'))
        cls.css = (ROOT / 'assets/ui.css').read_text(encoding='utf-8')
        cls.js = (ROOT / 'assets/ui.js').read_text(encoding='utf-8')

    def assert_document_integrity(self, markup):
        doc = Document(markup)
        ids = [attrs['id'] for _, attrs in doc.elements if attrs.get('id')]
        duplicates = [key for key, count in Counter(ids).items() if count > 1]
        self.assertFalse(duplicates, f'Duplicate HTML IDs: {duplicates}')
        for _, attrs in doc.elements:
            href = attrs.get('href', '')
            if href.startswith('#'):
                self.assertIn(href[1:], ids, f'Dead fragment link: {href}')
            for key in ('aria-controls', 'aria-labelledby', 'aria-describedby'):
                for target in attrs.get(key, '').split():
                    self.assertIn(target, ids, f'Dead {key}: {target}')
        return doc

    def assert_contrast_tokens(self, config):
        tokens = GENERATOR.semantic_tokens(config)
        pairs = [(ink, surface) for ink in ('text-color', 'muted-text') for surface in ('background-color', 'surface-color', 'surface-alt')]
        pairs += [('on-primary', 'primary-color'), ('on-accent', 'accent-color'), ('on-inverse', 'inverse-bg'), ('inverse-muted', 'inverse-bg')]
        for ink, surface in pairs:
            ratio = contrast(tokens[ink], tokens[surface])
            self.assertGreaterEqual(ratio, 4.5, f'{ink} {tokens[ink]} on {surface} {tokens[surface]}: {ratio:.3f}:1')
        return tokens

    def test_all_presets_have_readable_semantic_colors(self):
        palettes = set()
        for template in TEMPLATES:
            with self.subTest(template=template):
                config = GENERATOR.get_style_config({'template': template})
                palettes.add(config['primary_color'])
                tokens = self.assert_contrast_tokens(config)
                data = copy.deepcopy(self.data)
                data.update(template=template, brand_style=template)
                markup = render(data)
                self.assert_document_integrity(markup)
                self.assertIn(f'data-template="{template}"', markup)
                for key in tokens:
                    self.assertIn(f'--{key}:', markup)
        self.assertEqual(len(palettes), len(TEMPLATES))

    def test_custom_themes_near_aa_boundary_dark_and_midtone(self):
        themes = [('#ffffff', '#747474'), ('#101010', '#111111'), ('#fff', '#000'), ('#888888', '#777777'), ('#5f6b63', '#f0f0f0')]
        for background, ink in themes:
            with self.subTest(background=background, ink=ink):
                self.assert_contrast_tokens(GENERATOR.get_style_config({'theme_mode': 'merge', 'theme': {'background_color': background, 'text_color': ink}}))
        for primary in ('#555555', '#777777', '#ffffff', '#000000'):
            with self.subTest(primary=primary):
                self.assert_contrast_tokens(GENERATOR.get_style_config({'theme': {'primary_color': primary}}))

    def test_template_precedence_aliases_and_unknown_fallback(self):
        self.assertEqual(GENERATOR.resolve_template({'template': 'signal', 'brand_style': 'clinical'}), 'signal')
        self.assertEqual(GENERATOR.get_style_config({'template': 'signal', 'brand_style': 'clinical'}), GENERATOR.get_style_config({'brand_style': 'signal'}))
        aliases = {'traditional': 'cultural', 'modern': 'editorial', 'tech': 'signal', 'minimalist': 'editorial', 'luxury': 'quiet_luxury', 'nature': 'organic', 'vibrant': 'signal', 'glassmorphism': 'apple_glass', 'liquid_glass': 'apple_glass', 'apple': 'apple_glass', 'warm_luxury': 'atelier', 'swiss': 'swiss_poster', 'architecture_editorial': 'architecture', 'playful': 'color_pop'}
        for alias, canonical in aliases.items():
            with self.subTest(alias=alias):
                self.assertEqual(GENERATOR.resolve_template({'brand_style': alias}), canonical)
                self.assertEqual(GENERATOR.get_style_config({'brand_style': alias}), GENERATOR.get_style_config({'brand_style': canonical}))
        self.assertEqual(GENERATOR.resolve_template({'brand_style': 'unknown'}), 'editorial')

    def test_theme_modes_and_legacy_color_input(self):
        custom = {'primary_color': '#123456', 'accent_color': '#fedcba'}
        for selector in ({'brand_style': 'clinical'}, {'template': 'clinical'}):
            default = GENERATOR.get_style_config(selector)
            self.assertEqual(GENERATOR.get_style_config({**selector, 'theme': custom}), default)
            for mode in ('merge', 'override'):
                with self.subTest(selector=selector, mode=mode):
                    config = GENERATOR.get_style_config({**selector, 'theme': custom, 'theme_mode': mode})
                    self.assertEqual(config['primary_color'], custom['primary_color'])
                    self.assertEqual(config['accent_color'], custom['accent_color'])
                    self.assertEqual(config['background_color'], default['background_color'])
                    self.assert_contrast_tokens(config)
        self.assertEqual(GENERATOR.get_style_config({'theme': custom})['primary_color'], custom['primary_color'])

    def test_editorial_keeps_the_white_canvas_with_imported_brand_colors(self):
        data = {
            "template": "editorial",
            "theme_mode": "merge",
            "theme": {"background_color": "#F4F7F1", "primary_color": "#075A43"},
        }
        for config in ({}, data):
            tokens = self.assert_contrast_tokens(GENERATOR.get_style_config(config))
            for key in ("background-color", "surface-color", "surface-alt", "nav-bg"):
                self.assertEqual(tokens[key].lower(), "#ffffff")
        merged = GENERATOR.get_style_config(data)
        self.assertEqual(merged["primary_color"], "#075A43")
        explicit = GENERATOR.get_style_config({**data, "theme_mode": "override"})
        self.assertEqual(explicit["background_color"], "#F4F7F1")

    def test_invalid_theme_colors_are_rejected(self):
        for color in ('123456', 'red', '#12gggg', '#123456; color:red'):
            with self.subTest(color=color), self.assertRaises(ValueError):
                GENERATOR.semantic_tokens(GENERATOR.get_style_config({'theme': {'primary_color': color}}))

    def test_no_media_fallback_is_a_real_service_index(self):
        data = copy.deepcopy(self.data)
        data.pop('media', None)
        data.pop('hero_image_url', None)
        doc = self.assert_document_integrity(render(data))
        self.assertTrue(doc.by_class('hero-media-fallback'))
        links = doc.by_class('hero-service-link')
        self.assertEqual(len(links), min(4, len(data['services'])))
        for i, (_, attrs) in enumerate(links):
            self.assertEqual(attrs['data-service-target'], data['services'][i]['id'])
            self.assertIn(data['services'][i]['title'], doc.text)
        self.assertFalse(any(tag == 'img' for tag, _ in doc.elements))
        self.assertNotIn('专业服务，品质保证', doc.text)

    def test_empty_optional_sections_do_not_leave_links_or_ids(self):
        data = copy.deepcopy(self.data)
        for key in ('solution_steps', 'advantages', 'packages', 'cases'):
            data[key] = []
        data['media'] = {}
        data.pop('hero_image_url', None)
        doc = self.assert_document_integrity(render(data))
        ids = {attrs.get('id') for _, attrs in doc.elements}
        for optional in ('solution', 'advantages', 'packages', 'cases', 'gallery'):
            self.assertNotIn(optional, ids)
        for required in ('hero', 'services', 'contact', 'main'):
            self.assertIn(required, ids)

    def test_original_visible_content_survives_generation(self):
        doc = Document(render(self.data))
        brand = self.data['brand']
        expected = [brand[k] for k in ('name', 'slogan', 'slogan_subtitle', 'description') if brand.get(k)]
        for stat in brand.get('stats', []):
            expected.extend(stat.values())
        for key in ('pain_points', 'services', 'solution_steps', 'advantages', 'packages', 'cases'):
            for entry in self.data.get(key, []):
                for field, value in entry.items():
                    if field in {'id', 'icon', 'featured'}:
                        continue
                    expected.extend(value if isinstance(value, list) else [value])
        expected.extend(self.data['contact'].values())
        for value in expected:
            with self.subTest(copy=str(value)[:40]):
                self.assertIn(str(value), doc.text)

    def test_user_text_is_escaped_and_cannot_create_markup(self):
        data = copy.deepcopy(self.data)
        payload = '文字 <audit-probe data-x="a"> & "引号" </audit-probe><script>probe()</script>'
        data['brand'].update(name=payload, slogan=payload, slogan_subtitle=payload, description=payload)
        data['brand']['stats'] = [{'number': payload, 'label': payload}]
        for key in ('pain_points', 'services', 'solution_steps', 'advantages', 'packages', 'cases'):
            for entry in data[key]:
                for field, value in list(entry.items()):
                    if field in {'id', 'icon', 'featured'}:
                        continue
                    entry[field] = [payload] if isinstance(value, list) else payload
        data['contact'].update({key: payload for key in data['contact']})
        data['media']['hero']['alt'] = payload
        data['media']['gallery'][0]['alt'] = payload
        markup = render(data)
        doc = self.assert_document_integrity(markup)
        self.assertIn(payload, doc.text)
        self.assertFalse(any(tag == 'audit-probe' for tag, _ in doc.elements))
        self.assertEqual(sum(tag == 'script' for tag, _ in doc.elements), 1)
        self.assertIn('&lt;audit-probe', markup)

    def test_ids_do_not_trust_duplicate_or_hostile_service_ids(self):
        ordinary = self.assert_document_integrity(render(self.data))
        ids = {attrs.get('id') for _, attrs in ordinary.elements}
        for service in self.data['services']:
            self.assertIn(service['id'], ids)
        data = copy.deepcopy(self.data)
        for service in data['services']:
            service['id'] = 'same id" onclick="probe()'
        self.assert_document_integrity(render(data))

    def test_output_has_no_external_font_icon_or_script_dependencies(self):
        markup = render(self.data)
        doc = Document(markup)
        external = [(tag, attrs) for tag, attrs in doc.elements if tag in {'link', 'script'} and attrs.get('href', attrs.get('src', '')).startswith(('http:', 'https:', '//'))]
        self.assertFalse(external)
        for forbidden in ('fonts.googleapis.com', 'fonts.gstatic.com', 'font-awesome', 'cdnjs.cloudflare.com', '@import', 'class="fas '):
            self.assertNotIn(forbidden, markup)

    def test_multiple_phone_numbers_do_not_become_one_invalid_dial_string(self):
        doc = Document(render(self.data))
        phone_links = [attrs['href'] for _, attrs in doc.elements if attrs.get('href', '').startswith('tel:')]
        self.assertTrue(phone_links)
        self.assertTrue(all(href == 'tel:+12025550106' for href in phone_links))
        self.assertEqual(GENERATOR.phone_url('+86 138-0013-8000'), 'tel:+8613800138000')

    def test_services_are_readable_without_javascript(self):
        doc = Document(render(self.data))
        panels = doc.by_class('service-content')
        self.assertEqual(len(panels), len(self.data['services']))
        for _, attrs in panels:
            self.assertNotIn('hidden', attrs)
            self.assertNotIn('display:none', attrs.get('style', '').replace(' ', ''))
        self.assertRegex(self.css, r'\.service-content\s*\{[^}]*display:\s*block')
        self.assertRegex(self.css, r'\.js\s+\.service-content\[hidden\]')
        self.assertIn('.service-tabs', self.js)
        self.assertIn('.hidden = !active', self.js)
        self.assertIn("classList.add('js')", self.js)
        for state in ('aria-selected', 'aria-controls', 'tabpanel', 'tablist', 'ArrowLeft', 'ArrowRight', 'Home', 'End'):
            self.assertIn(state, self.js)

    def test_mobile_menu_and_motion_enhancement_contract(self):
        doc = Document(render(self.data))
        self.assertEqual(len(doc.by_class('menu-toggle')), 1)
        _, toggle = doc.by_class('menu-toggle')[0]
        self.assertEqual(toggle.get('aria-controls'), 'primary-nav')
        self.assertEqual(toggle.get('aria-expanded'), 'false')
        for contract in ('.js .menu-toggle', 'menu-open', 'prefers-reduced-motion'):
            self.assertIn(contract, self.css)
        for contract in ('menu-open', 'Escape', 'reduced.matches', 'getElementById(id)'):
            self.assertIn(contract, self.js)

    def test_glass_scene_uses_actual_services_and_working_destinations(self):
        data = copy.deepcopy(self.data)
        data['brand_style'] = 'apple_glass'
        markup = render(data)
        doc = self.assert_document_integrity(markup)
        self.assertEqual(len(doc.by_class('glass-window')), 1)
        service_ids = {attrs['id'] for _, attrs in doc.by_class('service-content')}
        for _, attrs in doc.elements:
            if attrs.get('data-service-target'):
                self.assertIn(attrs['data-service-target'], service_ids)
        for service in data['services']:
            self.assertIn(service['title'], doc.text)
        self.assertIn('backdrop-filter', markup)
        self.assertIn('prefers-reduced-transparency', markup)
        self.assertIn('@supports', markup)

    def test_install_check_does_not_create_a_site(self):
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run(
                [sys.executable, '-B', str(ROOT / 'scripts/check_install.py')],
                cwd=directory, capture_output=True, text=True, check=True,
            )
            self.assertIn("PASS ai-marketing-website-architecture-expert", result.stdout)
            self.assertEqual(list(Path(directory).iterdir()), [])
            without_material = subprocess.run(
                [sys.executable, '-B', str(ROOT / 'scripts/generate_website.py'), '--output', directory],
                capture_output=True, text=True,
            )
            self.assertNotEqual(without_material.returncode, 0)
            self.assertEqual(list(Path(directory).iterdir()), [])

    def test_customer_data_survives_comparison_page_and_outputs(self):
        data = {
            "brand": {"name": "演示品牌", "slogan": "选你的空间", "description": "比较不同自习场地。"},
            "page": {"layout": "comparison", "price_note": "费用以当期确认单为准。"},
            "contact": {"company": "演示运营主体", "url": "https://example.org/contact"},
            "services": [
                {"id": "team", "title": "安静自习", "description": "有固定座位。", "audience": "专注备考",
                 "format": "现场自习", "price": "参考 60 元/天", "conditions": "需提前一天约位。", "featured": True},
                {"id": "hybrid", "title": "晚间静读", "description": "按晚预约。"},
            ],
            "team": [{"name": "顾老师", "role": "现场顾问", "experience": "负责预约安排"}],
            "credentials": [{"name": "场地记录", "issuer": "资料出具方", "code": "TEST-2031"}],
            "clinic_gallery": [{"image_url": "media/space.webp", "title": "自习现场", "subtitle": "实拍区说明"}],
            "price_comparison": {"competitors": ["另一地点"], "rows": [
                {"item": "单次可用时间", "values": ["一整天", "半天"]},
                {"item": "没有一致数据", "values": ["只提供一列"]},
            ]},
            "faq": [
                {"category_name": "预约流程", "questions": [{"q": "晚上可以到几点？", "a": "按当日开放时段。"}]},
                {"q": "在哪里确认？", "a": "预约后以回复为准。"},
                {"q": "缺少答案不展示"},
            ],
        }
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "brand.json"
            source.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            subprocess.run(
                [sys.executable, '-B', str(ROOT / 'scripts/generate_website.py'),
                 '--input', str(source), '--output', str(root / "site")],
                capture_output=True, text=True, check=True,
            )
            body = (root / "site/index.html").read_text(encoding="utf-8")
            llms = (root / "site/llms.txt").read_text(encoding="utf-8")
            schema = json.loads((root / "site/schema.jsonld").read_text(encoding="utf-8"))
        doc = self.assert_document_integrity(body)
        self.assertEqual(len(doc.by_class("option-card")), 2)
        self.assertEqual(len(doc.by_class("option-featured")), 1)
        self.assertIn("data-layout=\"comparison\"", body)
        for value in ("专注备考", "需提前一天约位", "顾老师", "参考 60 元/天", "TEST-2031", "半天", "晚上可以到几点", "费用以当期确认单为准"):
            self.assertIn(value, doc.text)
            self.assertIn(value, llms)
        self.assertIn("实拍区说明", body)
        self.assertNotIn("没有一致数据", body)
        self.assertNotIn("缺少答案不展示", llms)
        self.assertIn('href="https://example.org/contact" class="mobile-call"', body)
        organization, faq = schema["@graph"]
        self.assertEqual(organization["legalName"], "演示运营主体")
        self.assertEqual(organization["member"][0]["name"], "顾老师")
        self.assertEqual(len(faq["mainEntity"]), 2)
        self.assertEqual(faq["mainEntity"][0]["acceptedAnswer"]["text"], "按当日开放时段。")

    def test_eight_showcase_pages_have_resolvable_local_assets(self):
        expected = {'consulting': 'editorial', 'technology': 'signal', 'tea': 'material',
                    'apple-glass': 'apple_glass', 'atelier': 'atelier',
                    'swiss-poster': 'swiss_poster', 'architecture': 'architecture', 'color-pop': 'color_pop'}
        for directory, template in expected.items():
            with self.subTest(showcase=directory):
                folder = ROOT / 'examples/showcase' / directory
                data = json.loads((folder / 'brand_data.json').read_text())
                self.assertEqual(GENERATOR.resolve_template(data), template)
                doc = self.assert_document_integrity((folder / 'index.html').read_text())
                self.assertIn(data['brand']['name'], doc.text)
                for tag, attrs in doc.elements:
                    if tag == 'img' and attrs.get('src') and not attrs['src'].startswith(('http:', 'https:', 'data:')):
                        self.assertTrue((folder / attrs['src']).is_file(), attrs['src'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
