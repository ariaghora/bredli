# Float / 0.0 raises ZeroDivisionError (not inf), exit 1
def fdiv(a: float, b: float) -> float:
    return a / b


print('start')
print(fdiv(1.0, 4.0), fdiv(-1.0, 4.0), fdiv(0.0, -4.0))
print('float division by zero next')
print(fdiv(1.0, 0.0))
print('never printed')
