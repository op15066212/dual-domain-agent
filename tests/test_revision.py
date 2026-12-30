"""A shared 2.0 label is not a revision or evidence of a live host."""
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
                source.write_text(prompt.replace('2. 建模：', '2. 略过：', 1), encoding='utf8')
                self.assertEqual(check_copy.main(), 2)
    def test_compare_body_not_the_title_or_an_arbitrary_substring(self):
        _, body = release_input(read)
        for eol in ('\n', '\r\n'):
            text = body.replace('\n', eol)
            for end in ('', eol):
                self.assertTrue(compare_copy(body, (text + end).encode()))
        for wrong in (body.partition('\n\n')[0], 'prefix' + body, body + '\n\n', read('PROMPT.md')):
            self.assertFalse(compare_copy(body, wrong.encode()))
