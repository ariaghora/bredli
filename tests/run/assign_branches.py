# variables initialised before being assigned in branches and loops
def label(n: int) -> str:
    result: str = 'unset'
    if n < 0:
        result = 'neg'
    elif n == 0:
        result = 'zero'
    elif n < 10:
        result = 'small'
    return result


def smallest_square_above(limit: int) -> int:
    found: int = -1
    i: int = 0
    while True:
        if i * i > limit:
            found = i * i
            break
        i += 1
    return found


def last_even(n: int) -> int:
    best: int = -1
    for i in range(n):
        if i % 2 == 0:
            best = i
    return best


for v in range(-1, 12, 4):
    print(v, label(v))
print(smallest_square_above(50), smallest_square_above(0))
print(last_even(0), last_even(1), last_even(10))
flag: bool = False
name: str = ''
if flag:
    name = 'yes'
else:
    name = 'no'
print(name)
score: float = 0.0
for i in range(4):
    if i % 2:
        score += 1.5
    else:
        score -= 0.25
print(score)
msg: str = ''
for i in range(3):
    if i == 1:
        continue
    msg += str(i)
print(msg)
