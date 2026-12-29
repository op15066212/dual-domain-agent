"""Exercise the actual Pages packaging entry used in CI."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from examples.build_site import build_site
from examples.check_copy import compare_copy
from examples.release_input import release_input

ROOT = Path(__file__).resolve().parents[1]


class BuildSite(unittest.TestCase):
    def test_online_prompt_matches_the_approved_copyable_body(self):
        with TemporaryDirectory() as directory:
            site = Path(directory) / 'site'
            build_site(ROOT, site)
            version, body = release_input(
                lambda filename: (ROOT / filename).read_text(encoding='utf8')
            )
            edition = version.replace('.', '-')
            self.assertEqual((site / 'index.html').read_bytes(),
                             (site / f'v{edition}.html').read_bytes())
            self.assertIn(f'prompt-{edition}.txt', (site / 'index.html').read_text('utf8'))
            self.assertTrue(compare_copy(body, (site / f'prompt-{edition}.txt').read_bytes()))

    def test_unapproved_prompt_does_not_create_the_site(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            original = (ROOT / 'PROMPT.md').read_text(encoding='utf8')
            (root / 'PROMPT.md').write_text(
                original.replace('受阻即换可验证路径，继续交付。', '', 1), encoding='utf8'
            )
            with self.assertRaisesRegex(ValueError, '内容与已核准'):
                build_site(root, root / 'site')
            self.assertFalse((root / 'site').exists())
