# TypeError: C.__init__() got an unexpected keyword argument 'z'
class C:
    def __init__(self, x: int) -> None:
        self.x = x


print("before")
print(C(1, z=2).x)
