# digit sum, reverse, palindromes, binary and hex-like strings by concatenation
def digit_sum(n: int) -> int:
    n = abs(n)
    s: int = 0
    while n > 0:
        s += n % 10
        n //= 10
    return s


def reverse(n: int) -> int:
    r: int = 0
    while n > 0:
        r = r * 10 + n % 10
        n //= 10
    return r


def is_palindrome(n: int) -> bool:
    return n >= 0 and n == reverse(n)


def to_binary(n: int) -> str:
    if n == 0:
        return '0'
    s: str = ''
    while n > 0:
        s = str(n % 2) + s
        n //= 2
    return s


def count_digits(n: int) -> int:
    return len(str(abs(n)))


print(digit_sum(0), digit_sum(12345), digit_sum(-987), digit_sum(9223372036854775807))
print(reverse(1234), reverse(1200), reverse(0), reverse(7))
c: int = 0
last: int = 0
for n in range(1, 5000):
    if is_palindrome(n):
        c += 1
        last = n
print('palindromes below 5000:', c, 'last', last)
for n in range(0, 20, 3):
    print(n, to_binary(n))
print(to_binary(1023), to_binary(1024), len(to_binary(9223372036854775807)))
print(count_digits(0), count_digits(-12345), count_digits(10 ** 18))
print(to_binary(255) == '11111111', to_binary(8) < to_binary(7))
