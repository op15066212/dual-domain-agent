"""Assemble the current GitHub Pages entry and the retained editions."""
from pathlib import Path
from stat import S_ISREG

if __package__:
    from .release_input import HISTORY, VERSIONS, filename, release_input, require
else:
    from release_input import HISTORY, VERSIONS, filename, release_input, require

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE_NAV = '<nav aria-label="切换版本"></nav>'
LATEST_NAV = '<!-- versions -->'
REPO = 'https://github.com/op15066212/dual-domain-agent/blob/'
FROZEN_1_9 = '8f16637e3d76770d25e23f96531ee2cf024492e3'


def site_files(root: Path) -> dict[str, bytes]:
    def read(name: str) -> str:
        return (root / name).read_text(encoding='utf8')

    version, body = release_input(read)
    files = {}
    for label in VERSIONS:
        page = filename(label)
        source = read('atlas/' + page)
        if label in HISTORY:
            require(source.count(ARCHIVE_NAV) == 1, f'{page}：缺少历史版导航')
            source = source.replace(ARCHIVE_NAV, ARCHIVE_NAV +
                f'<a href="{filename(version)}">{version} · AWM →</a>', 1)
            source = source.replace(REPO + 'main/PROMPT.md', REPO + FROZEN_1_9 + '/PROMPT.md')
        else:
            require(source.count(LATEST_NAV) == 1, f'{page}：缺少当前版导航标记')
            items = []
            for v in VERSIONS:
                current = ' aria-current="page"' if v == label else ''
                items.append(f'<a href="{filename(v)}"{current}>{v}</a>')
            source = source.replace(LATEST_NAV, '<nav aria-label="版本">' + ' '.join(items) + '</nav>', 1)
        files[page] = source.encode('utf8')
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
