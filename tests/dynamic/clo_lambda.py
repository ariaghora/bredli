def make(n):
    return lambda x: x + n


def lam_default():
    f = lambda x, k=[]: k.append(x) or k
    return f(1), f(2)


print(make(1)(2))
print(lam_default())
fs = [make(i) for i in range(3)]
print([f(10) for f in fs])
print(make(1).__name__)
