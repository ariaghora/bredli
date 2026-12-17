# bare list, dict and tuple annotations (mypy --strict rejects them): the containers hold anything
from typing import Union

xs: list = [1, "a", None]
d: dict = {}
t: tuple = (1, "b")
d["k"] = xs
d[2] = t
print(xs, d, t)


def first(items: list) -> Union[int, str, list, None]:
    return items[0]


def count(table: dict) -> int:
    return len(table)


def second(pair: tuple) -> str:
    return pair[1]


print(first(xs), first([[1], 2]), count(d), count({}), second(t))
xs.append(d)
print(len(xs), xs[-1]["k"][1])
