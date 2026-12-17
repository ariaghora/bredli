# Big-integer errors: results past int64 that raise, and the exact error texts.
import math

A: int = 10 ** 400
Z: int = 0
BIG: int = 2 ** 70


def show(label: str, f: float) -> None:
    print(label, f)


try:
    print(float(A))
except OverflowError as e:
    print('OverflowError', e)
try:
    print(A / 3)
except OverflowError as e:
    print('OverflowError', e)
try:
    print(BIG // Z)
except ZeroDivisionError as e:
    print('ZeroDivisionError', e)
try:
    print(BIG % Z)
except ZeroDivisionError as e:
    print('ZeroDivisionError', e)
try:
    print(BIG / Z)
except ZeroDivisionError as e:
    print('ZeroDivisionError', e)
try:
    print(BIG << -1)
except ValueError as e:
    print('ValueError', e)
try:
    print(BIG >> -1)
except ValueError as e:
    print('ValueError', e)
print(BIG ** 0, 0 ** 0, (-BIG) ** 2)
try:
    print(str(A * A * A * A * A * A * A * A * A * A * A * A * A * A * A * A * A * A * A * A))
except ValueError as e:
    print('ValueError', str(e)[:48])
try:
    print(math.factorial(-1))
except ValueError as e:
    print('ValueError', e)
try:
    print(math.isqrt(-BIG))
except ValueError as e:
    print('ValueError', e)
try:
    print(math.log(-BIG))
except ValueError as e:
    print('ValueError', e)
try:
    print(math.log(Z))
except ValueError as e:
    print('ValueError', e)
try:
    print(math.sqrt(A))
except OverflowError as e:
    print('OverflowError', e)
try:
    print([1, 2, 3][BIG])
except IndexError as e:
    print('IndexError', e)
try:
    print('ab' * BIG)
except OverflowError as e:
    print('OverflowError', e)
print(A > 1e308, A < float('inf'), -A < float('-inf'), A == float('inf'), A != float('nan'), A < float('nan'))
show('mixed', 1e300 * 10)
print(BIG + 0.5, BIG * 1.5, 0.5 - BIG, BIG / 4, BIG // 4.0 if False else 0)
print(float(BIG) == BIG, float(BIG) + 1 == BIG + 1, BIG - float(BIG))
