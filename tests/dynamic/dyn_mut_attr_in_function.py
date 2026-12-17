class Thing:
    def __init__(self, n):
        self.n = n


def decorate(obj, tag):
    obj.tag = tag
    obj.n = obj.n + 1
    return obj


t = Thing(1)
u = decorate(Thing(10), 'ten')
print(hasattr(t, 'tag'), u.tag, u.n)
v = decorate(t, 5)
print(v.n == t.n, t.tag, t.n)
