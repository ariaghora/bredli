# Values of unknown type stored into typed slots.
from typing import Optional, Union


# P3 (docs/DESIGN.md): a Value (a list element, a dict value, a tuple item, a function result, a union) that is stored into a slot
# declared with a plain type is unboxed with a checked unboxer. A program that keeps its annotations never sees the check fail:
# this test runs every kind of declared slot (variable, parameter, return, method parameter, augmented assignment) with a Value
# of the right type and compares with CPython.
class Tag:
    def __init__(self, v: int) -> None:
        self.v = v


class Box:
    def __init__(self, v: int) -> None:
        self.v = v

    def put(self, other: Tag, n: int, f: float, s: str, b: bool) -> str:
        return s + str(self.v + other.v + n) + str(f) + str(b)


def take(a: int, b: float, c: str, d: bool, e: Box, g: list[int], h: dict[str, int], t: tuple[int, str]) -> str:
    return str(a + 1) + ' ' + str(b * 2) + ' ' + c.upper() + ' ' + str(not d) + ' ' + str(e.v) + ' ' + str(len(g)) + ' ' + str(h['k']) + ' ' + t[1]


def first_int(xs: list[int]) -> int:
    return xs[0]


def first_float(xs: list[float]) -> float:
    return xs[0]


def first_str(xs: list[str]) -> str:
    return xs[0]


def first_bool(xs: list[bool]) -> bool:
    return xs[0]


def first_box(xs: list[Box]) -> Box:
    return xs[0]


def first_list(xs: list[list[int]]) -> list[int]:
    return xs[0]


def first_dict(xs: list[dict[str, int]]) -> dict[str, int]:
    return xs[0]


def first_tuple(xs: list[tuple[int, str]]) -> tuple[int, str]:
    return xs[0]


def locals_(xs: list[int], fs: list[float], ss: list[str], bs: list[bool], bx: list[Box], ls: list[list[int]],
            ds: list[dict[str, int]], ts: list[tuple[int, str]]) -> None:
    a: int = xs[0]
    f: float = fs[0]
    s: str = ss[0]
    b: bool = bs[0]
    x: Box = bx[0]
    l: list[int] = ls[0]
    d: dict[str, int] = ds[0]
    t: tuple[int, str] = ts[0]
    print(a + 1, f * 2, s + '!', not b, x.v, l, d, t)
    # a declared variable assigned again from a Value
    a = xs[1]
    f = fs[1]
    s = ss[1]
    b = bs[1]
    x = bx[1]
    l = ls[1]
    d = ds[1]
    t = ts[1]
    print(a + 1, f * 2, s + '!', not b, x.v, l, d, t)
    # augmented assignment of a declared variable with a Value operand
    a += xs[0]
    f += fs[0]
    s += ss[0]
    print(a, f, s)
    # a declared variable fed by a loop over a list
    last: int = 0
    for v in xs:
        last = v
    print(last)


ints = [3, 4]
floats = [1.5, 2]
strs = ['p', 'q']
bools = [True, False]
boxes = [Box(1), Box(2)]
tags = [Tag(5)]
lists = [[1, 2], [3]]
dicts = [{'k': 5}, {'k': 6}]
tuples = [(1, 'a'), (2, 'b')]
locals_(ints, floats, strs, bools, boxes, lists, dicts, tuples)
print(take(ints[0], floats[1], strs[0], bools[0], boxes[1], lists[0], dicts[1], tuples[1]))
print(first_int(ints), first_float(floats), first_str(strs), first_bool(bools), first_box(boxes).v, first_list(lists),
      first_dict(dicts), first_tuple(tuples))
print(boxes[0].put(tags[0], ints[0], floats[0], strs[0], bools[0]))
d: dict[str, int] = {'a': 7}
k: int = d['a']
t: tuple[int, str] = (8, 'z')
i: int = t[0]
z: str = t[1]
print(k + 1, i + 1, z * 2)


def narrowed(o: Optional[int], u: Union[int, str]) -> int:
    if o is None:
        return -1
    y: int = o
    if isinstance(u, int):
        w: int = u
        return y + w
    return y + len(u)


print(narrowed(None, 1), narrowed(2, 3), narrowed(4, 'abc'))
