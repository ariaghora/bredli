import sys


def outer(base):
    extra = {'e': 1}

    def inner(more):
        return {**base, **extra, **more}

    return inner


print(outer({'a': 0})({'z': 26}))
squares = {k: k * k for k in range(3)}
print({**squares, **{k: -k for k in range(2)}})
print([{**{'i': i}, 'j': i * 2} for i in range(3)])
lam = lambda d: {**d, 'new': 1}
print(lam({'old': 0}))
x = {**{'n': 1}} if len(sys.argv) > 5 else {**{'n': 2}}
print(x)
print({**(lambda: {'l': 1})()})
print(len({**{str(i): i for i in range(50)}, **{str(i): i for i in range(25, 75)}}))
