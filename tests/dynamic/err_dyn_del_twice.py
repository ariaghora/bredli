class A:
    def __init__(self) -> None:
        self.a = 1

x = A()
del x.a
print('once')
del x.a
print('twice')
