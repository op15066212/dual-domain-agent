"""Assemble the current GitHub Pages entry and the retained editions."""
from pathlib import Path
from stat import S_ISREG

if __package__:
    from .audit import atlas_pages
    from .release_input import filename, release_input
else:
    from audit import atlas_pages
    from release_input import filename, release_input

ROOT = Path(__file__).resolve().parents[1]


def site_files(root: Path) -> dict[str, bytes]:
    def read(name: str) -> str:
        return (root / name).read_text(encoding='utf8')

    version, body = release_input(read)
    files = {Path(path).name: data for path, data in
             atlas_pages(read('atlas/' + filename(version)).encode('utf8')).items()}
    files['index.html'] = files[filename(version)]
    files[f'prompt-{version.replace(".", "-")}.txt'] = (body.strip() + '\n').encode('utf8')
    files['prompt-1-9.txt'] = (root / 'atlas/prompt-1-9.txt').read_bytes()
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
