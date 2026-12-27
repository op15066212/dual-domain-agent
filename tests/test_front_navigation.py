"""Front navigation must unambiguously identify the live destination."""
import unittest
from pathlib import Path

from examples.release_input import has_front_link, release_input


ROOT = Path(__file__).resolve().parents[1]
PROMPT = '[可直接使用的提示词](PROMPT.md)'


class FrontNavigation(unittest.TestCase):
    def test_principles_travel_with_the_copyable_prompt(self):
        def read(name):
            return (ROOT / name).read_text(encoding='utf8')

        version, body = release_input(read)
        core = '''让创造拥有最大的自由。
让愿望拥有被发现、被理解、被补全和被超越的可能。
让用户真正珍视的东西，在一切重构与演化中得到保护。
让证据拥有独立裁决权。
让任何中间结构，包括我们对愿望的理解，都拥有被推翻的可能。
用户不必事先知道最完美的世界是什么，才有资格要求 AI 去创造它。'''
        self.assertEqual(body.partition('\n\n')[0], core)
        # GitHub renders the copyable text as a non-wrapping preformatted block.
        for line in body.splitlines():
            self.assertLessEqual(len(line), 34, line)
        for path in ('README.md', 'FLOW.md', 'guide.md', 'atlas/README.md'):
            with self.subTest(path=path):
                self.assertIn('> ' + core.replace('\n', '\n>\n> '), read(path))
        page = read('atlas/v' + version.replace('.', '-') + '.html')
        self.assertIn(core, page)

    def test_missing_obligation_even_if_the_version_matches(self):
        def read(name):
            return (ROOT / name).read_text(encoding='utf8')

        core = release_input(read)[1].partition('\n\n')[0]
        for name in ('README.md', 'PROMPT.md', 'guide.md', 'FLOW.md'):
            for line in core.splitlines():
                with self.subTest(name=name, line=line):
                    broken = read(name).replace(line, '', 1)
                    self.assertNotEqual(read(name), broken)
                    with self.assertRaisesRegex(ValueError, '六句'):
                        release_input(lambda n: broken if n == name else read(n))

        # Common-mode drift: comparing the documents to each other is insufficient.
        with self.assertRaisesRegex(ValueError, '六句'):
            release_input(lambda n: read(n).replace(core.splitlines()[0], '改过的原话。'))

        # A change of method after the charter must not be blocked.
        revised = read('PROMPT.md') + '\n补充说明。\n'
        self.assertEqual(release_input(lambda n: revised if n == 'PROMPT.md' else read(n)),
                         release_input(read))

    def test_release_rejects_ambiguous_prompt_label(self):
        home = (ROOT / 'README.md').read_text(encoding='utf8')

        def read(name):
            return (ROOT / name).read_text(encoding='utf8')

        self.assertEqual(release_input(read)[0], '1.9')
        for conflict in ('[可直接使用的提示词](FLOW.md)', PROMPT,
                         '[&#21487;直接使用的提示词](FLOW.md)'):
            for group in (conflict + ' · ' + PROMPT, PROMPT + ' · ' + conflict):
                with self.subTest(group=group):
                    changed = home.replace(PROMPT, group, 1)
                    self.assertNotEqual(changed, home)
                    with self.assertRaisesRegex(ValueError, '首页提示词入口'):
                        release_input(lambda name: changed if name == 'README.md' else read(name))

    def test_guide_uses_same_caption_contract(self):
        title = '# 双域协同 1.9 · 读图与复验指南\n\n'
        caption = '体验同题检验'
        live = 'https://op15066212.github.io/dual-domain-agent/v1-9.html'
        link = f'[{caption}]({live})'
        self.assertTrue(has_front_link(title + link + ' · [历史版本](atlas/v1-7.html)',
                                       'guide.md', caption, live, '1.9'))
        self.assertFalse(has_front_link(title + link + f' · [{caption}](atlas/v1-7.html)',
                                        'guide.md', caption, live, '1.9'))
