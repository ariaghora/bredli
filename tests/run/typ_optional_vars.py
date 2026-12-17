# Optional variables at module level and in functions: None, then a value, then None again; Optional lists and strs
from typing import Optional

x: Optional[int] = None
print(x, x is None)
x = 5
print(x, x is None, x + 1)
x = None
print(x)
y: Optional[str] = None
for w in ["a", "bb", "ccc"]:
    if y is None or len(w) > len(y):
        y = w
print(y)
z: Optional[list[int]] = None
print(z)
z = [1]
if z is not None:
    z.append(2)
print(z)


def longest(words: list[str]) -> Optional[str]:
    best: Optional[str] = None
    for w in words:
        if best is None or len(w) > len(best):
            best = w
    return best


print(longest(["x", "yyy", "zz"]), longest([]))
