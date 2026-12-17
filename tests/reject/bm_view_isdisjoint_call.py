# expect-error: method 'isdisjoint' of a builtin type is not supported
class K:
    def isdisjoint(self, other: int) -> bool:
        return True


d = {'a': 1}
vs = [K(), d.keys()]
print(vs[1].isdisjoint([1]))
