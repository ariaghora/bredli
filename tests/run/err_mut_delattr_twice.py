# item 7 (run-time changes of classes and names): delattr twice (error exit)
class Rec:
    def __init__(self) -> None:
        self.x = 1


r = Rec()
delattr(r, 'x')
print(hasattr(r, 'x'))
delattr(r, 'x')
print('unreachable')
