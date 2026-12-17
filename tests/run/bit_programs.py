# bit tricks: popcount, power-of-two test, lowest set bit, gray code, xor checksum, parity
def popcount(n: int) -> int:
    c: int = 0
    while n > 0:
        c += n & 1
        n >>= 1
    return c


def is_pow2(n: int) -> bool:
    return n > 0 and n & n - 1 == 0


def lowbit(n: int) -> int:
    return n & -n


def gray(n: int) -> int:
    return n ^ n >> 1


def parity(n: int) -> int:
    p: int = 0
    while n:
        p ^= 1
        n &= n - 1
    return p


total: int = 0
for i in range(1, 201):
    total += popcount(i)
print(total)
count: int = 0
for i in range(-5, 1100):
    if is_pow2(i):
        count += 1
print(count, is_pow2(0), is_pow2(1), is_pow2(1024), is_pow2(1023), is_pow2(-8))
for i in range(1, 17):
    print(i, lowbit(i), lowbit(-i), gray(i), parity(i))
chk: int = 0
for i in range(1, 1001):
    chk ^= i * 2654435761 & 0xFFFFFFFF
    chk = (chk << 5 | chk >> 27) & 0xFFFFFFFF
print(chk)
print(popcount(9223372036854775807), popcount(4611686018427387904), parity(9223372036854775807))
