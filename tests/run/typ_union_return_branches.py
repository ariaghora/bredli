# a function whose declared Union return type has a different type on each branch
from typing import Optional, Union


def pick(n: int) -> Union[int, str, None]:
    if n == 0:
        return None
    if n % 2 == 1:
        return n
    return "even" + str(n)


def pair(n: int) -> Optional[tuple[int, str]]:
    if n < 0:
        return None
    return (n, str(n))


for i in range(5):
    r = pick(i)
    print(i, r, type(r).__name__, r is None)
print(pair(3), pair(-1), pair(0))
vals = [pick(i) for i in range(4)]
print(vals)
