"""Keep the reuse questions visible in the table and the exported prompt."""
import unittest
from pathlib import Path

from examples.build_site import site_files

ROOT = Path(__file__).resolve().parents[1]


class ReuseGuide(unittest.TestCase):
    def test_reuse_table(self):
        guide = (ROOT / 'guide.md').read_text(encoding='utf8')
        section = guide.split('## 怎样复用一个构造\n', 1)[1].split('\n## ', 1)[0]
        table = section.split('| 原则 | 直接问自己 | 怎样试 |\n', 1)[1].split('\n\n', 1)[0]
        rows = [[cell.strip() for cell in line.strip('|').split('|')]
                for line in table.splitlines()[1:]]
        self.assertCountEqual([row[0] for row in rows],
                              '通用容器 运算独立 自由替换 异类共存 递归嵌套 研究驱动 路径与结构'.split())
        for _, question, trial in rows:
            self.assertTrue(question.endswith('？') and trial)
        self.assertIn('格罗滕迪克', section)
        self.assertIn('(paths.md)', section)

    def test_exported_prompt(self):
        prompt = site_files(ROOT)['prompt-2-0.txt'].decode()
        for phrase in ('这项抽象能回答什么新问题？', '没有参与设计的实例',
                       '预先写下什么结果会推翻判断', '直接转换与分步转换', '同一合法后续'):
            self.assertIn(phrase, prompt)
