"""仓库发布与受信任的离线消费者共用的材料检查（不负责批准或写入）。"""
import re
from collections.abc import Callable
from hashlib import sha256
from html import unescape


def require(ok: bool, label: str) -> None:
    if not ok:
        raise ValueError(label)


def text_block(doc: str, label: str) -> str:
    lines = doc.split('\n')
    fence = chr(96) * 3
    marks = [(i, line) for i, line in enumerate(lines) if line.lstrip().startswith(fence)]
    require([line for _, line in marks] == [fence + 'text', fence],
            label + '必须只有一个闭合的 text 块')
    return '\n'.join(lines[marks[0][0] + 1:marks[1][0]])


def has_front_link(doc: str, name: str, caption: str, url: str, version: str) -> bool:
    """Only the opening link group is a live entry point."""
    title, *rest = doc.split('\n\n', 3)
    if not title.startswith('# ') or '\n' in title or '<' in title:
        return False
    if name == 'README.md':
        lead = rest[0] if rest else ''
        if not (lead.startswith(f'**{version} ｜') and lead.endswith('**')
                and '\n' not in lead and '<' not in lead):
            return False
        rest = rest[1:]
    links = rest[0].split(' · ') if rest else []
    matching = []
    for link in links:
        parsed = re.fullmatch(r'\[([^\[\]\r\n\x60<>]+)\]\(([^()\s<>\x60]+)\)', link)
        if parsed is None:
            return False
        label, _ = parsed.groups()
        if ' '.join(unescape(label).split()) == caption:
            matching.append(link)
    return matching == [f'[{caption}]({url})']


def approved_prompt(prompt: str) -> tuple[str, str]:
    """核准单份 LF 格式的提示词；不依赖仓库其他文档。"""
    title = re.match(r'# 双域协同 ([0-9]+\.[0-9]+) · ', prompt)
    if title is None:
        raise ValueError('提示词缺少版本')
    version = title[1]
    require(version == '1.9', '本读取器只核准本批 1.9 材料')
    raw = text_block(prompt, '提示词')
    require('<!--' not in raw and all(c.isprintable() or c in '\n\t' for c in raw),
            '通用正文中不得嵌入部署标记或控制字符')
    core = raw.partition('\n\n')[0]
    require(sha256(core.encode()).hexdigest() ==
            'fe2b31d81223e0a629e8a4630175035dae7e98bdd35b60f06a92bdeb7b2a4f48',
            'PROMPT.md：六句原文缺失或变更')
    methods = raw.partition('\n\n')[2].partition('\n\n')[0]
    require(sha256(methods.encode()).hexdigest() ==
            'a0793cfbfb03e7e4063b0f8c009e16423a7591c465c6e6c84daff783837c8b26',
            'PROMPT.md：本批次五句解释缺失或变更')
    require(sha256(raw.encode()).hexdigest() ==
            'a171f9a964ce1609d7aaaff04867342337e708e12a5916c958538e2966c97320',
            'PROMPT.md：内容与已核准的本批次不一致，检查截断、旧版和混用')
    return version, raw


def release_input(read: Callable[[str], str]) -> tuple[str, str]:
    """核对同一批 LF 格式的发布材料，返回版本和正文。"""
    version, raw = approved_prompt(read('PROMPT.md'))
    words = raw.strip()
    home = read('README.md')
    require(bool(words) and words not in home, '提示词为空或首页重复正文')
    require(has_front_link(home, 'README.md', '可直接使用的提示词', 'PROMPT.md', version),
            '首页提示词入口必须在开头导航，且指向 PROMPT.md')
    guide = read('guide.md')
    require(guide.startswith(f'# 双域协同 {version} · '), '指南版本')
    diagram = read('creator.svg')
    require(f'<title>双域协同 {version} · ' in diagram, '主图版本')
    flow = read('FLOW.md')
    digest = sha256(diagram.encode('utf-8')).hexdigest()
    require(flow.startswith(f'### 造物者 · 双域协同 {version} ｜') and
            flow.rstrip().endswith(f'\n\n<!-- creator.svg sha256-lf: {digest} -->'),
            '流程图文字版与主图版本或指纹不同，请先核对转写')
    chart = text_block(flow, '文字图')
    for i in range(1, 10):
        require(bool(re.search(rf'(?<![0-9]){i:02d} ', chart)), f'流程图文字版缺少节点 {i:02d}')
    edges = ('02 求解 → 05', '04 构造 → 05', '05 → 06', '05 → 07', '05 → 08',
                 '02 ⇢ 03', '06 ⇢ 01', '06 ⇢ 02', '06 ⇢ 05', '09 ⇢ 03')
    if tuple(map(int, version.split('.'))) >= (1, 9):
        edges += ('01 愿望 → 05',)
    for edge in edges:
        matches = re.findall(r'(?<![0-9])' + re.escape(edge) + r'(?![0-9])', chart)
        require(len(matches) == 1, '工作流连线缺失或重复：' + edge)
    core, _, rest = raw.partition('\n\n')
    methods = rest.partition('\n\n')[0]
    methods_quote = '> ' + methods.replace('\n', '\n>\n> ')
    quote = '> ' + core.replace('\n', '\n>\n> ')
    for name, doc, index in [('README.md', home, 3), ('guide.md', guide, 2),
                             ('FLOW.md', flow, 1)]:
        parts = doc.split('\n\n', index + 1)
        require(len(parts) > index and parts[index] == quote, name + '：开头六句不一致')
        require(doc.split('\n\n').count(methods_quote) == 1, name + '：五句解释不一致')
    # Pin the payload, not the filename or the self-reported version.
    # A reviewed change can replace a method; it must get a new, reviewed pin.
    for name, data, pin in (
        ('README.md', home, '5941f41218f3bc5cea4f1aac3fd5faa990aaab58de73fbec6d3004f8471ee2e4'),
        ('guide.md', guide, '04805dacbcb658a150d9a925866e257f39614c09c8548c1d39cfe17136825bc1'),
        ('FLOW.md', flow, '5e005808897cc076be4427dd53fff95e267255426124a4a2431e237c745d45a8'),
        ('creator.svg', diagram, '4f32594e3e5cba0e39a25c12263c1597d021cd43acc5e954fa04f6650d4e6f74'),
    ):
        require(sha256(data.encode('utf8')).hexdigest() == pin,
                name + '：内容与已核准的本批次不一致，检查截断、旧版和混用')
    return version, words
