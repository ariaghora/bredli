# annotations: list[int], list[list[int]], dict[str, list[int]], tuple[int, str], tuple[int, ...], dict of Optional and Union
from typing import Optional, Union

a: list[int] = [1, 2]
b: list[list[int]] = [[1], [2, 3]]
c: dict[str, list[int]] = {"k": [1]}
d: tuple[int, str] = (1, "x")
e: tuple[int, int, int] = (1, 2, 3)
f: dict[str, Optional[int]] = {"a": None, "b": 2}
g: dict[str, Union[int, str]] = {"a": 1, "b": "two"}
h: list[Optional[str]] = [None, "s"]
i: list[tuple[int, int]] = [(1, 2), (3, 4)]
c["k"].append(2)
b[0].append(9)
f["c"] = 3
g["c"] = "three"
h.append(None)
i.append((5, 6))
print(a, b, c, d, e, f, g, h, i)
print(len(b), len(c["k"]), d[1], e[-1], f["a"], g["b"], h[1], i[2][1])


def total(xs: list[tuple[int, int]]) -> int:
    t = 0
    for p in xs:
        t += p[0] * p[1]
    return t


print(total(i))
