class A:
    def __init__(self) -> None:
        self.x = 1


o = A()
n = '__cl' + 'ass__'
c = getattr(o, n)
print(1)
setattr(c, '__na' + 'me__', 'Z')
print(type(o).__name__)
