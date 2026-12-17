# assigning a non-str __name__ to a class is a TypeError like CPython (the class comes from getattr(o, '__class__'))
class A:
    def __init__(self) -> None:
        self.x = 1

o = A()
n = '__cl' + 'ass__'
c = getattr(o, n)
print(1)
setattr(c, '__na' + 'me__', 5)
print('unreachable')
