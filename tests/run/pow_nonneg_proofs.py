# int ** int with an exponent that is provably non-negative: len(), abs(), range variables, sums and products
def p(n: int) -> int:
    r: int = 2 ** abs(n)
    return r


s: str = 'abcde'
print(2 ** len(s), 3 ** len('xy') + 1, p(-5), p(0))
for i in range(5):
    print(i, 3 ** i, 2 ** (i + 1), 2 ** (i * 2), 10 ** (i // 2), 7 ** (i % 3))
