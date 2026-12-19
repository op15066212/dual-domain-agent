"""Offline consistency checks for live entry points and design tables (Python 3.10+)."""
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSIONS = [f"1.{i}" for i in range(9)]
MAIN = ["理解", "求解", "核验", "创造", "控制"]
FULL = ["A 理解", "B 核验", "C 修订与追溯", "D 创造", "E 交接与停止"]


def require(ok: bool, label: str) -> None:
    if not ok:
        raise ValueError(label)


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
    series = ["双域协同 " + v for v in VERSIONS]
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
    require(header[1:-1] == VERSIONS and len(items) == 20, "逐版判读范围")
    for i, row in enumerate(items):
        code = "ABCDE"[i // 4] + str(i % 4 + 1)
        require(row[0].startswith(code + " "), code + "：题目顺序")
        require(list(map(number, row[1:-1])) == [detail[k][i] for k in series], code + "：纵横表不符")
    versions, *comparison = table(doc, "版本 | 1.0")
    require(versions[1:] == VERSIONS and len(comparison) == 2, "版本范围")
    for row, board in zip(comparison, (main, full), strict=True):
        require(row[1:] == [board[k][-1] for k in series], row[0] + "：版本总分")
    _, *trends = table(doc, "版本 | A 理解")
    for i, (row, key) in enumerate(zip(trends, series, strict=True)):
        require(row[0] == VERSIONS[i] and row[1:-1] == full[key][2:], key + "：版本分项")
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


def audit_release(root: Path) -> None:
    """Check live entry points only. Historical snapshots keep their original versions."""
    version = VERSIONS[-1]
    slug = 'v' + version.replace('.', '-')

    def read(name: str) -> str:
        return (root / name).read_text(encoding='utf-8')

    home, guide = read('README.md'), read('guide.md')
    source = read('PROMPT.md')
    for path in ('PROMPT.md', 'guide.md', 'formal/README.md'):
        require(read(path).startswith(f'# 双域协同 {version} · '), path + '：标题版本')
    lines = source.split('\n')
    marks = [(i, line) for i, line in enumerate(lines) if line.lstrip().startswith('```')]
    require([line for _, line in marks] == ['```text', '```'], '提示词必须只有一个闭合的 text 块')
    words = '\n'.join(lines[marks[0][0] + 1:marks[1][0]]).strip()
    require('<!--' not in words and all(c.isprintable() or c in '\n\t' for c in words),
            '通用正文中不得嵌入部署标记或控制字符')
    require(bool(words) and words not in home and '](PROMPT.md)' in home,
            '提示词为空、首页重复正文或缺少入口')
    require(f'**{version} ｜' in home, '首页版本')
    for doc in (home, guide):
        require(f'/{slug}.html)' in doc, '在线入口版本')
    _, heading, plan = guide.partition(f'## {version} 对照试验设计（未实测）\n')
    require(bool(heading) and plan.startswith('\n实验组使用 ') and
            '/51092489296e0b250aca25914c708364c0a45215/PROMPT.md)' in plan.splitlines()[1],
            '旧对照试验必须指向冻结版本')
    require(f'version = "{version}.0"' in read('formal/lakefile.toml').splitlines(), 'Lean 包版本')
    require(f'/- 双域协同 {version} · ' in read('formal/DualDomain.lean'), 'Lean 模型版本')
    diagram = read('creator.svg')
    require(f'<title>双域协同 {version} · ' in diagram and diagram == read(f'atlas/{slug}.svg'),
            '当前图和图谱不一致')
    for v in VERSIONS:
        page = read('atlas/v' + v.replace('.', '-') + '.html')
        require('<title>双域协同' in page and 'location.pathname' in page and
                page.rstrip().endswith('</script></html>'), '图谱外壳不完整：' + v)
    flow = read('FLOW.md')
    digest = sha256(diagram.encode('utf-8')).hexdigest()
    require(flow.startswith(f'### 造物者 · 双域协同 {version} ｜') and
            flow.rstrip().endswith(f'<!-- creator.svg sha256-lf: {digest} -->'),
            '流程图文字版与主图版本或指纹不同，请先核对转写')
    for i in range(1, 10):
        require(f'{i:02d} ' in flow, f'流程图文字版缺少节点 {i:02d}')
    for edge in ('02 求解 → 05', '04 构造 → 05', '05 → 06', '05 → 07', '05 → 08',
                 '02 ⇢ 03', '06 ⇢ 01', '06 ⇢ 02', '06 ⇢ 05', '09 ⇢ 03'):
        require(flow.count(edge) == 1, '工作流连线缺失或重复：' + edge)


if __name__ == "__main__":
    try:
        audit_release(ROOT)
        audit(
            (ROOT / "双域协同架构设计评估.md").read_text(encoding="utf-8"),
            (ROOT / "主榜前十名架构分析.md").read_text(encoding="utf-8"),
        )
    except (OSError, ValueError, KeyError) as exc:
        raise SystemExit(f"版本或榜单复算失败：{exc}") from exc
    print(f"PASS {VERSIONS[-1]} release, 33 main, 29 completeness, 580 items, 9 versions, weighted top 5, distinct top 10")
