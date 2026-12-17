# modular exponentiation with moduli below 2**31 so every product fits in 64 bits
def modpow(base: int, exp: int, mod: int) -> int:
    result: int = 1
    base = base % mod
    while exp > 0:
        if exp % 2 == 1:
            result = result * base % mod
        base = base * base % mod
        exp //= 2
    return result


def modpow_slow(base: int, exp: int, mod: int) -> int:
    r: int = 1
    for i in range(exp):
        r = r * base % mod
    return r


P: int = 2147483647
print(modpow(2, 10, 1000), modpow(3, 0, 7), modpow(0, 5, 7), modpow(5, 3, 1))
print(modpow(2, 30, P), modpow(2, 31, P), modpow(7, 1000, 1000003))
print(modpow(123456789, 987654321, P))
print(modpow(2, P - 1, P), modpow(3, P - 1, P), modpow(12345, P - 1, P))
ok: bool = True
for b in range(2, 40):
    for e in range(0, 30, 7):
        if modpow(b, e, 1009) != modpow_slow(b, e, 1009):
            ok = False
print('fast equals slow:', ok)
fermat: int = 0
for a in range(2, 200):
    if modpow(a, 1008, 1009) == 1:
        fermat += 1
print('fermat witnesses for 1009:', fermat)
print(modpow(-3, 5, 7), modpow(-3, 4, 7), -3 ** 5 % 7)
print(modpow(2, 1000000, 2147483629))
