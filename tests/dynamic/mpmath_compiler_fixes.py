import math
import sys

print("sinh:", round(math.sinh(0.5), 12))
print("cosh:", round(math.cosh(0.5), 12))
print("tanh:", round(math.tanh(0.5), 12))
print("frexp:", math.frexp(12.0), math.frexp(0.0), math.frexp(-3.5))
print("ldexp:", math.ldexp(0.75, 4), math.ldexp(-0.5, 3), math.ldexp(0.0, 100))

try:
    _ = math.ldexp(1.0, 2000)
except OverflowError as e:
    print("ldexp-ovf:", e)

rows = [(1, 2, 3), (4, 5, 6)]
print("zip-star:", list(zip(*rows)))
print("zip-strict:", list(zip(*rows, strict=True)))
try:
    _ = list(zip(*[(1, 2), (3,)], strict=True))
except ValueError as e:
    print("zip-strict-err:", e)

print("hash-info:", sys.hash_info.width, sys.hash_info.modulus, sys.hash_info.inf, sys.hash_info.imag)
print("float-info:", sys.float_info.radix, sys.float_info.mant_dig, sys.float_info.dig, sys.float_info.max_exp)
print("flags:", sys.flags.debug, sys.flags.optimize, bool(sys.flags.context_aware_warnings))


class NoDoc:
    pass


print("nodoc:", NoDoc.__doc__)


class VarArgsMethod:
    def grab(*args):
        return len(args), args[1:]


vm = VarArgsMethod()
print("varargs-method:", vm.grab("a", "b"))


class RedefMethod:
    def f(self) -> int:
        return 1

    old_f = f

    def f(self) -> int:
        return 2


rm = RedefMethod()
print("redef-method:", rm.old_f(), rm.f())


def ann_type(cls: type[Exception] | None = None) -> str:
    return "none" if cls is None else cls.__name__


print("ann-type:", ann_type(None), ann_type(ValueError))


class DynRecv:
    def greet(self, name: str, suffix: str = "!") -> str:
        return name + suffix


box: list[object] = [DynRecv()]
print("dyn-kw:", box[0].greet("canopy", suffix="?"))
