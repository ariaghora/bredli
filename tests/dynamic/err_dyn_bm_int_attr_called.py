# int.real is not callable: TypeError
class K:
    def __init__(self) -> None:
        self.real = 1


vs = [K(), 5]
print(vs[1].real)
print(vs[1].real())
