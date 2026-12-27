"""从命令行运行发布示例，覆盖直接执行与导入模块不同的路径。"""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from examples.audit import VERSIONS, audit_release, write_atlas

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
    def test_only_the_live_navigation_can_satisfy_the_release_entry(self):
        version = VERSIONS[-1]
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

    def test_atlas_rejects_drift_in_a_standalone_page(self):
        target = ROOT / 'atlas' / 'v1-7.html'
        read = Path.read_bytes
        for value in (b'data-atlas-default="8"', b'data-atlas-default="7" data-stale="true"'):
            with self.subTest(value=value):
                def changed(file: Path) -> bytes:
                    data = read(file)
                    if file == target:
                        self.assertIn(b'data-atlas-default="7"', data)
                        return data.replace(b'data-atlas-default="7"', value)
                    return data

                with patch.object(Path, 'read_bytes', changed):
                    with self.assertRaisesRegex(ValueError, '图谱投影过时.*v1-7.html'):
                        audit_release(ROOT)

    def test_atlas_writer_checks_all_paths_before_writing(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            atlas = root / 'atlas'
            atlas.mkdir()
            last = VERSIONS[-1].replace('.', '-')
            source = atlas / f'v{last}.html'
            source.write_bytes((ROOT / 'atlas' / source.name).read_bytes())
            archive = atlas / 'v1-8.html'
            archive.write_bytes((ROOT / 'atlas' / archive.name).read_bytes())
            victim = root / 'retain.html'
            victim.write_bytes(b'independent user contents')
            unsafe = atlas / 'v1-3.html'
            os.link(victim, unsafe)
            with self.assertRaisesRegex(ValueError, '不是独立的图谱文件.*v1-3.html'):
                write_atlas(root)
            self.assertEqual(set(atlas.iterdir()), {source, archive, unsafe})
            self.assertEqual(victim.read_bytes(), b'independent user contents')

    def test_entry_points(self):
        for name in ('rotation', 'explore', 'growth', 'handoff', 'audit'):
            with self.subTest(script=name):
                result = subprocess.run(
                    [sys.executable, '-B', f'examples/{name}.py'], cwd=ROOT,
                    stdout=subprocess.PIPE, timeout=60, check=True,
                )
                self.assertIn(b'PASS ', result.stdout, '示例未输出自检结果')
