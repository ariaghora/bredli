# Test runtime-class __hash__/__eq__/__hash__=None, super().__hash__(), large __hash__ returns, and dict/set cross-type key parity.


class Meta(type):
    pass


class CustomInt(metaclass=Meta):
    __slots__ = ("p",)

    def __init__(self, p):
        self.p = p

    def __eq__(self, other):
        if isinstance(other, CustomInt):
            return self.p == other.p
        if isinstance(other, (int, float)):
            return self.p == other
        return NotImplemented

    def __hash__(self):
        return hash(self.p)


class CustomFloat(metaclass=Meta):
    def __init__(self, v):
        self.v = v

    def __eq__(self, other):
        if isinstance(other, CustomFloat):
            return self.v == other.v
        if isinstance(other, (int, float)):
            return self.v == other
        return NotImplemented

    def __hash__(self):
        return hash(self.v)


class EqOnly(metaclass=Meta):
    def __eq__(self, other):
        return True


class HashNone(metaclass=Meta):
    __hash__ = None


class SuperHash(metaclass=Meta):
    def __hash__(self):
        return super().__hash__()


class BigHash(metaclass=Meta):
    def __init__(self, h):
        self.h = h

    def __hash__(self):
        return self.h


ci2 = CustomInt(2)
ci2_b = CustomInt(2)
print("ci_hash:", hash(ci2) == hash(2), hash(ci2) == hash(ci2_b))
d = {2: "int-two", (2, "k"): "tuple-two", 0.5: "half"}
print("dict_ci:", d[ci2], d[(ci2_b, "k")], d[CustomFloat(0.5)])
d2 = {ci2: "ci-two"}
print("dict_rev:", d2[2], d2[2.0], d2[ci2_b])
s = {2, (2, "k"), 0.5}
print("set_in:", ci2 in s, (ci2_b, "k") in s, CustomFloat(0.5) in s)

for label, obj in [("eq_only", EqOnly()), ("hash_none", HashNone())]:
    try:
        hash(obj)
        print(label, "UNEXPECTED_OK")
    except TypeError:
        print(label, "TypeError")

sh = SuperHash()
print("super_hash_int:", isinstance(hash(sh), int), hash(sh) == hash(sh))

for v in [0, -1, (1 << 61) - 1, 1 << 61, 1 << 100]:
    print(f"bighash_{v}:", hash(BigHash(v)))
