"""Finite transfer and regression check for the 1.8 guide."""
from itertools import product

from rotation import key, same


def evaluate(always: bool, scoped: bool, flip: bool) -> int:
    words = [''.join(w) for w in product('ABC', repeat=4)]
    names = {w: key(w, flip=always or (scoped and flip)) for w in words}
    return sum(
        (names[a] == names[b]) != same(a, b, flip=flip)
        for a, b in product(words, repeat=2)
    )


def admitted(base: tuple[int, int], new: tuple[int, int], *, live: bool) -> bool:
    return live and new[0] <= base[0] and new[1] < base[1]


def main() -> None:
    scores: list[tuple[int, int]] = []
    for name in ('directed', 'always', 'scoped'):
        always, scoped = name == 'always', name == 'scoped'
        pair = evaluate(always, scoped, False), evaluate(always, scoped, True)
        scores.append(pair)
        print(name, *pair, 'errors per 6561 pairs')
    base, rigid, selected = scores
    if not (base[0] == 0 < base[1] and rigid[0] > 0 and rigid[1] == 0
            and selected == (0, 0)):
        raise AssertionError(scores)
    if (admitted(base, base, live=True) or admitted(base, rigid, live=True)
            or admitted(base, selected, live=False)
            or not admitted(base, selected, live=True)):
        raise AssertionError('growth gate')
    print('PASS scoped reuse, regression and withdrawal')


if __name__ == '__main__':
    main()
