# Int % by zero prints earlier output then ZeroDivisionError, exit 1
def rem(a: int, b: int) -> int:
    return a % b


print('start')
print(rem(10, 3), rem(-10, 3), rem(10, -3))
print('before failure', end='')
print(' still before')
print(rem(5, 0))
print('never printed')
