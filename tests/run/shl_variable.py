# << with a variable shift count, over every count in range
def shl(a: int, n: int) -> int:
    return a << n


for n in range(0, 63):
    print(n, shl(1, n))
for n in range(0, 64):
    print(n, shl(-1, n))


def show_zero(n: int) -> None:
    print(n, shl(0, n))


show_zero(0)
show_zero(1)
show_zero(63)
show_zero(64)
show_zero(65)
show_zero(100)
show_zero(1000)
print(shl(3, 61), shl(-3, 61), shl(7, 60), shl(-8, 60))
print(shl(2, 61), shl(-2, 62), shl(4, 60), shl(-4, 61))
total: int = 0
for n in range(0, 20):
    total += shl(n, n)
print(total)
k: int = 5
print(1 << k, k << k, -k << k, (k << k) << k)
