# An annotated parameter receiving an argument of another type (in a branch that does not run).
# warning: 12: parameter 'n' of take is int (line 7), but str is passed here [-Wannotation]
class Box:
    def __init__(self, label: str) -> None:
        self.label = label

def take(n: int) -> None:
    print(n)

b = Box("x")
if False:
    take(b.label)
print(b.label)
