# sum over a generator expression starts with the ints so far as the left operand: 3 + V(3) calls V.__radd__(3), not 0 + V(3)
class V:
    def __init__(self, n):
        self.n = n

    def __add__(self, other):
        return V(self.n + (other.n if isinstance(other, V) else other))

    def __radd__(self, other):
        return V(other + self.n)


print(sum([1, 2, V(3), V(4), 5]).n)
print(sum(x for x in [1, 2, V(3), V(4), 5]).n)
print(sum(V(x) for x in [1, 2]).n)
