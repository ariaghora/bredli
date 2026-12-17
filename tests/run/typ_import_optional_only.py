# only Optional is imported from typing
from typing import Optional


def find(xs: list[int], t: int) -> Optional[int]:
    for i in range(len(xs)):
        if xs[i] == t:
            return i
    return None


print(find([5, 6, 7], 7), find([5, 6, 7], 8))
r = find([], 1)
print(r is None)
