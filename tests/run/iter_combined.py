# enumerate / zip / sorted / reversed inside functions and classes, with typed and inferred values
def dot(a: list[int], b: list[int]) -> int:
    total = 0
    for p in zip(a, b):
        total += p[0] * p[1]
    return total


def index_of_max(xs: list[int]) -> int:
    best = 0
    for p in enumerate(xs):
        if p[1] > xs[best]:
            best = p[0]
    return best


def ranked(scores: dict[str, int]) -> list[str]:
    ordered = sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))
    return [kv[0] for kv in ordered]


def palindrome(s: str) -> bool:
    return list(s) == list(reversed(s))


class Bag:
    def __init__(self, items: list[int]) -> None:
        self.items = items

    def add(self, v: int) -> None:
        self.items.append(v)

    def top(self, n: int) -> list[int]:
        return sorted(self.items, reverse=True)[:n]

    def positions(self) -> list[int]:
        return [p[0] for p in enumerate(self.items) if p[1] % 2 == 0]


print(dot([1, 2, 3], [4, 5, 6]), index_of_max([3, 9, 2, 9]), ranked({"b": 2, "a": 2, "c": 5}))
print(palindrome("racecar"), palindrome("ab"))
bag = Bag([5, 2])
for v in [8, 2, 9]:
    bag.add(v)
print(bag.top(3), bag.positions())
print(sorted(zip([3, 1, 2], "abc")), list(enumerate(sorted("hello"), 1)))
print([(i, v) for i, v in enumerate(reversed([1, 2, 3]))])
print(max(zip([1, 5, 2], "abc"))[1], min(enumerate([4, 2, 8]), key=lambda p: p[1])[0])
