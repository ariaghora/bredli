# True division by zero: int/int then float/float, exit 1 at the first failure
def idiv(a: int, b: int) -> float:
    return a / b


def fdiv(a: float, b: float) -> float:
    return a / b


print('start')
print(idiv(1, 2), fdiv(1.0, 4.0), idiv(-3, 2), fdiv(0.0, 5.0))
print('int division by zero next')
print(idiv(0, 0))
print(fdiv(1.0, 0.0))
