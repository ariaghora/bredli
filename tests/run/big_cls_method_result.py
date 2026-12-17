# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
class Sq:
    def __init__(self, v: int) -> None:
        self.v = v

    def square(self) -> int:
        return self.v * self.v


s = Sq(3037000499)
print(s.v)
print(s.square())
s.v = s.v + 1
print(s.square())
