"""Executable AWM example: a new observation falsifies only one invariant."""
from dataclasses import dataclass
from typing import Literal

Action = Literal['swap', 'add']


@dataclass(frozen=True)
class Tray:
    left: int
    middle: int
    right: int

    @property
    def total(self) -> int:
        return self.left + self.middle + self.right


@dataclass(frozen=True)
class Observation:
    before: Tray
    action: Action
    after: Tray


def predict(before: Tray, action: Action, *, allow_add: bool = False) -> Tray | None:
    if action == 'swap':
        return Tray(before.middle, before.left, before.right)
    if action == 'add' and allow_add:
        return Tray(before.left + 1, before.middle, before.right)
    return None


def failures(observation: Observation) -> tuple[str, ...]:
    before, _, after = observation.before, observation.action, observation.after
    return tuple(name for name, equal in (
        ('总数守恒', before.total == after.total),
        ('右槽不变', before.right == after.right),
    ) if not equal)


def main() -> None:
    start = Tray(1, 0, 0)
    observed = Observation(start, 'add', Tray(2, 0, 0))
    print('合成观测：', observed)
    print('旧模型：', predict(start, observed.action))
    print('撤回：', '、'.join(failures(observed)))
    print('修订后与该观测一致：', predict(start, observed.action, allow_add=True) == observed.after)
    print('相符不构成跨域验证；用独立留出例复测。')


if __name__ == '__main__':
    main()
