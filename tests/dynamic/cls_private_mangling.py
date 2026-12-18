class _Box:
    __tag = "box"

    def __init__(self, __val):
        self.__val = __val

    def __double(self, __k=2):
        return self.__val * __k

    def compute(self):
        return (self.__tag, self.__val, self.__double(), self.__double(_Box__k=3))

    def kw_unmangled(self, fn):
        return fn(__k=7)

    def fmt(self):
        return f"{self.__tag}:{self.__val}"


class _SubBox(_Box):
    def __init__(self, a, b):
        super().__init__(a)
        self.__val = b

    def both(self):
        return (self._Box__val, self.__val, self.compute())


class _Outer:
    __x = 10

    class __Inner:
        __y = 20

        def get(self):
            return self.__y

    def info(self):
        return (self.__x, self.__Inner.__name__, self.__Inner().get())


class ___:
    __raw = 99


class _Slotted:
    __slots__ = ("__secret", "pub")

    def __init__(self, s, p):
        self.__secret = s
        self.pub = p

    def read(self):
        return (self.__secret, self.pub)


class _SlottedSub(_Slotted):
    __slots__ = ("__secret",)

    def __init__(self, s1, s2, p):
        super().__init__(s1, p)
        self.__secret = s2

    def read_both(self):
        return (self.read(), self.__secret, self._Slotted__secret, self._SlottedSub__secret)


class _Matcher:
    def __init__(self, v):
        self.__v = v

    def run(self, pair):
        match pair:
            case (__a, __b):
                return __a + __b + self.__v
        return -1


b = _Box(5)
print("box:", b.compute(), b._Box__val, b.kw_unmangled(lambda **kw: kw), b.fmt())

sb = _SubBox(4, 9)
print("sub:", sb.both())

o = _Outer()
print("outer:", o.info(), hasattr(_Outer, "_Outer__Inner"), hasattr(_Outer._Outer__Inner, "_Inner__y"))

u = ___()
print("all_under:", u.__raw, hasattr(___, "__raw"))

sl = _Slotted(11, 22)
print("slotted:", sl.read(), sl._Slotted__secret)
try:
    sl.nope = 1
    print("slotted err: missed")
except AttributeError:
    print("slotted err: AttributeError")

sls = _SlottedSub(1, 2, 3)
print("slotted_sub:", sls.read_both())

m = _Matcher(100)
print("matcher:", m.run((3, 4)))
