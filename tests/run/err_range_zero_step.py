# range() with a step of 0 raises ValueError, exit 1 (output before it kept)
def count(lo: int, hi: int, step: int) -> int:
    total: int = 0
    for i in range(lo, hi, step):
        total += i
    return total


print('start')
print(count(0, 10, 3), count(10, 0, -3), count(5, 5, 1))
print('zero step next')
print(count(0, 10, 0))
print('never printed')
