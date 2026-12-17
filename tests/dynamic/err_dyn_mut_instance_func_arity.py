class Box:
    pass


b = Box()
b.f = lambda x: x + 1
print(b.f(1))
print(b.f())
