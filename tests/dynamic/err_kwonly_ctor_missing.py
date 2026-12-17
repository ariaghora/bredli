# TypeError: C.__init__() missing 1 required keyword-only argument: 'z'
class C:
    def __init__(self, *, z: int) -> None:
        self.z = z


print(C(z=1).z)
print(C().z)
