# Integer + - * with mixed signs, zero, separators and precedence
def add(a: int, b: int) -> int:
    return a + b


def sub(a: int, b: int) -> int:
    return a - b


def mul(a: int, b: int) -> int:
    return a * b


print(add(2, 3), add(-2, 3), add(2, -3), add(-2, -3), add(0, 0))
print(sub(2, 3), sub(-2, 3), sub(2, -3), sub(-2, -3), sub(5, 5))
print(mul(6, 7), mul(-6, 7), mul(6, -7), mul(-6, -7), mul(0, -9), mul(-9, 0))
print(1_000_000 * 1_000_000, 0xFF + 0o17 + 0b101, 1_0 + 0x_ff)
print(2 + 3 * 4 - 5, (2 + 3) * (4 - 5), 10 - 2 - 3, -2 * -3)
print(2 - -3, 2 + -3, - -4, -(-4), +(-4))
total: int = 0
for i in range(1, 101):
    total += i * i - i
print(total)
print(mul(add(1, 2), sub(10, 4)))
