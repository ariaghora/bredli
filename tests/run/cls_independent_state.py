# several instances of one class keep independent state
class Counter:
    def __init__(self, start: int, step: int) -> None:
        self.n = start
        self.step = step

    def tick(self) -> int:
        self.n = self.n + self.step
        return self.n


a = Counter(0, 1)
b = Counter(100, 10)
c = Counter(5, -1)
print(a.tick(), a.tick(), b.tick(), c.tick(), a.tick(), b.tick())
print(a.n, b.n, c.n)
b.n = 0
print(a.n, b.n, c.n)
d = a
d.tick()
print(a.n, d.n)
