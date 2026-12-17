# Union[int, float] results: the int/float tag of each value survives (3 prints as 3, 3.0 as 3.0)
from typing import Union


def halve(n: int) -> Union[int, float]:
    if n % 2 == 0:
        return n // 2
    return n / 2


def add(a: Union[int, float], b: Union[int, float]) -> Union[int, float]:
    return a + b


for i in range(1, 6):
    print(i, halve(i), add(halve(i), 1), add(halve(i), 0.5))
print(add(1, 2), add(1, 2.0), add(1.5, 2), halve(10) == 5, halve(10) == 5.0)
