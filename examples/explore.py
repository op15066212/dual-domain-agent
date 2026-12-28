"""Bounded exploration and reuse, with the existing rotation example. Python 3.10+."""

from dataclasses import dataclass, replace
from collections.abc import Iterator
from itertools import product

if __package__:
    from .rotation import check, key, same
else:  # direct invocation documented in README.md
    from rotation import check, key, same


@dataclass(frozen=True)
class Trial:
    name: str
    cost: int
    question: str
    change: str
    allowed: bool = True
    condition: str = ""

    @property
    def identity(self) -> tuple[str, str] | tuple[str, str, str]:
        # A missing condition keeps the original two-field key.
        pair = (self.question.strip(), self.change.strip())
        return (*pair, self.condition.strip()) if self.condition.strip() else pair


def choose(
    options: list[Trial],
    left: int,
    reserve: int,
    seen: set[tuple[str, str] | tuple[str, str, str]]
) -> Trial | None:
    if type(left) is not int or type(reserve) is not int:
        return None
    if not 0 <= reserve <= left:
        return None
    eligible = (
        t
        for t in options
        if t.allowed is True
        and type(t.cost) is int
        and 0 < t.cost <= left - reserve
        and t.question.strip()
        and t.change.strip()
        and t.identity not in seen
    )
    return min(eligible, key=lambda t: (t.cost, t.name), default=None)


@dataclass(frozen=True)
class Tool:
    version: int
    dependencies: tuple[tuple[str, int], ...] = ()
    retired: bool = False


def reusable(
    catalog: dict[str, Tool], name: str, expected: int, trail: tuple[str, ...] = ()
) -> bool:
    """Check every reachable edge, expanding each tool at most once."""
    blocked = set(trail)
    active: set[str] = set()
    done: set[str] = set()
    # Each frame owns one unfinished node and the remaining edges from it.
    # The initial frame has no node: it supplies the root requirement.
    frames: list[tuple[str | None, Iterator[tuple[str, int]]]] = [
        (None, iter(((name, expected),)))
    ]
    while frames:
        parent, edges = frames[-1]
        edge = next(edges, None)
        if edge is None:
            frames.pop()
            if parent is not None:
                active.remove(parent)
                done.add(parent)
            continue
        node, version = edge
        item = catalog.get(node)
        if (node in blocked or node in active or item is None or item.retired is not False
                or type(version) is not int or type(item.version) is not int
                or version != item.version):
            return False
        if node not in done:
            active.add(node)
            frames.append((node, iter(item.dependencies)))
    return True


def group(words: list[str], *, flip: bool) -> dict[str, list[str]]:
    result: dict[str, list[str]] = {}
    for word in words:
        result.setdefault(key(word, flip=flip), []).append(word)
    return result


def main() -> None:
    look = Trial("heads", 2, "fixed origin?", "add a downbeat")
    invert = Trial("reverse", 1, "flip?", "reverse input")
    options = [look, invert]
    seen: set[tuple[str, str] | tuple[str, str, str]] = set()
    left, reserve = 7, 3
    check(choose(options, left, reserve, seen) == invert, "cheap discriminator")
    check(
        choose([replace(invert, allowed=False)], left, reserve, seen) is None,
        "withdrawn permission",
    )
    check(
        choose([replace(invert, cost=0)], left, reserve, seen) is None, "zero cost loop"
    )
    check(choose([invert], True, 0, set()) is None, "boolean budget")
    check(
        choose([replace(invert, cost=True)], left, reserve, set()) is None,
        "boolean trial cost",
    )
    while (trial := choose(options, left, reserve, seen)) is not None:
        seen.add(trial.identity)
        left -= trial.cost
    check(left == 4 and len(seen) == 2, "no rebranding of the same question")
    check(
        choose([replace(invert, name="alias")], left, reserve, seen) is None,
        "renaming cannot bypass duplicate detection",
    )
    padded = replace(invert, question=" flip? ")
    check(choose([padded], left, reserve, seen) is None, "outer spaces are not a change")
    alternate = replace(invert, condition="bracelet")
    check(choose([alternate], left, reserve, seen) == alternate, "new condition")
    check(choose([alternate], left, reserve, {alternate.identity}) is None, "same condition")
    proposed = choose([invert], left, reserve, set())
    check(proposed == invert, "proposal fits before revocation")
    if proposed is None:
        raise AssertionError("missing proposal")
    current = replace(proposed, allowed=False)
    check(choose([current], left, reserve, set()) is None, "recheck before dispatch")
    check(choose([look], 4, reserve, set()) is None, "protect original task")
    check(choose([look], 5, reserve, set()) == look, "exact budget")
    check(choose([invert], 1, 2, set()) is None, "reserve deficit")
    # An endless source of fresh questions still shares the initial allowance.
    left = 7
    spent_trials = 0
    for i in range(10):
        nxt = choose([replace(invert, question=str(i))], left, reserve, set())
        if nxt is None:
            break
        left -= nxt.cost
        spent_trials += 1
    check(left == reserve and spent_trials == 4, "no fresh budget for descendants")

    catalog = {
        "key": Tool(1),
        "group": Tool(1, (("key", 1),)),
        "index": Tool(1, (("group", 1),)),
        "other": Tool(1),
    }
    check(reusable(catalog, "index", 1), "initial reuse")
    check(not reusable(catalog, "index", True), "boolean requested version")
    check(not reusable({"key": Tool(True)}, "key", 1), "boolean catalog version")
    check(not reusable(catalog, "missing", 1), "missing tool")
    catalog["key"] = Tool(2)
    check(not reusable(catalog, "index", 1), "transitive version mismatch")
    check(reusable(catalog, "other", 1), "unrelated tool still usable")
    catalog.update(group=Tool(2, (("key", 2),)), index=Tool(2, (("group", 2),)))
    check(reusable(catalog, "index", 2), "updated references")
    words = ["ABC", "BCA", "CBA", "AAA"]
    for flip in (True, False):
        buckets = group(words, flip=flip)
        for x, y in product(words, repeat=2):
            check(
                any(x in bucket and y in bucket for bucket in buckets.values())
                == same(x, y, flip=flip),
                "independent integration check",
            )
    catalog["key"] = Tool(2, retired=True)
    check(not reusable(catalog, "index", 2), "retired upstream")
    catalog["key"] = Tool(2, (("index", 2),))
    check(not reusable(catalog, "index", 2), "circular support")
    print(
        "PASS budget, duplicates, revocation, dependency checks and 32 grouping pairs"
    )


if __name__ == "__main__":
    main()
