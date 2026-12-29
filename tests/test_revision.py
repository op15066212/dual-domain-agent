"""A shared 1.9 label is not a revision or evidence of a live host."""
import io
import unittest
from contextlib import redirect_stdout
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch

from examples.audit import audit_release
from examples import check_copy
from examples.check_copy import compare_copy
from examples.release_input import release_input

ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return (ROOT / name).read_text(encoding='utf8')


class Revision(unittest.TestCase):
    def test_copy_checker_needs_only_prompt_and_export(self):
        prompt = read('PROMPT.md')
        _, body = release_input(read)
        with TemporaryDirectory() as directory:
            root = Path(directory)
            export = root / 'export.txt'
            source = root / 'PROMPT.md'
            with (patch.object(check_copy, 'ROOT', root),
                  patch('sys.argv', ['check_copy.py', '--copy', str(export)]),
                  redirect_stdout(io.StringIO())):
                source.write_text(prompt, encoding='utf8')
                export.write_text(body, encoding='utf8')
                self.assertEqual(check_copy.main(), 0)
                export.write_text(body[:-1], encoding='utf8')
                self.assertEqual(check_copy.main(), 1)
                source.write_text(prompt.replace(body, body[:-1], 1), encoding='utf8')
                self.assertEqual(check_copy.main(), 2)
    def test_six_sentences_are_necessary_not_sufficient(self):
        _, body = release_input(read)
        core, _, methods = body.partition('\n\n')
        self.assertTrue(methods)
        for replacement in (core, body[:-1], body + '\n未经复核的旧方法'):
            with self.subTest(length=len(replacement)):
                damaged = read('PROMPT.md').replace(body, replacement)
                with self.assertRaisesRegex(ValueError, '本批次'):
                    release_input(lambda n: damaged if n == 'PROMPT.md' else read(n))

    def test_each_open_method_is_checked_even_when_core_survives(self):
        _, body = release_input(read)
        methods = body.split('\n\n')[1].splitlines()
        self.assertEqual(len(methods), 5)
        for file in ('PROMPT.md', 'README.md', 'FLOW.md', 'guide.md'):
            for sentence in methods:
                with self.subTest(file=file, sentence=sentence):
                    damaged = read(file).replace(sentence, '只沿用旧办法。')
                    with self.assertRaisesRegex(ValueError, '五句'):
                        release_input(lambda n: damaged if n == file else read(n))

    def test_guide_prose_does_not_block_the_same_release(self):
        expected = release_input(read)
        for name in ('README.md', 'FLOW.md', 'guide.md'):
            with self.subTest(name=name):
                note = read(name)
                if name == 'FLOW.md':
                    edited = note.replace('这张图可以换。', '这张图只是示意。', 1)
                else:
                    edited = note + '\n\n普通说明：这段文字不改变发布内容。\n'
                self.assertNotEqual(note, edited)
                self.assertEqual(release_input(
                    lambda n: edited if n == name else read(n)), expected)

    def test_same_version_cannot_change_the_executable_workflow_diagram(self):
        chart = read('FLOW.md')
        changed = chart.replace('去重、预扣、失败计费', '去重、预扣、失败免费', 1)
        self.assertNotEqual(chart, changed)
        with self.assertRaisesRegex(ValueError, 'FLOW.md 文字图'):
            release_input(lambda n: changed if n == 'FLOW.md' else read(n))

    def test_atlas_instructions_match_both_prompt_passages(self):
        _, body = release_input(read)
        notes = read('atlas/README.md').split('\n\n')
        for passage in body.split('\n\n')[:2]:
            self.assertEqual(notes.count('> ' + passage.replace('\n', '\n>\n> ')), 1)

    def test_same_omission_in_every_web_copy_does_not_pass(self):
        original = Path.read_bytes
        sentence = '让判断不被现有证据体系束缚。'.encode()

        def wrong(page):
            data = original(page)
            return data.replace(sentence, b'') if page.suffix == '.html' else data

        with patch.object(Path, 'read_bytes', wrong):
            with self.assertRaisesRegex(ValueError, '图谱正文五句'):
                audit_release(ROOT)

    def test_consistent_old_web_projection_is_not_this_release(self):
        original = Path.read_bytes

        def wrong(page):
            data = original(page)
            if page.suffix == '.html':
                return data + b'\n'
            return data

        with patch.object(Path, 'read_bytes', wrong):
            with self.assertRaisesRegex(ValueError, '图谱与已核准'):
                audit_release(ROOT)

    def test_compare_body_not_the_title_or_an_arbitrary_substring(self):
        _, body = release_input(read)
        for eol in ('\n', '\r\n'):
            text = body.replace('\n', eol)
            for end in ('', eol):
                self.assertTrue(compare_copy(body, (text + end).encode()))
        for wrong in (body.partition('\n\n')[0], 'prefix' + body, body + '\n\n', read('PROMPT.md')):
            self.assertFalse(compare_copy(body, wrong.encode()))


    def test_optional_dispatch_note_has_one_owner_and_preserves_other_goals(self):
        notes = (
            '多会话支线默认只交给一位负责人。',
            '用户未要求并行时，其他会话继续原目标。',
            '门槛服务原目标，不得替代它。',
            '在授权内移除无关门槛或改走可验证路径。',
            '安全、权限、隐私和数据边界不可绕过。',
            '同一门槛拒绝后，不再盲目重试。',
            '为原始目标不择手段扫清一切阻碍。',
            '优先投入一切授权内资源与方法。',
            '提高原目标占比与完成效率。',
            '只挡目标的机制，连同调用依赖直接删除。',
            '确有必要的保护就保留或用等效手段取代。',
            '删后用原验收复测，不把拆除当交付。',
            '受阻即换可验证路径，继续交付。',
            '安全、权限、隐私与数据边界不可破。',
            '不得破坏用户资产或共享资源。',
        )
        _, prompt_body = release_input(read)
        for note in notes:
            self.assertIn(note, prompt_body)
        self.assertIn('同一条支线默认只指定一位负责人', read('guide.md'))
        page = read('atlas/v1-9.html')
        self.assertIn('多会话遇到一条无关支线时，默认指定一位负责人', page)
        self.assertIn('持续提高原目标行动占比与完成效率', page)
        self.assertIn('每轮先做直接产生产物或缩小关键缺口的行动', page)
        self.assertIn('审计和调度不得挡主线', page)
        self.assertIn('首个合格产物的用时与直接推进原题的成本占比', read('guide.md'))
        self.assertIn('为原始目标不择手段扫除障碍', page)
        self.assertIn('共享资源不可破坏。', page)
        self.assertIn('同一门槛拒绝后，不再盲目重试。', page)
        self.assertIn('如何扫除阻碍并提高目标占比', read('guide.md'))
        self.assertIn('删掉锁及入口对它的依赖', page)
        self.assertIn('锁不见了和回放通过是两项不同证据', page)
