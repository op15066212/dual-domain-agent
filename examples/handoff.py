"""1.9：同一份计划或证据，是否足以代表原委托？只演示有限输入。"""
from dataclasses import dataclass
from itertools import product

if __package__:
    from .rotation import key, same
else:
    from rotation import key, same


@dataclass(frozen=True)
class Result:
    missing: frozenset[str]
    added: frozenset[str]
    omitted: frozenset[str]
    disputed: frozenset[str]
    refuted: frozenset[str]
    verdict: str
    may_publish: bool


def inspect_scope(required: frozenset[str], plan: frozenset[str],
                  supported: frozenset[str], against: frozenset[str] = frozenset(),
                  *, publish: bool = False) -> Result:
    """required 由委托及有效更正给出，plan 只是转述。仅处理同对象、版本与条件下的合取。"""
    disputed = required & supported & against
    refuted = (required & against) - supported
    missing = required - (supported | against)
    if refuted:
        verdict = 'refuted'
    elif disputed:
        verdict = 'disputed'
    elif not required or missing:
        verdict = 'unknown'
    else:
        verdict = 'supported'
    return Result(missing, plan - required, required - plan, disputed, refuted,
                  verdict, verdict == 'supported' and publish is True)


def scope_counts() -> tuple[int, int, int]:
    """两项可选义务，原题和计划各非空，观察可为空。统计只看计划会怎样。"""
    subsets = [frozenset(x for x, yes in zip(('new', 'live'), mask) if yes)
               for mask in product((False, True), repeat=2)]
    cases = false_pass = false_block = 0
    for required, plan, seen in product(subsets[1:], subsets[1:], subsets):
        verdict = inspect_scope(required, plan, seen).verdict
        expected = all(x in seen for x in required)
        if (verdict == 'supported') != expected:
            raise AssertionError((required, plan, seen))
        cases += 1
        false_pass += int(plan <= seen and not expected)
        false_block += int(not plan <= seen and expected)
    return cases, false_pass, false_block


def ring_errors(wish: bool, note: bool) -> int:
    """用转述的条件制作代表元，用原始条件独立检查全部有序对。"""
    words = [''.join(w) for w in product('ABC', repeat=4)]
    names = {w: key(w, flip=note) for w in words}
    return sum((names[a] == names[b]) != same(a, b, flip=wish)
               for a, b in product(words, repeat=2))


if __name__ == '__main__':
    counts = scope_counts()
    errors = [ring_errors(w, n) for w, n in product((False, True), repeat=2)]
    if counts != (36, 4, 4) or errors != [0, 96, 96, 0]:
        raise AssertionError((counts, errors))
    print('PASS scope (cases, false pass, false block):', counts)
    print('PASS mismatches per 6561 pairs (00, 01, 10, 11):', errors)
