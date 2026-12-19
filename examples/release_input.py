"""仓库发布与受信任的离线消费者共用的材料检查（不负责批准或写入）。"""
import re
from collections.abc import Callable
from hashlib import sha256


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


def release_input(read: Callable[[str], str]) -> tuple[str, str]:
    """read 只提供同一版本的 UTF-8 文本，CRLF 先转 LF。返回版本和正文。"""
    prompt = read('PROMPT.md')
    title = re.match(r'# 双域协同 ([0-9]+\.[0-9]+) · ', prompt)
    if title is None:
        raise ValueError('提示词缺少版本')
    version = title[1]
    raw = text_block(prompt, '提示词')
    require('<!--' not in raw and all(c.isprintable() or c in '\n\t' for c in raw),
            '通用正文中不得嵌入部署标记或控制字符')
    words = raw.strip()
    home = read('README.md')
    require(bool(words) and words not in home and '](PROMPT.md)' in home,
            '提示词为空、首页重复正文或缺少入口')
    require(f'**{version} ｜' in home, '首页版本')
    require(read('guide.md').startswith(f'# 双域协同 {version} · '), '指南版本')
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
    for edge in ('02 求解 → 05', '04 构造 → 05', '05 → 06', '05 → 07', '05 → 08',
                 '02 ⇢ 03', '06 ⇢ 01', '06 ⇢ 02', '06 ⇢ 05', '09 ⇢ 03'):
        matches = re.findall(r'(?<![0-9])' + re.escape(edge) + r'(?![0-9])', chart)
        require(len(matches) == 1, '工作流连线缺失或重复：' + edge)
    return version, words
