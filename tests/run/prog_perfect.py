# perfect numbers below 10000, plus abundant and deficient counts
def divisor_sum(n: int) -> int:
    if n < 2:
        return 0
    s: int = 1
    d: int = 2
    while d * d <= n:
        if n % d == 0:
            s += d
            if d * d != n:
                s += n // d
        d += 1
    return s


def is_perfect(n: int) -> bool:
    return n > 1 and divisor_sum(n) == n


for n in range(1, 10000):
    if is_perfect(n):
        print('perfect', n, divisor_sum(n))
abundant: int = 0
deficient: int = 0
perfect: int = 0
for n in range(2, 2000):
    s: int = divisor_sum(n)
    if s > n:
        abundant += 1
    elif s < n:
        deficient += 1
    else:
        perfect += 1
print('below 2000: abundant', abundant, 'deficient', deficient, 'perfect', perfect)
print(divisor_sum(12), divisor_sum(28), divisor_sum(97), divisor_sum(36), divisor_sum(1))
first_abundant: int = 0
n = 1
while first_abundant == 0:
    n += 1
    if divisor_sum(n) > n:
        first_abundant = n
print('first abundant', first_abundant)
ami: int = 0
for a in range(2, 1500):
    b: int = divisor_sum(a)
    if b > a and divisor_sum(b) == a:
        ami = a
        print('amicable', a, b)
print(ami)
