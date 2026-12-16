"""教学用循环表示。每个字符一个符号，保留长度，默认有方向。

最小循环表示的先例见 references/creator.md S33。本例枚举所有轮转，
每次取名的最坏时间为二次，不是 Booth 的线性时间算法。
"""

from itertools import product


def key(word: str, *, flip: bool = False) -> str:
    """选定起点。空串有唯一表示，允许翻面时也比较反向。"""
    versions = (word, word[::-1]) if flip else (word,)
    return min(
        (v[i:] + v[:i] for v in versions for i in range(len(v))),
        default="",
    )


def same(left: str, right: str, *, flip: bool = False) -> bool:
    """独立的判同方法。等长串出现在两份相接的原串中即为轮转。"""
    if len(left) != len(right):
        return False
    doubled = left + left
    return right in doubled or (flip and right[::-1] in doubled)


def check(condition: bool, case: object) -> None:
    if not condition:
        raise AssertionError(case)


def main() -> None:
    check(key("1100") == key("0011") == "0011", "移动起点")
    check(key("1010") == "0101", "间隔")
    check("1100".count("1") == "1010".count("1") and not same("1100", "1010"), "误合并")
    check(key("ABC") == key("BCA") != key("CBA"), "有方向的珠环")
    check(key("ABC", flip=True) == key("CBA", flip=True), "手链可翻面")
    check(key("") == "" and not same("01", "0101"), "空串与长度")
    pairs = 0
    for alphabet, size in (("01", 7), ("ABC", 4)):
        words = ["".join(t) for n in range(size + 1) for t in product(alphabet, repeat=n)]
        for flip in (False, True):
            keys = {w: key(w, flip=flip) for w in words}
            for left, right in product(words, repeat=2):
                check(
                    (keys[left] == keys[right]) == same(left, right, flip=flip),
                    (left, right, flip),
                )
                pairs += 1
    print(f"PASS {pairs} pairs | 1100 -> {key('1100')} | 1010 -> {key('1010')}")
    print("ABC vs CBA | rotation: different | rotation + reflection: equal")


if __name__ == "__main__":
    main()
