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
ASSETS = ('research.svg', 'v2-0.html', 'v2-0.svg', 'graph.mjs', 'case-walkthrough.mjs', 'proof-demo.mjs', 'awm-certificate.json', 'awm-protocol.json', 'awm-lifecycle.json', 'history.mjs', 'evolution.html', 'history-prompt-1-9.txt')


def include(page: str, key: str, data: str) -> str:
    start = f'<!-- atlas-{key}:start -->'
    end = f'<!-- atlas-{key}:end -->'
    if page.count(start) != 1 or page.count(end) != 1:
        raise ValueError(f'图谱标记缺失或重复：{key}')
    left, rest = page.split(start, 1)
    _, right = rest.split(end, 1)
    return left + start + data + end + right


def protocol_markup(data: bytes, lifecycle_data: bytes) -> str:
    try:
        protocol = json.loads(data)
        lifecycle = json.loads(lifecycle_data)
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
    arrows = '<h2>工作状态：交接、撤回、分账与成长</h2><ol>' + ''.join(
        f'<li data-lifecycle="{escape(row["id"])}"><strong>{escape(row["from"])} → {escape(row["to"])}</strong>：'
        f'{escape(row["requires"])}。{escape(row["update"])}。'
        f'核验：<code>{escape(row["verification"])}</code>。</li>'
        for row in lifecycle['transitions']) + '</ol>'
    cases = section('交接与成长正反例（Lean 合成案例）', (
        (row['label'], '允许' if row['accepted'] else '拒绝') for row in lifecycle['cases']
    ))
    return transitions + arrows + history + demo + cases


def coverage_markup(source: str) -> str:
    _, marker, tables = source.partition('## 主流程对照\n')
    if not marker:
        raise ValueError('缺少主流程覆盖表')
    table, _, _ = tables.partition('## 十版继承')
    labels = ('状态', '定义或命题', '状态、转移和数据', '入口和例子', '外部前提或最小补验')
    statuses = ('已接入', '已有独立定理但未接入', '外部前提', '缺口')
    rows = [line.strip('|').split('|') for line in table.splitlines() if line.startswith('|')][2:]
    if not rows or any(len(row) != 6 or row[1].strip() not in statuses for row in rows):
        raise ValueError('主流程覆盖表须包含六列和有效状态')
    return '<dl>' + ''.join(
        f'<dt><strong>{escape(row[0].strip())}</strong></dt><dd><ul>' + ''.join(
            f'<li>{label}：{escape(cell.strip())}</li>' for label, cell in zip(labels, row[1:], strict=True)
        ) + '</ul></dd>' for row in rows
    ) + '</dl>'


def origin_markup(history: str) -> str:
    """Render only the case's headings, paragraphs and attributed quotations."""
    _, start, tail = history.partition("\n## 构思阶段\n")
    case, end, _ = tail.partition("\n## 十次设计\n")
    if not start or not end:
        raise ValueError("形成案例缺少标题或分界")
    return case_markup(case, "origin", "### ", "### ")


def case_markup(case: str, anchor: str, heading: str, subheading: str) -> str:
    blocks = case.strip().split("\n\n")
    if not blocks[0].startswith(heading):
        raise ValueError("案例标题缺失")
    title = escape(blocks[0].removeprefix(heading))
    parts = [f'<h2 id="{anchor}-title">{title}</h2>']
    for block in blocks[1:]:
        if block.startswith(subheading):
            parts.append(f'<h3>{escape(block.removeprefix(subheading))}</h3>')
        elif block.startswith("> "):
            paragraphs = block[2:].split("\n>\n> ")
            quoted = "".join(f'<p>{escape(line)}</p>' for line in paragraphs)
            parts.append(f'<blockquote>{quoted}</blockquote>')
        else:
            parts.append(f'<p>{escape(block)}</p>')
    return "\n".join(parts)


def site_files(root: Path) -> dict[str, bytes]:
    def read(name: str) -> str:
        return (root / name).read_text(encoding='utf8')

    version, body = release_input(read)
    edition = version.replace('.', '-')
    files = {name: (root / 'atlas' / name).read_bytes() for name in ASSETS}
    name = f'v{edition}.html'
    page = include(files[name].decode('utf8'), 'diagram', files[f'v{edition}.svg'].decode('utf8').strip())
    page = include(page, 'protocol', protocol_markup(files['awm-protocol.json'], files['awm-lifecycle.json']))
    page = include(page, 'coverage', coverage_markup(read('COVERAGE.md')))
    questions = read('README.md').split('\n## 双域协同 2.0 的研究问题\n')
    if len(questions) != 2:
        raise ValueError('研究问题章节缺失或重复')
    research = '## 双域协同 2.0 的研究问题\n' + questions[1].split('\n## ', 1)[0]
    page = include(page, 'research', case_markup(research, 'research', '## ', '### '))
    page = include(page, 'origin', origin_markup(read('双域协同架构演化历史.md')))
    page = include(page, 'misread', case_markup(read('misread.md'), 'misread', '# ', '## '))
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
