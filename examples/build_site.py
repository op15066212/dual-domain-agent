"""Assemble the current GitHub Pages entry and the retained editions."""
from html import escape
import json
from pathlib import Path
from stat import S_ISREG

if __package__:
    from .release_input import release_input
else:
    from release_input import release_input

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ('v2-0.html', 'v2-0.svg', 'graph.mjs', 'case-walkthrough.mjs', 'proof-demo.mjs', 'awm-certificate.json', 'awm-protocol.json', 'history.mjs', 'evolution.html', 'history-prompt-1-9.txt')


def include(page: str, key: str, data: str) -> str:
    start = f'<!-- atlas-{key}:start -->'
    end = f'<!-- atlas-{key}:end -->'
    if page.count(start) != 1 or page.count(end) != 1:
        raise ValueError(f'图谱标记缺失或重复：{key}')
    left, rest = page.split(start, 1)
    _, right = rest.split(end, 1)
    return left + start + data + end + right


def protocol_markup(data: bytes) -> str:
    try:
        protocol = json.loads(data)
    except (ValueError, UnicodeError) as exc:
        raise ValueError('无法读取 Lean 导出的图谱数据') from exc
    labels = {node['id']: node['label'] for node in protocol['nodes']}

    def section(title: str, rows) -> str:
        items = ''.join(f'<li><strong>{escape(name)}</strong>：{escape(detail)}</li>'
                        for name, detail in rows)
        return f'<h2>{title}</h2><ul>{items}</ul>'

    transitions = section('节点转移', (
        (labels[edge['from']] + ' → ' + labels[edge['to']],
         edge['requires'] + '。用途：' + edge['purpose']) for edge in protocol['edges']
    ))
    history = section('演化史在 2.0 的落点', (
        (row['version'] + ' ' + row['label'], labels[row['node']]) for row in protocol['history']
    ))
    demo = section('证据撤回与重新复验（Lean 合成案例）', (
        (row['label'], '允许复用' if row['usable'] else '暂不能复用')
        for row in protocol['evidenceDemo']
    ))
    return transitions + history + demo


def site_files(root: Path) -> dict[str, bytes]:
    def read(name: str) -> str:
        return (root / name).read_text(encoding='utf8')

    version, body = release_input(read)
    edition = version.replace('.', '-')
    files = {name: (root / 'atlas' / name).read_bytes() for name in ASSETS}
    name = f'v{edition}.html'
    page = include(files[name].decode('utf8'), 'diagram', files[f'v{edition}.svg'].decode('utf8').strip())
    page = include(page, 'protocol', protocol_markup(files['awm-protocol.json']))
    files[name] = files['index.html'] = page.encode('utf8')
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
