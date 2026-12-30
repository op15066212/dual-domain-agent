"""从命令行运行发布示例，覆盖直接执行与导入模块不同的路径。"""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from examples.audit import VERSION, audit_release, write_atlas

ROOT = Path(__file__).resolve().parents[1]


class Examples(unittest.TestCase):
    def test_release_links_must_point_to_current_project(self):
        page = ('v' + VERSION.replace('.', '-') + '.html').encode('ascii')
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
    def test_only_the_live_navigation_can_satisfy_the_release_entry(self):
        version = VERSION
        live = f'https://op15066212.github.io/dual-domain-agent/v{version.replace(".", "-")}.html'
        wrong = 'https://example.invalid/stale.html'
        originals = Path.read_bytes
        for name, caption in (('README.md', f'在线体验 {version}'), ('guide.md', '体验同题检验')):
            link = f'[{caption}]({live})'
            for variant in ('html comment', 'code block', 'lower on page'):
                with self.subTest(name=name, variant=variant):
                    def changed(file: Path) -> bytes:
                        data = originals(file)
                        if file != ROOT / name:
                            return data
                        doc = data.decode('utf8')
                        self.assertIn(link, doc)
                        doc = doc.replace(live, wrong)
                        fence = chr(96) * 3
                        tail = {'html comment': f'<!-- {link} -->',
                                'code block': f'{fence}md\\n{link}\\n{fence}',
                                'lower on page': link}[variant]
                        return (doc.rstrip() + '\\n\\n' + tail + '\\n').encode('utf8')
                    with patch.object(Path, 'read_bytes', changed):
                        with self.assertRaisesRegex(ValueError, '在线入口'):
                            audit_release(ROOT)

    def test_atlas_writer_refuses_linked_creator(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            atlas = root / 'atlas'
            atlas.mkdir()
            (atlas / 'v2-0.svg').write_bytes((ROOT / 'atlas/v2-0.svg').read_bytes())
            victim = root / 'retain.svg'
            victim.write_bytes(b'independent user contents')
            os.link(victim, root / 'creator.svg')
            with self.assertRaisesRegex(ValueError, '不是独立的图谱文件.*creator.svg'):
                write_atlas(root)
            self.assertEqual(victim.read_bytes(), b'independent user contents')

    def test_entry_points(self):
        for name in ('rotation', 'explore', 'growth', 'handoff', 'audit'):
            with self.subTest(script=name):
                result = subprocess.run(
                    [sys.executable, '-B', f'examples/{name}.py'], cwd=ROOT,
                    stdout=subprocess.PIPE, timeout=60, check=True,
                )
                self.assertIn(b'PASS ', result.stdout, '示例未输出自检结果')
