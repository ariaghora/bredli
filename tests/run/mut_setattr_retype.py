# item 7 (run-time changes of classes and names): setattr retype
class Cell:
    def __init__(self) -> None:
        self.value = 1


c = Cell()
for v in [2, 'text', 2.5, [1, 2], None, True]:
    setattr(c, 'value', v)
    print(repr(c.value), type(c.value).__name__)
