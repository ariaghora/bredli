# type(x) of a value and `.__class__` are fine in a program without a three-argument call of a value
class A:
    pass


xs = [A, 1, A()]
for x in xs:
    print(type(x).__name__)
k = xs[2].__class__
print(k.__name__)
print(k is A)
