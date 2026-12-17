# expect-error: depends on CPython's object caching
class Cell:
    def __init__(self, v):
        self.v = v


a = Cell(1000)
b = Cell(1000)
print(a.v is b.v)
