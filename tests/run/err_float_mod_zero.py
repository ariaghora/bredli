# Float % 0.0 raises ZeroDivisionError, exit 1
def fmod(a: float, b: float) -> float:
    return a % b


print('start')
print(fmod(7.5, 2.0), fmod(-7.5, 2.0), fmod(7.5, -2.0))
print('failing next')
print(fmod(1.0, 0.0))
print('never printed')
