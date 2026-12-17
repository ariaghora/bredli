# TypeError: C.m() takes 2 positional arguments but 3 were given
class C:
    def m(self, a: int) -> int:
        return a


print(C().m(1))
print(C().m(1, 2))
