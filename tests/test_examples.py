"""从命令行运行发布示例，覆盖直接执行与导入模块不同的路径。"""
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Examples(unittest.TestCase):
    def test_entry_points(self):
        for name in ('rotation', 'explore', 'growth', 'audit'):
            with self.subTest(script=name):
                result = subprocess.run(
                    [sys.executable, '-B', f'examples/{name}.py'], cwd=ROOT,
                    stdout=subprocess.PIPE, timeout=60, check=True,
                )
                self.assertIn(b'PASS ', result.stdout, '示例未输出自检结果')
