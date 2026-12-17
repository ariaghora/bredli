# list[Union[int, str]]: building, appending, iterating, filtering with isinstance, printing
from typing import Union

vals: list[Union[int, str]] = [1, "a", 2, "b"]
vals.append(3)
vals.append("c")
print(vals, len(vals))
ints: list[int] = []
strs: list[str] = []
for v in vals:
    if isinstance(v, int):
        ints.append(v)
    else:
        strs.append(v)
print(ints, strs, sum(ints))
print([v for v in vals if isinstance(v, str)], [type(v).__name__ for v in vals])
vals[0] = "zero"
vals[1] = 10
print(vals, vals[0], vals[1], vals[-1])
mixed: list[Union[int, float, str]] = [1, 2.5, "x", True]
print(mixed, [isinstance(m, float) for m in mixed])
