# F8: lambdas at module level that hold another lambda, and lambdas with defaults that are not constants in loops, while headers,
# conditions and lambda bodies.
adder = lambda x: lambda y: x + y
print(adder(1)(2), adder.__name__)

mul = lambda a, b=2: lambda c: a * b * c
print(mul(3)(4), mul(3, 5)(4))

f = lambda a: (lambda b, k=[]: b)
print(f(1)(2))


def counts():
    out = []
    for i in range(3):
        g = lambda x, k=[]: (k.append(x), len(k))[1]
        out.append((g(i), g(i)))
    return out


print(counts())

n = 0
while bool((lambda k=[]: k)) and n < 2:
    n += 1
print(n)

acc = []
for i in range(3):
    acc.append(lambda x, k=[i]: (x, k))
print([a(0) for a in acc])

lam = lambda a, *, key=[1]: (a, key)
print(lam(2), lam(2, key=3))

h = lambda x: lambda y=x: y
print(h(4)(), h(4)(9), h.__name__)
