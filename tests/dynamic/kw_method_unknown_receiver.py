class A:
    def m(self, x):
        return x


class B:
    def m(self, x):
        return x * 2


objs = [A(), B()]
print(objs[0].m(x=1))
print(objs[1].m(x=1))
