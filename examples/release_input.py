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
SITE = 'https://op15066212.github.io/dual-domain-agent/'
CORE = '把 AWM（Algebraic World Model）当成唯一核心理论。'
QUESTION = '身处不断变化的世界，我们怎样获得可靠的知识？自己的行动改变了什么，什么证据会让我们改判？'
STRUCTURE_QUESTION = '哪些规则生成了眼前的现象，又排除了哪些可能？换一种表示、行动顺序或规则，什么仍然成立？'
PROGRAMME = '持续试探、检验与修正。'
CRITERIA = '少特设，保区别，跨域稳定，高压缩。'
CHARTER = (
    CORE,
    '核心问题\n' + QUESTION,
    STRUCTURE_QUESTION,
    '探索纲领\n' + PROGRAMME,
    '在变化中发现不变，在复杂中寻找简洁，在差异中发现统一，在统一中保留关键区别。',
    '寻求更自然、更普遍、更简洁、更可靠的世界图景。',
    '判据\n' + CRITERIA,
    '可重复检验，可形式验证，可持续修正。',
    '自我约束\n让探索的方法，也成为探索的对象。',
)
PLAIN = '\n\n'.join(CHARTER)
MARKDOWN = '\n\n'.join('## ' + part.replace('\n', '\n\n') if '\n' in part else part
                       for part in CHARTER)

STEPS = ('试探', '建模', '检验', '证明', '修正')


def filename(version: str) -> str:
    return 'v' + version.replace('.', '-') + '.html'


def approved_prompt(prompt: str) -> tuple[str, str]:
    require(prompt.startswith(f'# 双域协同 {VERSION} · '), '提示词版本不一致')
    raw = text_block(prompt, '提示词')
    require('<!--' not in raw and all(c.isprintable() or c == '\n' for c in raw),
            '正文不得包含部署标记或控制字符')
    require(raw.startswith(PLAIN + '\n\n') and raw.count(PLAIN) == 1,
            '提示词的核心、问题、纲领、判据或自我约束缺失、重复或混版')
    require(CORE in raw and all(raw.count(f'\n{i}. {s}：') == 1 for i, s in enumerate(STEPS, 1)),
            '提示词缺少唯一核心或完整的 AWM 循环')
    require(all(part in raw for part in ('可说域', '显形域', '探索域负责', '交付域负责')), '提示词缺少双域或工作职责')
    for label in ('事实唯一', '规则唯一', '契约唯一', '差异保真', '持续反查'):
        entries = [line.removeprefix(f'- {label}。').strip() for line in raw.splitlines()
                   if line.startswith(f'- {label}。')]
        require(len(entries) == 1 and entries[0], f'提示词落实原则缺失、空白或重复：{label}')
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
    require('](PROMPT.md)' in flow, '工作契约缺少提示词正本链接')
    for name in ('README.md', 'FLOW.md'):
        require(read(name).count(MARKDOWN) == 1, f'{name}：纲领全文缺失、重复或混版')
    require(flow.startswith(f'# 双域协同 {version} · ') and
            '## 唯一核心：AWM' in flow, 'FLOW.md：纲领或唯一核心不一致')
    return version, body
