# Union[int, str] and Union[int, str, float] parameters and returns, dispatch with isinstance
from typing import Union


def describe(x: Union[int, str]) -> str:
    if isinstance(x, int):
        return "int " + str(x + 1)
    return "str " + x.upper()


def twice(x: Union[int, str, float]) -> Union[int, str, float]:
    return x * 2


def kind(x: Union[int, str, float]) -> str:
    if isinstance(x, bool):
        return "bool"
    if isinstance(x, int):
        return "int"
    if isinstance(x, float):
        return "float"
    return "str"


items: list[Union[int, str]] = [1, "a", 2, "b"]
for v in items:
    print(describe(v))
print(twice(4), twice("ab"), twice(1.25), twice(0), twice(""))
print(kind(1), kind("s"), kind(2.5), kind(True))
print(describe(True))
