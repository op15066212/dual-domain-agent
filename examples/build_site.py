"""Assemble the current GitHub Pages entry and the retained editions."""
from pathlib import Path
from stat import S_ISREG

if __package__:
    from .release_input import release_input
else:
    from release_input import release_input

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ('v2-0.html', 'v2-0.svg', 'graph.mjs', 'proof-demo.mjs', 'awm-certificate.json', 'awm-protocol.json', 'history.mjs', 'evolution.html', 'history-prompt-1-9.txt')


def site_files(root: Path) -> dict[str, bytes]:
    def read(name: str) -> str:
        return (root / name).read_text(encoding='utf8')

    version, body = release_input(read)
    edition = version.replace('.', '-')
    files = {name: (root / 'atlas' / name).read_bytes() for name in ASSETS}
    files['index.html'] = files[f'v{edition}.html']
    files[f'prompt-{edition}.txt'] = (body.strip() + '\n').encode('utf8')
    return files


def build_site(root: Path, site: Path) -> None:
    files = site_files(root)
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
