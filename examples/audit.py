"""Offline consistency checks for live entry points and design tables (Python 3.10+)."""
from hashlib import sha256
import sys
from pathlib import Path

if __package__:
    from .release_input import has_front_link, release_input, require
else:
    from release_input import has_front_link, release_input, require

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = [f"1.{i}" for i in range(9)]
VERSIONS = [*ARCHIVE, "1.9"]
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


def require_front_link(doc: str, name: str, caption: str, url: str, version: str) -> None:
    require(has_front_link(doc, name, caption, url, version),
            f'{name} 在线入口必须位于开头导航，并指向本项目的当前版本')


def atlas_pages(source: bytes) -> dict[str, bytes]:
    """One atlas and one navigation model. URLs differ only by initial selection."""
    def tag(version: str) -> bytes:
        minor = version.split('.')[1]
        return f'<html lang="zh-CN" data-atlas-default="{minor}">'.encode('ascii')

    marker = tag(VERSIONS[-1])
    require(source.count(marker) == 1 and source.count(b'data-atlas-default=') == 1,
            '图谱源页须有唯一的默认版本声明')
    require('<title>双域协同 1.9 · '.encode() in source and
            all(f'id="{key}"'.encode() in source for key in ('wish', 'handoff', 'scope', 'proposal')),
            '1.9 标题或实验缺失')
    require(b'location.pathname' in source and b'location.hash' in source and
            b"addEventListener('hashchange'" in source, '同页导航缺失')
    return {f'atlas/v{v.replace(".", "-")}.html': source.replace(marker, tag(v), 1)
            for v in VERSIONS}


def projections(root: Path) -> dict[str, bytes]:
    def source(name: str) -> bytes:
        path = root / name
        require(path.resolve() == path.absolute() and path.is_file() and not path.is_symlink(),
                '不是独立的图谱源页：' + name)
        return path.read_bytes().replace(b'\r\n', b'\n')

    pages = atlas_pages(source('atlas/v1-9.html'))
    pages['creator.svg'] = source('atlas/v1-9.svg')
    return pages


def write_atlas(root: Path) -> None:
    pages = projections(root)
    pending = []
    for name, expected in pages.items():
        path = root / name
        # Regeneration owns only ordinary projection files, never a linked target.
        require(path.resolve() == path.absolute() and not path.is_symlink()
                and (not path.exists() or (path.is_file() and path.stat().st_nlink == 1)),
                '不是独立的图谱文件：' + name)
        if not path.exists() or path.read_bytes().replace(b'\r\n', b'\n') != expected.replace(b'\r\n', b'\n'):
            pending.append((path, expected))
    for path, expected in pending:
        path.write_bytes(expected)
    print(f'更新 {len(pending)} 个图谱投影')


def audit_release(root: Path) -> None:
    """Check live entry points only. Historical snapshots keep their original versions."""
    version = VERSIONS[-1]
    slug = 'v' + version.replace('.', '-')

    def read(name: str) -> str:
        return (root / name).read_bytes().decode('utf8').replace('\r\n', '\n')

    home, guide = read('README.md'), read('guide.md')
    live_page = f'https://op15066212.github.io/dual-domain-agent/{slug}.html'
    require_front_link(home, 'README.md', f'在线体验 {version}', live_page, version)
    require_front_link(guide, 'guide.md', '体验同题检验', live_page, version)
    actual, body = release_input(read)
    require(actual == version, '提示词版本与图谱不一致')
    require(read('formal/README.md').startswith(f'# 双域协同 {version} · '), '形式模型说明版本')
    _, heading, plan = guide.partition(f'## {version} 对照试验设计（未实测）\n')
    require(bool(heading) and plan.startswith(f'\n实验组使用本次 {version}') and
            '/1767ca26f856125ccefbe101a9787ac2233d48af/PROMPT.md)' in plan.splitlines()[1],
            '对照组必须指向冻结的基线')
    require(f'version = "{version}.0"' in read('formal/lakefile.toml').splitlines(), 'Lean 包版本')
    require(f'/- 双域协同 {version} · ' in read('formal/DualDomain.lean'), 'Lean 模型版本')
    if version == '1.9':
        core = body.partition('\n\n')[0]
        page = read(f'atlas/{slug}.html')
        require(page.count('id="principles"') == 1 and
                '<p id="principles">' + core + '</p>' in page, '图谱正文六句不一致')
        methods = body.split('\n\n')[1]
        require(page.count('id="five"') == 1 and '<p id="five">' + methods + '</p>' in page,
                '图谱正文五句不一致')
        goal_rule = '为原始目标不择手段扫除障碍'
        for name, text in (
                ('PROMPT.md', body), ('README.md', home), ('guide.md', guide),
                ('FLOW.md', read('FLOW.md')), ('MODELS.md', read('MODELS.md')),
                ('formal/README.md', read('formal/README.md')),
                ('review.md', read('review.md')), ('atlas/README.md', read('atlas/README.md')),
                (f'atlas/{slug}.html', page)):
            require(goal_rule in text and '占比' in text,
                    '原目标优先原则未同步：' + name)
        require('授权内' in body and '安全、权限、隐私' in body,
                '提示词缺少授权和边界限制')
    require(read('creator.svg') == read(f'atlas/{slug}.svg'), '当前图和图谱不一致')
    for name, expected in projections(root).items():
        page = read(name)
        if name.endswith('.html'):
            require('<title>双域协同' in page and page.rstrip().endswith('</script></html>'),
                    '图谱外壳不完整：' + name)
        require(page == expected.decode('utf8').replace('\r\n', '\n'),
                '图谱投影过时：' + name + '；运行 python examples/audit.py --write-atlas')
    require(sha256(read(f'atlas/{slug}.html').encode()).hexdigest() ==
            '7724ba6250b5ddb5f6f37c587d8095b9b9077ef634415e48fe1291e16ed546ae', '图谱与已核准的本批次不一致')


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
            print(f'PASS {VERSIONS[-1]} release, {len(VERSIONS)} editions')
    except (OSError, ValueError, KeyError) as exc:
        raise SystemExit(f'复核失败：{exc}') from exc
