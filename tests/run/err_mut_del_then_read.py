# item 7 (run-time changes of classes and names): del then read (error exit)
class Item:
    def __init__(self) -> None:
        self.a = 1
        self.b = 2


it = Item()
print(it.a, it.b)
del it.b
print(it.a)
print(it.b)
