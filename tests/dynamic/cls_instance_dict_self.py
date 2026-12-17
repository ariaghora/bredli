class Cfg:
    def __init__(self):
        self.__dict__.update({'a': 1, 'b': 2})

    def show(self):
        return sorted(self.__dict__.items())


c = Cfg()
print(c.show(), c.a)
n = "__dict__"
print(getattr(c, n))
for k in ["a", "b", "zz"]:
    print(k, hasattr(c, k))
c.a = 10
print(c.__dict__['a'], getattr(c, 'b'))
