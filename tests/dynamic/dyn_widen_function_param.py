# a parameter of a declared type reassigned inside the function is fine; a fresh local widens; values flow to callers
from typing import Union


def show(v: Union[int, str, float, list, None]) -> str:
    return type(v).__name__ + ":" + str(v)


def run(n: int) -> str:
    cur = n
    parts: list[str] = []
    parts.append(show(cur))
    cur = cur * 1.5
    parts.append(show(cur))
    cur = str(cur)
    parts.append(show(cur))
    cur = [cur, n]
    parts.append(show(cur))
    cur = None
    parts.append(show(cur))
    return parts[0] + " " + parts[1] + " " + parts[2] + " " + parts[3] + " " + parts[4]


print(run(2))
print(run(-4))
