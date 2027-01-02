import json
import unittest
from pathlib import Path

from examples.build_site import site_files
from examples.release_input import PLAIN, CRITERIA, QUESTION, STRUCTURE_QUESTION, PROGRAMME, SITE, has_front_link, release_input

ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return (ROOT / name).read_text(encoding='utf8')


class FrontNavigation(unittest.TestCase):
    def test_reader_path_survives_generation(self):
        page = site_files(ROOT)['index.html'].decode()
        for fragment in ('map', 'principles', 'proof', 'history', '2.0'):
            self.assertIn(f'href="#{fragment}"', page)
            self.assertEqual(page.count(f'id="{fragment}"'), 1)
        for target in ('steps', 'prev', 'next', 'enlarge', 'zoom-graph', 'editions'):
            self.assertEqual(page.count(f'id="{target}"'), 1)
        self.assertLess(page.index('class="primary"'), page.index('id="steps"'))
        self.assertLess(page.index('id="steps"'), page.index('id="proof"'))
        self.assertIn('class="return"', page)
        for minor in range(10):
            self.assertIn(f'href="#1.{minor}"', page)
    def test_programme_and_criteria_publish_with_the_prompt(self):
        version, body = release_input(read)
        self.assertEqual(body[:len(PLAIN)], PLAIN)
        self.assertEqual(body.count(PLAIN), 1)
        self.assertEqual(version, '2.0')
        files = site_files(ROOT)
        self.assertEqual(files['index.html'], files['v2-0.html'])
        self.assertEqual(files['prompt-2-0.txt'].decode().strip(), body.strip())
        self.assertEqual(set(files), {'index.html', 'research.svg', 'v2-0.html', 'v2-0.svg', 'prompt-2-0.txt',
                                     'graph.mjs', 'case-walkthrough.mjs', 'history.mjs', 'evolution.html', 'history-prompt-1-9.txt',
                                     'awm-certificate.json', 'awm-protocol.json', 'awm-lifecycle.json', 'proof-demo.mjs'})
        page = files['index.html'].decode()
        self.assertIn('<h1>身处变化之中，怎样获得可靠、可修正的知识？</h1>', page)
        self.assertEqual(page.count(QUESTION), 1)
        self.assertLess(page.index('id="sets"'), page.index('id="map"'))
        self.assertIn('href="research.svg"', page)
        self.assertIn('恢复', files['research.svg'].decode())
        self.assertEqual(body.count(STRUCTURE_QUESTION), 1)
        self.assertEqual(page.count(STRUCTURE_QUESTION), 1)
        self.assertLess(page.index(f'<p>{QUESTION}</p>'), page.index(STRUCTURE_QUESTION))
        self.assertLess(page.index(STRUCTURE_QUESTION), page.index(PROGRAMME))
        self.assertIn('现实里却出现一条合法捷径', page)
        self.assertIn('id="shortcut-certificate"', page)
        self.assertIn("import './proof-demo.mjs'", page)
        proof_data = files['awm-certificate.json'].decode()
        self.assertIn('synthetic-budget-shortcut', proof_data)
        self.assertIn('id="protocol-details"', page)
        self.assertIn('awm-protocol.json', page)
        self.assertIn('href="awm-lifecycle.json"', page)
        self.assertIn('data-edge="directDelivery"', files['v2-0.svg'].decode())
        svg = files['v2-0.svg'].decode().strip()
        self.assertIn('<!-- atlas-diagram:start -->' + svg + '<!-- atlas-diagram:end -->', page)
        section = page.split('<!-- atlas-protocol:start -->', 1)[1].split('<!-- atlas-protocol:end -->', 1)[0]
        lifecycle = json.loads(files['awm-lifecycle.json'])
        self.assertEqual(section.count('<li>'), 34 + len(lifecycle['cases']))
        self.assertEqual(section.count('data-lifecycle='), len(lifecycle['transitions']))
        self.assertIn('证据撤回与重新复验（Lean 合成案例）', section)
        self.assertIn('旧反例撤回，结论不自动恢复</strong>：暂不能复用', section)
        self.assertIn('交付后只沉淀经核验且仍适用的方法', section)
        self.assertIn('当版同题符合，另有原题验收回执', section)
        self.assertIn(PROGRAMME, page)
        self.assertIn(CRITERIA, page)
        self.assertIn('可说域', page)
        self.assertIn('显形域', page)
        self.assertLess(page.index('<figure id="2.0">'), page.index('<article>'))
        self.assertEqual(page.count('<!doctype html>'), 1)
        self.assertIn('HISTORY.md', page)
        for minor in range(10):
            self.assertIn(f'<b>1.{minor} ', page)

    def test_source_follows_each_public_view(self):
        files = site_files(ROOT)
        for name in ('research.svg', 'v2-0.svg', 'prompt-2-0.txt', 'index.html'):
            self.assertIn('arXiv:2610.40503v2', files[name].decode())
        for doc in (read('README.md'), read('guide.md'), read('AWM-map.md'), files['index.html'].decode()):
            for author in ('Guancheng Pan', 'Qixin Tan', 'Yang Yuan', 'Andrew Chi-Chih Yao'):
                self.assertIn(author, doc)
            self.assertIn('https://arxiv.org/abs/2610.40503v2', doc)

    def test_awm_citations_survive_standalone_reading(self):
        source = 'https://arxiv.org/abs/2610.40503v2'
        for folder in (ROOT, ROOT / 'formal', ROOT / 'atlas', ROOT / 'references'):
            for path in folder.glob('*.md'):
                doc = path.read_text(encoding='utf8')
                if 'awm' not in doc.lower() and '代数世界模型' not in doc:
                    continue
                with self.subTest(path=path.name):
                    tail = doc.rsplit('\n## ', 1)[-1]
                    self.assertIn(source, tail)
                    self.assertIn('Guancheng Pan、Qixin Tan、Yang Yuan、Andrew Chi-Chih Yao', tail)
                    if 'AWM' in doc.splitlines()[0]:
                        self.assertIn(source, doc.splitlines()[0])
        self.assertIn(source, site_files(ROOT)['evolution.html'].decode())

    def test_release_rejects_ambiguous_prompt_label(self):
        home = read('README.md').replace(' · [读 1.0–1.9 演化记录]', ' · [取用纯文本提示词]')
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
