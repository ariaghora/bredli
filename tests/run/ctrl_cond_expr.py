# conditional expressions, nested, chained and in arguments
def grade(n: int) -> str:
    return 'A' if n >= 90 else ('B' if n >= 80 else ('C' if n >= 70 else 'F'))


def pick(a: int, b: int, c: int) -> int:
    return a if a > b and a > c else (b if b > c else c)


print(grade(95), grade(85), grade(75), grade(10), grade(90), grade(89))
print(pick(1, 2, 3), pick(3, 2, 1), pick(2, 3, 1), pick(2, 2, 2))
x: int = 7
print('odd' if x % 2 else 'even')
print(1 if x > 5 else 2 if x > 3 else 3)
print(1 if x > 50 else 2 if x > 30 else 3)
y: float = 1.5 if x > 0 else -1.5
print(y)
z: str = 'pos' if x > 0 else 'neg'
print(z + '!' if x else '?')
print((x if x > 0 else -x) + 1)
print(-x if x > 0 else x)
print(x if x < 0 else 0 if x == 0 else 1)
b: bool = True if x == 7 else False
print(b)
print('big' if x > 5 else 'small', 'yes' if not b else 'no', sep=' / ')
print((1 if b else 2) + (10 if not b else 20))
