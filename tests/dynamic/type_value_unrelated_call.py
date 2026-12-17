def add3(a, b, c):
    return a + b + c


class A:
    pass


k = type(A)
fs = [add3, add3]
print(fs[0](1, 2, 3), k.__name__)
fs.append(k)
print(fs[2]("B", (), {}).__name__)
