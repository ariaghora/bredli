# gcd and lcm by Euclid, with negative inputs and a reduced fraction printer
def gcd(a: int, b: int) -> int:
    a = abs(a)
    b = abs(b)
    while b != 0:
        t: int = b
        b = a % b
        a = t
    return a


def lcm(a: int, b: int) -> int:
    if a == 0 or b == 0:
        return 0
    return abs(a // gcd(a, b) * b)


def fraction(n: int, d: int) -> str:
    g: int = gcd(n, d)
    if d < 0:
        g = -g
    return str(n // g) + '/' + str(d // g)


print(gcd(12, 18), gcd(18, 12), gcd(7, 13), gcd(0, 9), gcd(9, 0), gcd(0, 0))
print(gcd(-12, 18), gcd(12, -18), gcd(-12, -18))
print(lcm(4, 6), lcm(21, 6), lcm(7, 13), lcm(0, 5), lcm(-4, 6))
print(gcd(1071, 462), gcd(2 ** 40, 2 ** 20 * 3))
print(fraction(6, 8), fraction(10, 5), fraction(-3, 9), fraction(3, -9), fraction(7, 13))
total: int = 0
for a in range(1, 40):
    for b in range(1, 40):
        if gcd(a, b) == 1:
            total += 1
print('coprime pairs below 40:', total)
acc: int = 1
for n in range(1, 21):
    acc = lcm(acc, n)
print('lcm(1..20) =', acc)
print(gcd(acc, 1001), acc % 19, acc // 20)
