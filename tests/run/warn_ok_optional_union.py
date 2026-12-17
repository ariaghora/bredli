# Optional and Union annotation members are fine, including int into float inside them.
from typing import Optional, Union

opt: Optional[int] = None
opt = 5
u: Union[int, str] = "a"
u = 3
uf: Union[int, float] = True


def half(n: int) -> Optional[int]:
    if n % 2 == 0:
        return n // 2
    return None


def same(x: Optional[int]) -> Optional[int]:
    if x is None:
        return None
    return x


print(opt, u, uf, half(4), half(3), same(None), same(8))
