# A return against a -> T annotation.
# warning: 10: take is declared to return int (line 7), but str is returned here [-Wannotation]
class Box:
    def __init__(self, label: str) -> None:
        self.label = label

def take(n: int) -> int:
    if n > 0:
        return 1
    return b.label

b = Box("x")
print(take(5))
