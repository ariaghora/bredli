# item 7 (run-time changes of classes and names): delete reassign
class Item:
    def __init__(self) -> None:
        self.a = 1
        self.b = 'two'


it = Item()
print(hasattr(it, 'b'))
del it.b
print(hasattr(it, 'b'))
it.b = 'again'
print(hasattr(it, 'b'), it.b)
del it.a
print(hasattr(it, 'a'))
it.a = 10
print(it.a + 1)
del it.a
del it.b
print(hasattr(it, 'a'), hasattr(it, 'b'))
