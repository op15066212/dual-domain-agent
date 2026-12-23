"""从命令行运行发布示例，覆盖直接执行与导入模块不同的路径。"""
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from examples.audit import VERSIONS, audit_release

ROOT = Path(__file__).resolve().parents[1]


class Examples(unittest.TestCase):
    def test_release_links_must_point_to_current_project(self):
        page = ('v' + VERSIONS[-1].replace('.', '-') + '.html').encode('ascii')
        live = b'https://op15066212.github.io/dual-domain-agent/' + page
        read = Path.read_bytes
        for name in ('README.md', 'guide.md'):
            for wrong_root in (b'https://example.invalid/dual-domain-agent/',
                               b'https://op15066212.github.io/other-project/'):
                with self.subTest(name=name, wrong_root=wrong_root):
                    def changed(file: Path) -> bytes:
                        data = read(file)
                        if file == ROOT / name:
                            self.assertIn(live, data)
                            return data.replace(live, wrong_root + page)
                        return data

                    with patch.object(Path, 'read_bytes', changed):
                        with self.assertRaisesRegex(ValueError, '在线入口'):
                            audit_release(ROOT)
    def test_entry_points(self):
        for name in ('rotation', 'explore', 'growth', 'audit'):
            with self.subTest(script=name):
                result = subprocess.run(
                    [sys.executable, '-B', f'examples/{name}.py'], cwd=ROOT,
                    stdout=subprocess.PIPE, timeout=60, check=True,
                )
                self.assertIn(b'PASS ', result.stdout, '示例未输出自检结果')
