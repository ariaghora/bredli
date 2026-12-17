# instances compare by identity, are truthy, hash by identity and can be dict keys
class Thing:
    def __init__(self, n):
        self.n = n


a = Thing(1)
b = Thing(1)
c = a
print(a == b, a == c, a != b, a != c)
print(a == 1, a != None)
print(a is None, a is not None)
print(bool(a), not a)
d = {a: "first", b: "second"}
print(len(d), d[a], d[b], d[c])
items = [a, b]
print(a in items, c in items, Thing(1) in items)
if a:
    print("truthy")
print(a == a, [a] == [a], [a] == [b])
