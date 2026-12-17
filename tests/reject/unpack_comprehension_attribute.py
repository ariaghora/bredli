# expect-error: comprehension targets must be plain names
class C:
    def __init__(self) -> None:
        self.x = 0


c = C()
print([1 for c.x, y in [(1, 2)]])
