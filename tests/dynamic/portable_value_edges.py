# Values that reach the exact-arithmetic paths: sum() of ints that leaves the 64-bit range and comes back, sum() that turns into a float
# sum after a 128-bit integer phase, and repeat counts at the edge. (A range value cannot be written in a program, so range slicing and
# `in range` are driven in C by tests/edge_check.py.)
MAX = 9223372036854775807
MIN = -MAX - 1

print(sum([MAX, MAX, MIN, MIN]), sum([MAX, 1, MIN, -1]), sum([MIN, MIN, MAX, MAX, MAX, MAX, MIN, MIN]), sum([MAX] * 4 + [MIN] * 4 + [7]))
print(sum([MAX, MAX, 1.5]), sum([MAX, MAX, 2050, 0.0]), sum([MAX, MAX, 2051, 0.0]), sum([MIN, MIN, -2050, 0.0]), sum([MIN, MIN, -2051, 0.0]))
print(sum([MAX, MAX, MAX, MAX, 0.25]), sum([1 << 62, 1 << 62, 1 << 62, 0.5]), sum([5, MAX, MIN, 0.5]), sum([MAX, MAX, MAX, MIN, MIN, MIN, 1.0]))
print(sum([MAX, MAX, True, 0.0]), sum([True, True, 2.5]), sum([MAX, 0.0, 1.0]), sum([MIN, -1, 0.0]))

for n in (0, 1, 2, 3):
    print(len([0] * n), len('ab' * n), len((1, 2) * n))
for n in (-1, -(1 << 62), MIN):
    print([1, 2] * n, 'ab' * n, (1, 2) * n)
for n in (1 << 62, 1 << 61, (1 << 58) + 1, MAX):
    for which in range(3):
        try:
            if which == 0:
                print(len([1, 2, 3] * n))
            elif which == 1:
                print(len((1, 2, 3) * n))
            else:
                print(len('abc' * n))
        except MemoryError:
            print(which, n, 'MemoryError')
        except OverflowError as e:
            print(which, n, 'OverflowError', e)
