# PEP 604 optional spelling: X | None and None | X, narrowing with is None, mixed Union spellings
from typing import Optional, Union


def half(n: int) -> int | None:
    if n % 2 == 0:
        return n // 2
    return None


def or_zero(x: int | None) -> int:
    if x is None:
        return 0
    return x


def left_none(x: None | str) -> str:
    if x is not None:
        return x
    return "none"


def mixed(x: int | None) -> Optional[int]:
    if x is None:
        return None
    return x + 1


def mixed2(x: Optional[int]) -> int | None:
    return x


def mixed_union(x: int | str | None) -> Union[int, str, None]:
    if x is None:
        return "none"
    return x


opt: Optional[int] = None
opt2: int | None = 5
print(opt, opt2, opt is None)
for i in range(4):
    h = half(i)
    print(i, h, or_zero(h), h is None)
print(or_zero(None), or_zero(4))
print(left_none(None), left_none("hi"))
print(mixed(None), mixed(3), mixed2(None), mixed2(7))
print(mixed_union(None), mixed_union(1), mixed_union("a"))
