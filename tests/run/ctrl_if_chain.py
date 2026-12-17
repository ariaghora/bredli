# if/elif/else chains with several branches and boundary values
def classify(n: int) -> str:
    if n < 0:
        return 'negative'
    elif n == 0:
        return 'zero'
    elif n < 10:
        return 'small'
    elif n < 100:
        return 'medium'
    else:
        return 'large'


def sign(n: int) -> int:
    if n > 0:
        return 1
    elif n < 0:
        return -1
    return 0


for v in range(-2, 3):
    print(v, classify(v), sign(v))
print(classify(9), classify(10), classify(99), classify(100))
print(classify(-9223372036854775807 - 1), classify(9223372036854775807))
x: int = 5
if x > 3:
    print('gt3')
if x > 4:
    print('gt4')
elif x > 2:
    print('never')
else:
    print('never')
if x > 10:
    print('no')
elif x > 6:
    print('no')
else:
    print('else')
if x == 5:
    if x > 4:
        print('nested yes')
    else:
        print('nested no')
