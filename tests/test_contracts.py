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
                         'formal/README.md', 'formal/AWMBridge.lean', 'formal/lakefile.toml'):
                (root / name).parent.mkdir(exist_ok=True)
                shutil.copyfile(ROOT / name, root / name)
            shutil.copytree(ROOT / 'atlas', root / 'atlas')
            audit_release(root)
            for name, old, new in (
                ('README.md', '在线体验 2.0', '在线体验 1.9'),
                ('atlas/v2-0.html', 'id="history"', 'id="removed"'),
                ('FLOW.md', '## 唯一核心：AWM', '## 并列核心'),
                ('README.md', '保区别，', ''),
                ('FLOW.md', '可持续修正。', '可修正。'),
                ('PROMPT.md', '让探索的方法，也成为探索的对象。', ''),
                ('atlas/v2-0.html', '<strong>自我约束</strong>', '<strong>自我约束</strong>' * 2),
                ('atlas/v2-0.html', '<p>持续试探、检验与修正。</p>\n   <p>在变化中发现不变，在复杂中寻找简洁，在差异中发现统一，在统一中保留关键区别。</p>',
                 '<p>在变化中发现不变，在复杂中寻找简洁，在差异中发现统一，在统一中保留关键区别。</p>\n   <p>持续试探、检验与修正。</p>'),
                ('FLOW.md', '](PROMPT.md)', '](old.md)'),
                ('PROMPT.md', '提取共同核心，避免多份实现独立演化。', ''),
                ('PROMPT.md', '- 差异保真。', '- 合并一切。'),
                ('PROMPT.md', '- 规则唯一。', '- 规则唯一。\n- 规则唯一。'),
                ('PROMPT.md', '3. 检验：', '3. 绕过复验：'),
                ('PROMPT.md', '如何从无知走向可靠的知识', '如何跳过试探直接下结论'),
                ('atlas/v2-0.html', '如何从无知走向可靠的知识', '如何跳过试探直接下结论'),
                ('PROMPT.md', '```text', '```text\n<!-- injected -->'),
                ('PROMPT.md', '```text', '```text\n' + chr(0x200b)),
                ('PROMPT.md', '```text', '```text\nA' + chr(0x2028) + 'B'),
                ('creator.svg', '双域协同', '旧图'),
            ):
                with self.subTest(name=name, old=old):
                    path = root / name
                    original = path.read_text(encoding='utf8')
                    mutant = original.replace(old, new, 1)
                    self.assertNotEqual(original, mutant)
                    path.write_text(mutant, encoding='utf8')
                    try:
                        with self.assertRaises(ValueError):
                            audit_release(root)
                    finally:
                        path.write_text(original, encoding='utf8')


if __name__ == '__main__':
    unittest.main()
