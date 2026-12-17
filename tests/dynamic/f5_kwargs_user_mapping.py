class Doubler:
    def keys(self):
        return ['a', 'b']

    def __getitem__(self, k):
        return k * 2


class Gen:
    def keys(self):
        return iter(['b', 'a'])

    def __getitem__(self, k):
        return k.upper()


class NoKeys:
    def __getitem__(self, k):
        return k


class BadKeys:
    def keys(self):
        return 5


class IntKeys:
    def keys(self):
        return [1, 2]

    def __getitem__(self, k):
        return k


def f(**kw):
    return kw


def g(a, b, c=0):
    return (a, b, c)


print(f(**Doubler()))
print(f(**Gen(), z=1))
print(g(**Doubler()), g(1, **{'b': 2}), g(**Gen(), c=5))
for make in (lambda: 3, lambda: 'ab', lambda: None, NoKeys, BadKeys, IntKeys, lambda: [1], lambda: 2.5):
    try:
        print(f(**make()))
    except TypeError as e:
        print('TypeError', e)
try:
    g(**Doubler(), a=3)
except TypeError as e:
    print(e)
try:
    f(**Gen(), **Doubler())
except TypeError as e:
    print(e)
