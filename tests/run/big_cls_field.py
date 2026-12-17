# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
class Acc:
    def __init__(self, v: int) -> None:
        self.v = v

    def double(self) -> None:
        self.v = self.v * 2


a = Acc(2305843009213693952)
a.double()
print(a.v)
a.double()
print(a.v)
