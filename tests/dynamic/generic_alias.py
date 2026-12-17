# types.GenericAlias: list[int] and friends, class_getitem, a Python subclass of GenericAlias
GenericAlias = type(list[int])
print(GenericAlias)
x = list[int]
print(x)
print(dict[str, int])
print(tuple[int, ...])
print(list[int] == list[int], list[int] == list[str])
print(x.__origin__, x.__args__)
print(type(x) is GenericAlias)
print(hash(x) == hash(list[int]))
print(x([1, 2]))
print(list[list[int]])
print(dict[str, list[int]])
print(type[int], set[str], frozenset[int])


class Box:
    __class_getitem__ = classmethod(GenericAlias)


print(Box[int])
print(Box[int].__origin__ is Box)


class Sub(GenericAlias):
    __slots__ = ()

    def __new__(cls, origin, args):
        if isinstance(args, tuple):
            args = (*args, 0)
        return super().__new__(cls, origin, args)

    def __repr__(self):
        return "Sub:" + str(len(self.__args__))


s = Sub(list, (int, str))
print(s)
print(s.__origin__, s.__args__)
print(isinstance(s, GenericAlias))

try:
    int[str]
except TypeError as e:
    print(e)
try:
    x[int]
except TypeError as e:
    print(e)
