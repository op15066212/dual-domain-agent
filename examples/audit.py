"""Offline consistency checks for live entry points and design tables (Python 3.10+)."""
import sys
from hashlib import sha256
from pathlib import Path

if __package__:
    from .release_input import VERSION, QUESTION, PLAIN, filename, release_input, require
else:
    from release_input import VERSION, QUESTION, PLAIN, filename, release_input, require

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = [f"1.{i}" for i in range(9)]
MAIN = ["理解", "求解", "核验", "创造", "控制"]
FULL = ["A 理解", "B 核验", "C 修订与追溯", "D 创造", "E 交接与停止"]


def number(cell: str) -> int:
    try:
        return int(cell)
    except ValueError as exc:
        raise ValueError(f"应为整数：{cell!r}") from exc


def decimal(cell: str) -> float:
    try:
        return float(cell)
    except ValueError as exc:
        raise ValueError(f"应为加权分：{cell!r}") from exc


def table(doc: str, prefix: str) -> list[list[str]]:
    """The project uses simple pipe tables without escaped delimiters."""
    lines = doc.splitlines()
    starts = [i for i, line in enumerate(lines) if line.startswith("| " + prefix + " |")]
    require(len(starts) == 1, prefix + "：表缺失或重复")
    rows = []
    for line in lines[starts[0]:]:
        if not line.startswith("|"):
            break
        cells = [c.strip().replace("**", "") for c in line.strip("|").split("|")]
        require(not rows or len(cells) == len(rows[0]), prefix + "：列数不一致")
        rows.append(cells)
    require(len(rows) > 2 and all(c.strip(":") == "---" for c in rows[1]), prefix + "：表头")
    return [rows[0], *rows[2:]]


def ranking(doc: str, columns: list[str], size: int) -> dict[str, list[str]]:
    header, *rows = table(doc, "名次 | 设计与来源 | 核心理念 | " + columns[0])
    require(header[3:] == [*columns, "总分"] and len(rows) == size, "评分量表或数量")
    result: dict[str, list[str]] = {}
    previous: int | None = None
    expected_rank = 0
    for row in rows:
        rank, source, concept, *scores = row
        name = source.split("](")[0].lstrip("[")
        require("](" in source and name not in result, name + "：来源或重复项")
        require(bool(concept) and "待核" not in concept and "待按" not in concept, name + "：缺摘要")
        *parts, total = map(number, scores)
        require(all(0 <= p <= 20 for p in parts) and total == sum(parts), name + "：分数")
        require(previous is None or total <= previous, name + "：排序")
        if total != previous:
            expected_rank += 1
        require(number(rank) == expected_rank, f"{name}：应为第 {expected_rank} 名，实际为 {rank}")
        previous = total
        result[name] = row[1:]
    return result


def audit(doc: str, summary: str) -> None:
    main = ranking(doc, MAIN, 33)
    full = ranking(doc, FULL, 29)
    top = ranking(summary, MAIN, 10)
    for name, row in full.items():
        require(name in main and row[:2] == main[name][:2], name + "：两表来源或理念不一致")
    series = ["双域协同 " + v for v in ARCHIVE]
    shortlist = [k for k in main if k not in series[:-1]][:10]
    require(list(top) == shortlist and all(top[k] == main[k] for k in top), "去重前十")

    # Check the prose independently: one rank per distinct score, not per entry.
    scores = [number(row[-1]) for row in top.values()]
    levels = sorted(set(scores), reverse=True)
    headings = []
    for name, score in zip(top, scores, strict=True):
        tie = "并列" if scores.count(score) > 1 else ""
        rank = levels.index(score) + 1
        headings.append(f"### {tie}第 {rank} 名 · {name}（{score} 分）")
    actual = [line for line in summary.splitlines() if line.startswith(("### 第 ", "### 并列第 "))]
    require(actual == headings, "前十个架构的小标题与名次、分数不一致")

    _, *rows = table(doc, "对象 | A1–A4")
    require(len(rows) == len(full) and {r[0] for r in rows} == set(full), "逐题对象")
    detail: dict[str, list[int]] = {}
    for name, *groups in rows:
        detail[name] = []
        for group, score in zip(groups, full[name][2:7], strict=True):
            values = list(map(number, group.split()))
            require(len(values) == 4 and all(0 <= x <= 5 for x in values), name + "：题数或范围")
            require(sum(values) == number(score), name + "：四题合计")
            detail[name].extend(values)

    header, *items = table(doc, "项目 | 1.0")
    require(header[1:-1] == ARCHIVE and len(items) == 20, "逐版判读范围")
    for i, row in enumerate(items):
        code = "ABCDE"[i // 4] + str(i % 4 + 1)
        require(row[0].startswith(code + " "), code + "：题目顺序")
        require(list(map(number, row[1:-1])) == [detail[k][i] for k in series], code + "：纵横表不符")
    versions, *comparison = table(doc, "版本 | 1.0")
    require(versions[1:] == ARCHIVE and len(comparison) == 2, "版本范围")
    for row, board in zip(comparison, (main, full), strict=True):
        require(row[1:] == [board[k][-1] for k in series], row[0] + "：版本总分")
    _, *trends = table(doc, "版本 | A 理解")
    for i, (row, key) in enumerate(zip(trends, series, strict=True)):
        require(row[0] == ARCHIVE[i] and row[1:-1] == full[key][2:], key + "：版本分项")
        if i:
            require(number(row[-1]) == number(row[-2]) - number(trends[i - 1][-2]), key + "：增量")

    def weighted(name: str) -> float:
        return sum(number(x) * w for x, w in zip(main[name][2:7], (30, 15, 20, 25, 10))) / 20

    _, *leaders = table(doc, "方案 | 等权分")
    require(len(leaders) == 5, "加权前五数量")
    require(len({r[0] for r in leaders}) == 5, "加权前五重复")
    expected = sorted(map(weighted, main), reverse=True)[:5]
    for (name, total, score), target in zip(leaders, expected, strict=True):
        require(name in main and total == main[name][-1] and decimal(score) == weighted(name) == target, name + "：加权分")


def current_svg(root: Path) -> bytes:
    p = root / 'atlas/v2-0.svg'
    require(p.resolve() == p.absolute() and p.is_file() and p.stat().st_nlink == 1,
            '不是独立的图谱源文件：atlas/v2-0.svg')
    return p.read_bytes().replace(b'\r\n', b'\n')


def write_atlas(root: Path) -> None:
    """Refresh only the site's compatibility image; never replace a link."""
    svg = current_svg(root)
    p = root / 'creator.svg'
    require(p.resolve() == p.absolute() and not p.is_symlink() and
            (not p.exists() or (p.is_file() and p.stat().st_nlink == 1)),
            '不是独立的图谱文件：creator.svg')
    if not p.exists() or p.read_bytes().replace(b'\r\n', b'\n') != svg:
        p.write_bytes(svg)


def audit_release(root: Path) -> None:
    def read(name: str) -> str:
        return (root / name).read_bytes().decode('utf8').replace('\r\n', '\n')

    version, _ = release_input(read)
    require(version == VERSION, '版本不一致')
    page = read('atlas/' + filename(version))
    charter = [line for line in PLAIN.splitlines() if line]
    # The pair of questions opens the page. The remaining charter follows the interactive case.
    lead = page.partition('<article>')[2].partition('</article>')[0]
    body = page.partition('id="principles"')[2].partition('<details>')[0]
    items = [line.strip() for line in (lead + '\n' + body).splitlines()]
    expected = []
    for line in charter:
        tag = 'h1' if line == QUESTION else 'strong' if not line.endswith(('。', '？')) else 'p'
        expected.append(f'<{tag}>{line}</{tag}>')
    boundary = expected.index('<strong>探索纲领</strong>')
    require([item for item in items if item in expected] == expected and
            all(page.count(item) == 1 for item in expected) and
            all(item in lead for item in expected[:boundary]) and all(item in body for item in expected[boundary:]),
            '网页纲领缺句、重复、错序或版本不一致')
    require(page.count('<!doctype html>') == 1 and page.rstrip().endswith('</html>') and
            '可说域' in page and '显形域' in page and
            '<figure id="2.0">' in page and '<article>' in page and
            page.index('<figure id="2.0">') < page.index('<article>') and
            'href="prompt-2-0.txt"' in page and "from './case-walkthrough.mjs'" in page and
            '<!-- atlas-diagram:start -->' in page and '<!-- atlas-protocol:start -->' in page and
            'id="history"' in page and 'id="evolution-frame"' in page, '当前图谱缺少纲领、双域图或演化记录')
    require(f'version = "{version}.0"' in read('formal/lakefile.toml') and
            'theorem transfer_invariant' in read('formal/AWMBridge.lean'), 'Lean 版本或双域入口不一致')
    require(read('creator.svg').encode('utf8') == current_svg(root), '当前图谱投影过时')
    archive = read('atlas/evolution.html')
    require(archive.count('<!doctype html>') == 1 and archive.rstrip().endswith('</script></html>') and
            '愿望发现' in archive and '同题检验' in archive and 'function awmGraph' not in archive and
            all(f'href="#1.{i}"' in page for i in range(10)), '演化史入口或历史边界不完整')
    require(sha256(read('atlas/history-prompt-1-9.txt').strip().encode()).hexdigest() ==
            'd8fca6f8b20514a66961294ea8ffe11d5592d23a1b9d3f46c27a87486cbc06e2',
            '1.9 历史提示词不是冻结原件')
    require(not any((root / 'atlas').glob('v1-*')) and not (root / 'atlas/prompt-1-9.txt').exists(),
            '旧站发布材料应退役')


if __name__ == "__main__":
    try:
        if sys.argv[1:] == ['--write-atlas']:
            write_atlas(ROOT)
            raise SystemExit(0)
        if sys.argv[1:] == ['--history']:
            audit(
                (ROOT / '双域协同架构设计评估.md').read_text(encoding='utf-8'),
                (ROOT / '主榜前十名架构分析.md').read_text(encoding='utf-8'),
            )
            print('PASS history: 33 main, 29 completeness, 580 historical items, weighted top 5, distinct top 10')
        else:
            require(len(sys.argv) == 1, '用法：python examples/audit.py [--write-atlas | --history]')
            audit_release(ROOT)
            print(f'PASS {VERSION} release; historical mechanisms retained without 1.x site artifacts')
    except (OSError, ValueError, KeyError) as exc:
        raise SystemExit(f'复核失败：{exc}') from exc
