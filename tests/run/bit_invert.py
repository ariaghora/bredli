# ~ on 0, -1, max, min and small values; double inversion
MAX: int = 9223372036854775807
MIN: int = -9223372036854775807 - 1


def inv(x: int) -> int:
    return ~x


print(~0, ~1, ~-1, ~-2, ~5, ~-5, ~100)
print(~MAX, ~MIN, ~(MIN + 1), ~(MAX - 1))
print(~~5, ~~-7, -~5, ~-5 + 1, ~5 + 1 == -5)
print(inv(0), inv(-1), inv(MAX), inv(MIN), inv(inv(123456789)))
x: int = 41
print(~x, ~x + x, -x - 1 == ~x, ~(x + 1), ~x + 1)
print(~x - ~x)
