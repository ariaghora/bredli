class P:
    def __init__(self, a, b):
        self.b = b
        self.a = a

    def total(self):
        return self.a + self.b


p = P(1, 2)
print(p.__dict__)
p.__dict__['c'] = 5
print(p.c, p.total(), list(p.__dict__))
p.z = 1
del p.a
print(p.__dict__)


class Q(P):
    pass


q = Q(3, 4)
q.__dict__.update({'extra': 1})
print(q.extra, q.__dict__, q.total())
for k, v in q.__dict__.items():
    print(k, v)
