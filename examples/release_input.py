"""仓库发布与受信任的离线消费者共用的材料检查（不负责批准或写入）。"""
import re
from collections.abc import Callable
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


VERSION = '2.0'
HISTORY = tuple(f'1.{i}' for i in range(10))
VERSIONS = (*HISTORY, VERSION)
SITE = 'https://op15066212.github.io/dual-domain-agent/'
PROGRAMME = '探索纲领：寻找更自然、更普遍、更简洁、更可靠的世界图景。'
CRITERIA = '判据：少特设、跨域稳定、高压缩；可重复检验、可修正。'
CORE = 'AWM（Algebraic World Model，代数世界模型）是双域协同 2.0 的唯一核心理论。'
STEPS = ('观察', '建模', '复验', '证明', '修正')


def filename(version: str) -> str:
    return 'v' + version.replace('.', '-') + '.html'


def approved_prompt(prompt: str) -> tuple[str, str]:
    require(prompt.startswith(f'# 双域协同 {VERSION} · '), '提示词版本不一致')
    raw = text_block(prompt, '提示词')
    require('<!--' not in raw and all(c.isprintable() or c == '\n' for c in raw),
            '正文不得包含部署标记或控制字符')
    require(raw.split('\n\n', 1)[0] == PROGRAMME + '\n' + CRITERIA, '提示词纲领与判据缺失或混版')
    require(CORE in raw and all(raw.count(f'\n{i}. {s}：') == 1 for i, s in enumerate(STEPS, 1)),
            '提示词缺少唯一核心或完整的 AWM 循环')
    require('探索域负责' in raw and '交付域负责' in raw, '提示词缺少双域职责')
    return VERSION, raw


def release_input(read: Callable[[str], str]) -> tuple[str, str]:
    version, body = approved_prompt(read('PROMPT.md'))
    page = SITE + filename(version)
    for name, caption in (('README.md', f'在线体验 {version}'), ('guide.md', '体验同题检验')):
        doc = read(name)
        require(doc.startswith(f'# 双域协同 {version} · ') and has_front_link(doc, name, caption, page, version),
                f'{name}：在线入口缺失、混版或不唯一')
    require(has_front_link(read('README.md'), 'README.md', '取用纯文本提示词',
                           SITE + f'prompt-{version.replace(".", "-")}.txt', version), '首页提示词入口缺失、混版或不唯一')
    flow = read('FLOW.md')
    require(flow.startswith(f'# 双域协同 {version} · ') and f'> {PROGRAMME}\n>\n> {CRITERIA}' in flow and
            '## 唯一核心：AWM' in flow, 'FLOW.md：纲领或唯一核心不一致')
    return version, body
