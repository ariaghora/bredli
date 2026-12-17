# TypeError: C.m() missing 1 required keyword-only argument: 'z'
class C:
    def m(self, x: int, *, z: int) -> int:
        return x


print(C().m(1, z=2))
print(C().m(1))
