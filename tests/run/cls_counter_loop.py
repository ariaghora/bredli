# classes used in loops: accumulating through methods, state across calls
class Acc:
    def __init__(self) -> None:
        self.total = 0
        self.count = 0
        self.best = -1

    def feed(self, x: int) -> None:
        self.total += x
        self.count += 1
        if x > self.best:
            self.best = x

    def mean(self) -> float:
        return self.total / self.count


acc = Acc()
for i in range(1, 8):
    acc.feed(i * i % 11)
print(acc.total, acc.count, acc.best)
print(acc.mean())
other = Acc()
for ch in "hello":
    other.feed(ord(ch) % 7)
print(other.total, other.count, other.best, other.mean())
