import unittest
from pathlib import Path

from examples.build_site import site_files
from examples.release_input import CRITERIA, PROGRAMME, SITE, has_front_link, release_input

ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return (ROOT / name).read_text(encoding='utf8')


class FrontNavigation(unittest.TestCase):
    def test_programme_and_criteria_publish_with_the_prompt(self):
        version, body = release_input(read)
        self.assertEqual(version, '2.0')
        self.assertEqual(body.partition('\n\n')[0], PROGRAMME + '\n' + CRITERIA)
        files = site_files(ROOT)
        self.assertEqual(files['index.html'], files['v2-0.html'])
        self.assertEqual(files['prompt-2-0.txt'].decode().strip(), body.strip())
        self.assertEqual(files['prompt-1-9.txt'], (ROOT / 'atlas/prompt-1-9.txt').read_bytes())
        page = files['index.html'].decode()
        self.assertIn(PROGRAMME.removeprefix('探索纲领：'), page)
        self.assertIn(CRITERIA.removeprefix('判据：'), page)
        self.assertIn('location.hash=editions[i]', page)
        self.assertNotIn('2.0 · AWM →</a>', page)
        self.assertNotIn('/blob/main/PROMPT.md', page)
        versions = [f'v1-{minor}.html' for minor in range(10)] + ['v2-0.html']
        for index, filename in enumerate(versions):
            with self.subTest(filename=filename):
                marker = b'data-atlas-default="10"'
                self.assertEqual(files[filename], files['index.html'].replace(
                    marker, f'data-atlas-default="{index}"'.encode(), 1))
        self.assertEqual(len([p for p in files if p.startswith('v') and p.endswith('.html')]), 11)

    def test_release_rejects_ambiguous_prompt_label(self):
        home = read('README.md').replace(' · [回看 1.9]', ' · [取用纯文本提示词]')
        with self.assertRaisesRegex(ValueError, '首页提示词入口'):
            release_input(lambda name: home if name == 'README.md' else read(name))

    def test_guide_uses_same_caption_contract(self):
        title = '# 双域协同 2.0 · 指南\n\n'
        caption = '体验同题检验'
        live = SITE + 'v2-0.html'
        link = f'[{caption}]({live})'
        self.assertTrue(has_front_link(title + link, 'guide.md', caption, live, '2.0'))
        self.assertFalse(has_front_link(title + link + f' · [{caption}](atlas/v1-9.html)',
                                        'guide.md', caption, live, '2.0'))
