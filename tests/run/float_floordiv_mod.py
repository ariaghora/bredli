# Float // and % with all sign combinations, zero numerators and exact division
def fd(a: float, b: float) -> float:
    return a // b


def fm(a: float, b: float) -> float:
    return a % b


print(fd(7.5, 2.0), fd(-7.5, 2.0), fd(7.5, -2.0), fd(-7.5, -2.0))
print(fm(7.5, 2.0), fm(-7.5, 2.0), fm(7.5, -2.0), fm(-7.5, -2.0))
print(fd(6.0, 3.0), fd(-6.0, 3.0), fd(6.0, -3.0), fd(-6.0, -3.0))
print(fm(6.0, 3.0), fm(-6.0, 3.0), fm(6.0, -3.0), fm(-6.0, -3.0))
print(fd(1.0, 3.0), fd(-1.0, 3.0), fd(0.5, 2.0), fd(-0.5, 2.0))
print(fm(1.0, 3.0), fm(-1.0, 3.0), fm(0.5, 2.0), fm(-0.5, 2.0))
print(fd(0.0, 5.0), fm(0.0, 5.0))
print(fd(1e15, 7.0), fm(1e15, 7.0), fd(-1e15, 7.0), fm(-1e15, 7.0))
print(fd(5.5, 0.5), fm(5.5, 0.5), fd(-5.5, 0.5), fm(-5.5, 0.5))
print(fd(1.0, 0.1), fm(1.0, 0.1), fm(0.3, 0.1), fd(0.3, 0.1))
print(7 // 2.0, 7.0 // 2, -7 % 2.5, 7 % -2.5)
print(fd(2.0, 1e300), fd(-2.0, 1e300), fm(2.0, 1e300), fm(-2.0, 1e300))
x: float = 17.5
x //= 4.0
print(x)
x = 17.5
x %= 4.0
print(x)
