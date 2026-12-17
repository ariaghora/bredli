# Float // 0.0 raises ZeroDivisionError, exit 1
def ffd(a: float, b: float) -> float:
    return a // b


print('start')
print(ffd(7.5, 2.0), ffd(-7.5, 2.0), ffd(7.5, -2.0))
print('failing next')
print(ffd(1.0, 0.0))
print('never printed')
