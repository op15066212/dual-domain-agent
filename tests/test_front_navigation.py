"""Front navigation must unambiguously identify the live destination."""
import unittest
from pathlib import Path

from examples.release_input import has_front_link, release_input


ROOT = Path(__file__).resolve().parents[1]
PROMPT = '[可直接使用的提示词](PROMPT.md)'


class FrontNavigation(unittest.TestCase):
    def test_release_rejects_ambiguous_prompt_label(self):
        home = (ROOT / 'README.md').read_text(encoding='utf8')

        def read(name):
            return (ROOT / name).read_text(encoding='utf8')

        self.assertEqual(release_input(read)[0], '1.8')
        for conflict in ('[可直接使用的提示词](FLOW.md)', PROMPT,
                         '[&#21487;直接使用的提示词](FLOW.md)'):
            for group in (conflict + ' · ' + PROMPT, PROMPT + ' · ' + conflict):
                with self.subTest(group=group):
                    changed = home.replace(PROMPT, group, 1)
                    self.assertNotEqual(changed, home)
                    with self.assertRaisesRegex(ValueError, '首页提示词入口'):
                        release_input(lambda name: changed if name == 'README.md' else read(name))

    def test_guide_uses_same_caption_contract(self):
        title = '# 双域协同 1.8 · 读图与复验指南\n\n'
        caption = '体验成长检验'
        live = 'https://op15066212.github.io/dual-domain-agent/v1-8.html'
        link = f'[{caption}]({live})'
        self.assertTrue(has_front_link(title + link + ' · [历史版本](atlas/v1-7.html)',
                                       'guide.md', caption, live, '1.8'))
        self.assertFalse(has_front_link(title + link + f' · [{caption}](atlas/v1-7.html)',
                                        'guide.md', caption, live, '1.8'))
