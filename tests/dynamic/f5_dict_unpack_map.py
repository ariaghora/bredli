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


print({**Doubler()})
print({**Gen(), 'c': 1, **{'a': 0}})
print({'a': 0, **Doubler(), **Gen()})


class NoKeys:
    def __getitem__(self, k):
        return k


class BadKeys:
    def keys(self):
        return 5


class Missing:
    def keys(self):
        return ['nope']

    def __getitem__(self, k):
        raise KeyError(k)


for make in (lambda: 3, lambda: [1], lambda: 'ab', lambda: None, lambda: (1, 2), lambda: 2.5, lambda: True, NoKeys, BadKeys, Missing):
    try:
        print({**make()})
    except TypeError as e:
        print('TypeError', e)
    except KeyError as e:
        print('KeyError', e)
