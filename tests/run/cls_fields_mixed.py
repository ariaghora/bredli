# fields of different types in one class: int, str, float, bool, list, None
class Record:
    def __init__(self, n: int, name: str, ratio: float, ok: bool) -> None:
        self.n = n
        self.name = name
        self.ratio = ratio
        self.ok = ok
        self.tags = [n, n + 1]
        self.nothing = None

    def describe(self) -> str:
        return self.name + ":" + str(self.n) + ":" + str(self.ratio) + ":" + str(self.ok)


r = Record(7, "seven", 0.5, True)
print(r.n, r.name, r.ratio, r.ok, r.tags, r.nothing)
print(r.describe())
r.n = r.n * 6
r.tags = [1]
r.ok = not r.ok
print(r.n, r.tags, r.ok)
print(r.describe())
