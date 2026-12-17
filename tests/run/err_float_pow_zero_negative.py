# 0.0 ** negative exponent raises ZeroDivisionError (exit 1) after earlier output
def p(x: float) -> float:
    return x ** -1


print(p(2.0))
print(p(-4.0))
print('before')
print(p(0.0))
print('not reached')
