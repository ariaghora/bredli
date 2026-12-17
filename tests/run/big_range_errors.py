# the errors range() with ints beyond int64 raises, as python3 does
z: int = 0
try:
    for i in range(2 ** 70, 2 ** 71, z):
        pass
except ValueError as e:
    print('ValueError', e)
try:
    print(list(range(2 ** 70, 2 ** 71, z)))
except ValueError as e:
    print('ValueError', e)
try:
    print(list(range(2 ** 64)))
except OverflowError as e:
    print('OverflowError', e)
try:
    print(list(range(-2 ** 63, 2 ** 63 - 1)))
except OverflowError as e:
    print('OverflowError', e)
try:
    print(list(range(2 ** 63)))
except OverflowError as e:
    print('OverflowError', e)
