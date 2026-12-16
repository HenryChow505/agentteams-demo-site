"""RC2 regressions; standard library and the existing optional Node harness."""
import ast
from html.parser import HTMLParser
import io
from pathlib import Path
import re
import subprocess
import unittest
from unittest.mock import patch

import test_frontend as original

ROOT = Path(__file__).resolve().parents[1]
IDLE_HARNESS = original.HARNESS.replace(
    'vm.createContext(context);',
    "for (const name of ['members','workflow','projects','detail']) { ids[name+'-state'].hidden=true; ids[name+'-state'].setAttribute('aria-busy','false'); } vm.createContext(context);",
)


class ShellParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.states = []
        self.status_depth = 0
        self.status_text = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get('id', '').endswith('-state'):
            self.states.append(attrs)
        if attrs.get('id', '').endswith('-status'):
            self.status_depth = 1
        elif self.status_depth:
            self.status_depth += 1

    def handle_endtag(self, tag):
        if self.status_depth:
            self.status_depth -= 1

    def handle_data(self, data):
        if self.status_depth:
            self.status_text.append(data)


class FrontendRC2Tests(unittest.TestCase):
    def test_original_file_reads_with_gbk_default(self):
        actual_open = io.open

        def gbk_open(file, mode='r', buffering=-1, encoding=None, *args, **kwargs):
            if 'b' not in mode and encoding in (None, 'locale'):
                encoding = 'gbk'
            return actual_open(file, mode, buffering, encoding, *args, **kwargs)

        with patch('io.open', gbk_open):
            case = original.FrontendTests()
            case.test_semantic_shells()
            case.test_original_local_avatars()
            case.test_css_and_no_remote_dependencies()

    def test_node_output_with_gbk_default(self):
        actual_run = subprocess.run

        def gbk_run(*args, **kwargs):
            if kwargs.get('text') and not kwargs.get('encoding'):
                kwargs['encoding'] = 'gbk'
            return actual_run(*args, **kwargs)

        with patch('subprocess.run', gbk_run):
            original.FrontendTests().behavior("console.log('✳ 数字同事');")

    def test_frontend_text_io_is_explicit_utf8(self):
        tree = ast.parse((ROOT / 'tests/test_frontend.py').read_text(encoding='utf-8'))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                if node.func.attr in ('read_text', 'write_text', 'run'):
                    with self.subTest(line=node.lineno):
                        encoding = next((kw.value for kw in node.keywords if kw.arg == 'encoding'), None)
                        self.assertIsInstance(encoding, ast.Constant)
                        self.assertEqual(encoding.value, 'utf-8')

    def test_no_script_shells_are_idle(self):
        for name, count in [('index.html', 3), ('member.html', 1)]:
            with self.subTest(page=name):
                html = (ROOT / 'static' / name).read_text(encoding='utf-8')
                parser = ShellParser()
                parser.feed(html)
                self.assertEqual(len(parser.states), count)
                self.assertIn('<noscript>', html)
                self.assertIn('请启用 JavaScript', html)
                for state in parser.states:
                    self.assertIn('hidden', state)
                    self.assertNotEqual(state.get('aria-busy'), 'true')
                self.assertNotIn('正在加载', ''.join(parser.status_text))

    def test_javascript_busy_lifecycle(self):
        for page, path, names in [('home', '/', ['members', 'workflow', 'projects']),
                                  ('member', '/members/haihai-lead', ['detail'])]:
            case = f"""
for (const name of {names!r}) {{
 assert.equal(ids[name+'-state'].hidden,false);
 assert.equal(ids[name+'-state'].getAttribute('aria-busy'),'true');
 assert.match(ids[name+'-status'].textContent,/正在加载/);
}}
for (const req of requests) req.reject(new Error('offline'));
await flush();
for (const name of {names!r}) {{
 assert.equal(ids[name+'-state'].getAttribute('aria-busy'),'false');
 assert.equal(ids[name+'-retry'].hidden,false);
 ids[name+'-retry'].click();
 assert.equal(ids[name+'-state'].getAttribute('aria-busy'),'true');
}}
for (const req of requests.slice({len(names)})) respond(req, {'{member}' if page == 'member' else "{[req.url.split('/').pop()]:data[req.url.split('/').pop()]}"});
await flush();
for (const name of {names!r}) assert.equal(ids[name+'-state'].getAttribute('aria-busy'),'false');
"""
            with patch.object(original, 'HARNESS', IDLE_HARNESS):
                original.FrontendTests().behavior(case, page, path)

    def test_invalid_detail_shows_idle_error(self):
        with patch.object(original, 'HARNESS', IDLE_HARNESS):
            original.FrontendTests().behavior("""
assert.equal(requests.length,0);
assert.equal(ids['detail-state'].hidden,false);
assert.equal(ids['detail-state'].getAttribute('aria-busy'),'false');
assert.match(ids['detail-status'].textContent,/成员地址无效/);
""", 'member', '/members/bad_id')

    def test_role_labels_have_single_line_budget(self):
        css = (ROOT / 'static/styles.css').read_text(encoding='utf-8')
        rule = re.search(r'\.art-person span\s*\{([^}]+)\}', css).group(1)
        self.assertRegex(rule, r'white-space:\s*nowrap')
        padding = float(re.search(r'padding:\s*[\d.]+px\s+([\d.]+)px', rule).group(1))
        font_size = float(re.search(r'font-size:\s*([\d.]+)px', rule).group(1))
        for viewport in [320, 375, 520, 521, 768, 780, 781, 1050, 1051, 1280, 1440]:
            with self.subTest(viewport=viewport):
                avatar_width = 66 if viewport <= 520 else 72 if viewport <= 1050 else 86
                self.assertLessEqual(5 * font_size + 2 * padding + 2, avatar_width)


if __name__ == '__main__':
    unittest.main()
