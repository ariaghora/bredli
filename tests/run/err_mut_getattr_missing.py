# item 7 (run-time changes of classes and names): getattr missing (error exit)
class Rec:
    def __init__(self) -> None:
        self.a = 1


r = Rec()
print(getattr(r, 'a'))
print('before')
print(getattr(r, 'nope'))
print('after')
