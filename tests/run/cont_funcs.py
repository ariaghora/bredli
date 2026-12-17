# functions taking and returning lists, dicts and tuples; mutation through an alias is visible to the caller
def fill(n: int) -> list[int]:
    out: list[int] = []
    for i in range(n):
        out.append(i * i)
    return out


def total(xs: list[int]) -> int:
    t = 0
    for x in xs:
        t += x
    return t


def bump(xs: list[int]) -> None:
    for i in range(len(xs)):
        xs[i] += 1
    xs.append(0)


def count_chars(s: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for ch in s:
        if ch in counts:
            counts[ch] += 1
        else:
            counts[ch] = 1
    return counts


def minmax(xs: list[int]) -> tuple[int, int]:
    lo = xs[0]
    hi = xs[0]
    for x in xs:
        if x < lo:
            lo = x
        if x > hi:
            hi = x
    return (lo, hi)


def first_word_len(words: list[str]) -> int:
    return len(words[0]) if words else -1


def pair(a: int, b: str) -> tuple[int, str]:
    return (a, b)


data = fill(6)
print(data, total(data))
bump(data)
print(data, total(data))
print(count_chars("mississippi"))
r = minmax([5, 3, 9, -2, 7])
print(r, r[0], r[1])
print(first_word_len(["abc"]), first_word_len([]))
print(pair(1, "x"), pair(2, "y")[1])
