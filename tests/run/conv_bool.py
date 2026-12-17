# bool() truthiness of ints, floats, strs and None
print(bool(0), bool(1), bool(-1), bool(100), bool(-100))
print(bool(0.0), bool(-0.0), bool(0.1), bool(-0.1), bool(1e-300), bool(5e-324))
print(bool(''), bool('a'), bool(' '), bool('0'), bool('False'), bool('\0'))
print(bool(None), bool(True), bool(False))
print(bool(9223372036854775807), bool(-9223372036854775807 - 1))
print(bool(float('inf')), bool(float('nan')))


def truth_int(n: int) -> bool:
    return bool(n)


def truth_str(s: str) -> bool:
    return bool(s)


def truth_float(x: float) -> bool:
    return bool(x)


print(truth_int(0), truth_int(3), truth_str(''), truth_str('x'), truth_float(0.0), truth_float(2.0))
print(bool(bool(0)), bool(bool(5)), bool(3) + bool(4), bool(0) == False, bool('') == bool(0))
print(int(bool(7)), str(bool(0)), float(bool('x')), bool(1 - 1), bool(0.5 - 0.5))
