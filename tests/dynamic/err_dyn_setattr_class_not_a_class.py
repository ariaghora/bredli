# assigning __class__ (name built at run time) needs a class: TypeError like CPython
class A:
    def __init__(self) -> None:
        self.x = 1

o = A()
n = '__cl' + 'ass__'
print(o.x)
setattr(o, n, 5)
print('unreachable')
