# Int // by zero prints earlier output then ZeroDivisionError, exit 1
def fdiv(a: int, b: int) -> int:
    return a // b


print('start')
print(fdiv(10, 3), fdiv(-10, 3))
print('before failure')
print(fdiv(7, 0))
print('never printed')
