# primes below 2000 by trial division without lists: count, last few, twin primes
def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d: int = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True


def count_primes(limit: int) -> int:
    c: int = 0
    for n in range(limit):
        if is_prime(n):
            c += 1
    return c


def twin_primes(limit: int) -> int:
    c: int = 0
    for n in range(2, limit - 2):
        if is_prime(n) and is_prime(n + 2):
            c += 1
    return c


LIMIT: int = 2000
print('count below', LIMIT, '=', count_primes(LIMIT))
print('count below 100 =', count_primes(100))
last1: int = 0
last2: int = 0
last3: int = 0
for n in range(LIMIT):
    if is_prime(n):
        last3 = last2
        last2 = last1
        last1 = n
print('last three:', last3, last2, last1)
print('twin pairs below', LIMIT, '=', twin_primes(LIMIT))
line: str = ''
for n in range(60):
    if is_prime(n):
        line += str(n) + ' '
print(line)
small: int = 0
for n in range(-5, 3):
    if is_prime(n):
        small += 1
print('primes in [-5, 3):', small)
big: int = 1000003
print(big, is_prime(big), is_prime(big + 2), is_prime(1000000007))
