"""Assemble the Pages artifact after the release checks pass."""
from pathlib import Path

if __package__:
    from .audit import VERSIONS
    from .release_input import approved_prompt
else:
    from audit import VERSIONS
    from release_input import approved_prompt

ROOT = Path(__file__).resolve().parents[1]


def build_site(root: Path, site: Path) -> None:
    version, body = approved_prompt((root / 'PROMPT.md').read_text(encoding='utf8'))
    edition = version.replace('.', '-')
    site.mkdir()
    for release in VERSIONS:
        page = 'v' + release.replace('.', '-') + '.html'
        data = (root / 'atlas' / page).read_bytes()
        (site / page).write_bytes(data)
        if release == version:
            (site / 'index.html').write_bytes(data)
    (site / f'prompt-{edition}.txt').write_bytes((body.strip() + '\n').encode('utf8'))


if __name__ == '__main__':
    build_site(ROOT, ROOT / '_site')
