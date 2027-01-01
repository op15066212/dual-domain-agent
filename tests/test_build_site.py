"""Exercise the actual Pages packaging entry used in CI."""
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from examples.build_site import build_site, origin_markup, site_files
from examples.check_copy import compare_copy
from examples.release_input import release_input

ROOT = Path(__file__).resolve().parents[1]


class BuildSite(unittest.TestCase):
    def test_research_questions_are_published_once_in_order(self):
        page = site_files(ROOT)['index.html'].decode()
        self.assertIn('href="#research"', page)
        section = page.split('<article id="research"', 1)[1].split('</article>', 1)[0]
        questions = [line[4:] for line in (ROOT / 'README.md').read_text(encoding='utf8')
                     .split('## 双域协同 2.0 的研究问题\n', 1)[1].split('\n## ', 1)[0].splitlines()
                     if line.startswith('### ') and line.endswith('？')]
        self.assertEqual(len(set(questions)), 6)
        self.assertEqual([line.split('，')[0] for line in questions], [
            '一个世界为了永久逃离', '一个世界需要保留多少信息', '每个局部都可以成立的世界',
            '一个世界为了创造不同的未来', '一个观察者为了辨认这些不同的未来', '世界能够创造的差异',
        ])
        positions = []
        for question in questions:
            self.assertEqual(page.count(question), 1)
            positions.append(section.index(f'<h3>{question}</h3>'))
        self.assertEqual(positions, sorted(positions))

    def test_origin_predicts_variation_and_preserves_the_invariant(self):
        files = site_files(ROOT)
        page = files['index.html'].decode()
        self.assertIn('href="#origin"', page)
        case = page.split('<article id="origin"', 1)[1].split('</article>', 1)[0]
        self.assertNotIn('<blockquote>', case)
        for phrase in ('演奏有十种', '右边都不会先响', '重音不同', '尚未测量真实录音'):
            self.assertIn(phrase, case)
        self.assertIn('v2-0.html#origin', files['evolution.html'].decode())
        with self.assertRaisesRegex(ValueError, '形成案例'):
            origin_markup('## 构思阶段')
        sample = '\n## 构思阶段\n### 案例\n\n> <b>引文</b>\n## 十次设计\n'
        self.assertIn('&lt;b&gt;引文&lt;/b&gt;', origin_markup(sample))

    def test_handoff_preserves_position_time_pairs(self):
        page = site_files(ROOT)['index.html'].decode()
        self.assertIn('href="#misread"', page)
        review = page.split('<article id="misread"', 1)[1].split('</article>', 1)[0]
        self.assertNotIn('<blockquote>', review)
        self.assertIn('同时敲响', review)
        self.assertIn('分辨不出先后，保留未知', review)
        left, right = '左 0 秒，右 2 秒', '右 0 秒，左 2 秒'
        self.assertCountEqual(left, right)
        self.assertIn(f'「{left}」和「{right}」', review)
        self.assertIn('仍满足先左后右，却不满足间隔两秒', review)

    def test_lifecycle_and_coverage_are_present_without_javascript(self):
        files = site_files(ROOT)
        page = files['index.html'].decode()
        lifecycle = json.loads(files['awm-lifecycle.json'])
        for row in lifecycle['transitions']:
            with self.subTest(transition=row['id']):
                self.assertIn(f'data-lifecycle="{row["id"]}"', page)
                self.assertIn(row['verification'], page)
        for case in lifecycle['cases']:
            verdict = '允许' if case['accepted'] else '拒绝'
            with self.subTest(case=case['id']):
                self.assertIn(f'<strong>{case["label"]}</strong>：{verdict}', page)
        self.assertIn('id="coverage-details"', page)
        self.assertIn('泛化到任意多个候选', page)
        self.assertIn('外部前提', page)

    def test_online_prompt_matches_the_approved_copyable_body(self):
        with TemporaryDirectory() as directory:
            site = Path(directory) / 'site'
            build_site(ROOT, site)
            version, body = release_input(
                lambda filename: (ROOT / filename).read_text(encoding='utf8')
            )
            edition = version.replace('.', '-')
            self.assertEqual((site / 'index.html').read_bytes(),
                             (site / f'v{edition}.html').read_bytes())
            self.assertIn(f'prompt-{edition}.txt', (site / 'index.html').read_text('utf8'))
            self.assertTrue(compare_copy(body, (site / f'prompt-{edition}.txt').read_bytes()))

    def test_rebuild_replaces_generated_files_without_cleanup(self):
        with TemporaryDirectory() as directory:
            site = Path(directory) / 'site'
            build_site(ROOT, site)
            baseline = {p.name: p.read_bytes() for p in site.iterdir()}
            (site / 'index.html').write_bytes(b'old generated file')
            build_site(ROOT, site)
            self.assertEqual({p.name: p.read_bytes() for p in site.iterdir()}, baseline)

    def test_rebuild_refuses_to_publish_or_overwrite_unrelated_files(self):
        with TemporaryDirectory() as directory:
            site = Path(directory) / 'site'
            build_site(ROOT, site)
            (site / 'index.html').write_bytes(b'old generated file')
            (site / 'personal.txt').write_bytes(b'keep')
            with self.assertRaisesRegex(ValueError, '非本次发布'):
                build_site(ROOT, site)
            self.assertEqual((site / 'personal.txt').read_bytes(), b'keep')
            self.assertEqual((site / 'index.html').read_bytes(), b'old generated file')

    def test_unapproved_prompt_does_not_create_the_site(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            original = (ROOT / 'PROMPT.md').read_text(encoding='utf8')
            (root / 'PROMPT.md').write_text(
                original.replace('3. 检验：', '3. 略过：', 1), encoding='utf8'
            )
            with self.assertRaisesRegex(ValueError, 'AWM 循环'):
                build_site(root, root / 'site')
            self.assertFalse((root / 'site').exists())
