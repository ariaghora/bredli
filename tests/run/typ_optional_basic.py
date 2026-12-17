# Optional[int] parameters and returns: None and int values, is None and is not None checks
from typing import Optional


def half(n: int) -> Optional[int]:
    if n % 2 == 0:
        return n // 2
    return None


def or_zero(x: Optional[int]) -> int:
    if x is None:
        return 0
    return x


def describe(x: Optional[int]) -> str:
    if x is not None:
        return "int " + str(x)
    return "none"


for i in range(5):
    h = half(i)
    print(i, h, or_zero(h), describe(h), h is None)
print(or_zero(None), describe(None), describe(7))
