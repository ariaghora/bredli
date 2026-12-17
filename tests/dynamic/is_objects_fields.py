# `a is b` between instance fields, class attributes and values read through methods, where the fields only ever hold instances or None
class Node:
    def __init__(self, v, nxt):
        self.v = v
        self.next = nxt
        self.tag = None


class Box:
    pass


class Holder:
    shared = Box()

    def __init__(self):
        self.a = Box()
        self.b = self.a
        self.c = Box()

    def get(self):
        return self.c


b1 = Box()
b2 = Box()
n1 = Node(1, b1)
n2 = Node(2, b1)
n3 = Node(3, b2)
print(n1.next is n2.next, n1.next is n3.next, n1.next is b1, n3.next is b1)
n1.tag = n2
setattr(n3, "tag", n1)
print(n1.tag is n2, n3.tag is n1, n2.tag is None, n1.tag is not n3.tag)
h = Holder()
g = Holder()
print(h.a is h.b, h.a is h.c, h.a is g.a, Holder.shared is h.shared, h.shared is g.shared, h.get() is h.c, h.get() is g.get())
chain = Node(0, Node(1, Node(2, None)))
cur = chain
count = 0
while cur is not None:
    count += 1
    cur = cur.next
print(count, chain.next is chain.next, chain.next.next is chain.next)
