# methods calling other methods of the same instance
class Calc:
    def __init__(self) -> None:
        self.value = 0

    def add(self, n: int) -> None:
        self.value = self.value + n

    def double(self) -> None:
        self.add(self.value)

    def add_twice(self, n: int) -> None:
        self.add(n)
        self.add(n)

    def result(self) -> int:
        return self.value

    def run(self) -> int:
        self.add(3)
        self.double()
        self.add_twice(2)
        return self.result()


c = Calc()
print(c.run())
print(c.run())
print(c.value)
