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
    def test_origin_is_readable_and_distinguishes_the_speakers(self):
        from html import unescape

        files = site_files(ROOT)
        self.assertEqual(files['index.html'], files['v2-0.html'])
        page = files['index.html'].decode()
        self.assertIn('href="#origin"', page)
        case = unescape(page.split('<article id="origin"', 1)[1].split('</article>', 1)[0])
        self.assertEqual(case.count('<blockquote>'), 7)
        excerpts = [
            '一开始我指导AI是二阶控制论。后面换了一套，子非鱼，奥卡姆剃刀。后面又换了一套，依赖类型论，直觉主义。后来又换了一套，双域1.0-1.9。后来又换了一套，双域2.0。',
            '第二阶段把“子非鱼”和奥卡姆剃刀一起用。',
            '第三阶段把依赖类型论和直觉主义一起用，以 Lean 4 的依赖类型论为核心。',
            '第四阶段是双域协同 1.0 至 1.9，核心是可废止推理。',
            '第五阶段是双域协同 2.0，唯一核心是 AWM',
            '以前我用的是lean4的依赖类型论当作核心。',
            '某天我问了一个问题，如果是语言的边界就是世界的边界，那音乐是什么？',
            '于是就有了可说域和显形域。然后把核心换成了可废止推理，也就是1.0。',
            '后来我问，如何寻求更自然、更普遍、更简洁、更可靠的世界图景。就发展出来现在的2.0。把核心换成了AWM',
            '1.0到1.9核心都没怎么换，都是可废止推理',
            '提出者从当时 AI 的回答中选了这段话。',
            '不描述事实、不主张真值，而是用声音、时间、节奏和结构，',
            '成为唯一核心理论',
        ]
        positions = [case.index(x) for x in excerpts]
        self.assertEqual(positions, sorted(positions))
        self.assertIn('v2-0.html#origin', files['evolution.html'].decode())
        with self.assertRaisesRegex(ValueError, '形成案例'):
            origin_markup('## 构思阶段')
        sample = '\n## 构思阶段\n### 案例\n\n> <b>引文</b>\n## 十次设计\n'
        self.assertIn('&lt;b&gt;引文&lt;/b&gt;', origin_markup(sample))

    def test_handoff_preserves_relationships_and_separates_errors(self):
        from html import unescape

        page = site_files(ROOT)['index.html'].decode()
        self.assertIn('href="#misread"', page)
        def article(name):
            return unescape(page.split(f'<article id="{name}"', 1)[1].split('</article>', 1)[0])

        history, review = article('origin'), article('misread')
        self.assertNotIn('二阶控制论->', history)
        self.assertNotIn('静态层级', history)
        self.assertIn('调度助手把这句话排成三组', review)
        first, second = review.split('第二次误读，', 1)
        self.assertIn('调度助手在第一张派单中写的是“不擅自推定箭头代表替代、推导或严格先后”', first)
        self.assertIn('造物主确认接管时说的是“不解释为替代、推导或时间顺序”', first)
        self.assertIn('调度助手在第二张派单中写的是“四层结构与后文核心理论的版本沿革分开叙述”', second)
        self.assertNotIn('不按时间顺序理解', second)
        self.assertNotIn('不解释为替代、推导或时间顺序', second)
        self.assertIn('我们一开始就是在聊我指导AI的理论啊', review)
        self.assertIn('<p>子非鱼，奥卡姆剃刀</p><p>依赖类型论，直觉主义</p>', review)
        summary = review.rsplit('<blockquote><p>', 1)[1].split('</p>', 1)[0]
        relations = ('提出者指导 AI', '子非鱼和奥卡姆剃刀一起用',
                     '接替这套方法的是依赖类型论与直觉主义',
                     '1.0 至 1.9，核心是可废止推理', '2.0，唯一核心换为 AWM')
        def preserved(text):
            return all(r in text for r in relations) and all(
                text.index(a) < text.index(b) for a, b in zip(relations, relations[1:]))
        self.assertTrue(preserved(summary))
        left, right = relations[1:3]
        swapped = summary.replace(left, '@').replace(right, left).replace('@', right)
        self.assertCountEqual(summary, swapped)
        self.assertFalse(preserved(swapped))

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
