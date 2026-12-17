# recursive functions: factorial, fibonacci, gcd, power, digit sum
def fact(n: int) -> int:
    if n <= 1:
        return 1
    return n * fact(n - 1)


def fib(n: int) -> int:
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)


def gcd(a: int, b: int) -> int:
    if b == 0:
        return a
    return gcd(b, a % b)


def power(base: int, exp: int) -> int:
    if exp == 0:
        return 1
    if exp % 2 == 0:
        h: int = power(base, exp // 2)
        return h * h
    return base * power(base, exp - 1)


def digit_sum(n: int) -> int:
    if n < 10:
        return n
    return n % 10 + digit_sum(n // 10)


def repeat(s: str, n: int) -> str:
    if n <= 0:
        return ''
    return s + repeat(s, n - 1)


for i in range(0, 21, 4):
    print(i, fact(i))
print(fib(0), fib(1), fib(10), fib(20))
print(gcd(48, 18), gcd(17, 5), gcd(0, 5), gcd(100, 100))
print(power(2, 30), power(3, 20), power(-2, 11), power(7, 0))
print(digit_sum(0), digit_sum(12345), digit_sum(999999999))
print(repeat('ab', 4), repeat('x', 0), len(repeat('abc', 100)))
