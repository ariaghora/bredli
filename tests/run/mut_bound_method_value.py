# A bound method stored as a value while the instance changes.
class Counter:
    def __init__(self) -> None:
        self.n = 0

    def bump(self) -> int:
        self.n += 1
        return self.n


c = Counter()
step = c.bump
print(step())
