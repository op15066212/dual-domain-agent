"""Assemble the Pages artifact after the release checks pass."""
from pathlib import Path
from stat import S_ISREG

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
    files = {}
    for release in VERSIONS:
        page = 'v' + release.replace('.', '-') + '.html'
        files[page] = (root / 'atlas' / page).read_bytes()
        if release == version:
            files['index.html'] = files[page]
    files[f'prompt-{edition}.txt'] = (body.strip() + '\n').encode('utf8')

    if site.is_symlink() or site.is_junction():
        raise ValueError(f'输出目录不能是链接：{site}')
    site.mkdir(exist_ok=True)
    for entry in site.iterdir():
        info = entry.lstat()
        if entry.name not in files or not S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise ValueError(f'输出目录包含非本次发布的普通文件：{entry}')
    for name, data in files.items():
        (site / name).write_bytes(data)


if __name__ == '__main__':
    build_site(ROOT, ROOT / '_site')
