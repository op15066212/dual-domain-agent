"""Adversarial tests for the offline examples. No network or workspace edits."""
import shutil
import sys
import unittest
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
if __name__ == '__main__':
    sys.path.insert(0, str(ROOT))

from examples.audit import audit_release
from examples.explore import Tool, reusable


class Reuse(unittest.TestCase):
    def test_all_three_node_graphs(self):
        # Independent oracle: three steps in three vertices imply a repeated vertex.
        nodes = 'abc'
        edges = list(product(nodes, repeat=2))
        for mask in range(1 << len(edges)):
            links = {edge for i, edge in enumerate(edges) if mask & (1 << i)}
            catalog = {n: Tool(1, tuple((b, 1) for a, b in links if a == n)) for n in nodes}
            for start in nodes:
                frontier = {start}
                for _ in nodes:
                    frontier = {b for a, b in links if a in frontier}
                self.assertEqual(reusable(catalog, start, 1), not frontier, (links, start))

    def test_shared_upstream_checks_each_requirement(self):
        catalog = {'a': Tool(1), 'b': Tool(1, (('a', 1),))}
        for bad in (2, True):
            for edges in [(('a', bad), ('b', 1)), (('b', 1), ('a', bad))]:
                catalog['c'] = Tool(1, edges)
                self.assertFalse(reusable(catalog, 'c', 1))
        self.assertTrue(reusable(catalog, 'b', 1))
        self.assertFalse(reusable(catalog, 'b', 1, ('a',)))

    def test_unrelated_faults_do_not_block_a_valid_root(self):
        catalog = {
            'root': Tool(1, (('left', 1), ('right', 1))),
            'left': Tool(1, (('shared', 1),)),
            'right': Tool(1, (('shared', 1),)),
            'shared': Tool(1),
            'unrelated-cycle': Tool(1, (('unrelated-cycle', 1),)),
            'unrelated-missing': Tool(1, (('absent', 1),)),
            'unrelated-retired': Tool(1, retired=True),
        }
        self.assertTrue(reusable(catalog, 'root', 1))
        for name in ('unrelated-cycle', 'unrelated-missing', 'unrelated-retired'):
            with self.subTest(name=name):
                self.assertFalse(reusable(catalog, name, 1))

    def test_deep_chain_then_cycle(self):
        catalog = {str(i): Tool(1, ((str(i - 1), 1),)) for i in range(1, 1200)}
        catalog['0'] = Tool(1)
        self.assertTrue(reusable(catalog, '1199', 1))
        catalog['0'] = Tool(1, (('1199', 1),))
        self.assertFalse(reusable(catalog, '1199', 1))


class Release(unittest.TestCase):
    def test_mutations_are_not_releases(self):
        with TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            for name in ('README.md', 'PROMPT.md', 'FLOW.md', 'guide.md', 'creator.svg',
                         'MODELS.md', 'review.md', 'atlas/README.md',
                         'formal/README.md', 'formal/DualDomain.lean', 'formal/lakefile.toml',
                         'atlas/v1-9.svg'):
                (root / name).parent.mkdir(exist_ok=True)
                shutil.copyfile(ROOT / name, root / name)
            for page in (ROOT / 'atlas').glob('*.html'):
                shutil.copyfile(page, root / 'atlas' / page.name)
            audit_release(root)
            fence = chr(96) * 3
            for name, old, new in (
                ('FLOW.md', '05 → 07', '07 → 05'),
                ('FLOW.md', '05 → 07', '05 → 070'),
                ('FLOW.md', '05 → 07', '105 → 07'),
                ('FLOW.md', '05 → 07', '07 → 05\n' + fence + '\n05 → 07'),
                ('README.md', '**1.9 ｜', '**1.7 ｜'),
                ('PROMPT.md', fence + 'text\n', fence + 'text\n' + chr(0x2028)),
                ('FLOW.md', '06 ⇢ 01', '06 ⇢ 02'),
                ('atlas/v1-8.html', None, ''),
                ('atlas/v1-9.html', None, ''),
                ('atlas/v1-9.html', 'id="scope"', 'id="removed"'),
                ('atlas/v1-9.html', 'location.hash', 'missing.hash'),
                ('atlas/v1-9.svg', 'data-node', 'stale'),
                ('FLOW.md', '01 愿望 → 05', '01 愿望 → 07'),
                ('PROMPT.md', fence + '\n\n##', fence + 'broken\n\n##'),
                ('PROMPT.md', fence + 'text', fence + 'text\n<!-- wish-mechanism:end -->'),
                ('PROMPT.md', fence + 'text', fence + 'text\n' + chr(0x200b)),
                ('PROMPT.md', fence + 'text', fence + 'text\nA' + chr(0x2028) + 'B'),
                ('README.md', '](PROMPT.md)', '](FLOW.md)'),
                ('README.md', '[可直接使用的提示词](PROMPT.md)', '[可直接使用的提示词](FLOW.md)'),
                ('README.md', ' · [可直接使用的提示词](PROMPT.md)', ' · <!-- [可直接使用的提示词](PROMPT.md) -->'),
                ('README.md', ' · [可直接使用的提示词](PROMPT.md)',
                 ' · ' + chr(96) + '[可直接使用的提示词](PROMPT.md)' + chr(96)),
                ('creator.svg', '双域协同', '旧图'),
            ):
                with self.subTest(name=name, old=old):
                    path = root / name
                    original = path.read_text('utf8')
                    mutant = original.replace(old, new) if old else new
                    self.assertNotEqual(original, mutant)
                    path.write_text(mutant, encoding='utf8')
                    try:
                        with self.assertRaises(ValueError):
                            audit_release(root)
                    finally:
                        path.write_text(original, encoding='utf8')


if __name__ == '__main__':
    unittest.main()
