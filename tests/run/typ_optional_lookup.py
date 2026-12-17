# Optional results of dict and list lookups used in a loop; None checks and arithmetic on the unwrapped values
from typing import Optional


def lookup(d: dict[str, int], key: str) -> Optional[int]:
    if key in d:
        return d[key]
    return None


def first(xs: list[int]) -> Optional[int]:
    if xs:
        return xs[0]
    return None


prices: dict[str, int] = {"apple": 3, "pear": 5}
total = 0
for name in ["apple", "kiwi", "pear", "fig"]:
    p = lookup(prices, name)
    if p is None:
        print(name, "missing")
    else:
        total += p
        print(name, p)
print(total)
print(first([4, 5]), first([]), lookup(prices, "pear"), lookup(prices, "x"))
