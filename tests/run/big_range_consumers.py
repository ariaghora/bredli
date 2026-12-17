# range() with a bound or a step beyond int64 as the argument of list / tuple / set / sum / min / max / sorted / any / all / enumerate / zip / reversed
print(list(range(2 ** 70, 2 ** 70 + 3)), tuple(range(2 ** 64, 2 ** 64 + 3)), set(range(2 ** 64, 2 ** 64 + 3)))
print(sum(range(2 ** 64, 2 ** 64 + 3)), min(range(2 ** 64, 2 ** 64 + 3)), max(range(2 ** 64, 2 ** 64 + 3)))
print(sum(range(-2 ** 63, -2 ** 63 + 4)), sum(range(2 ** 63 - 3, 2 ** 63 + 3, 2)))
print(sorted(range(2 ** 70, 2 ** 70 + 3)), list(range(2 ** 70, 2 ** 70)), list(range(2 ** 70, 2 ** 70 + 3, -1)))
print(any(range(2 ** 64, 2 ** 64 + 2)), all(range(2 ** 64, 2 ** 64 + 2)))
for i, v in enumerate(range(2 ** 70, 2 ** 70 + 2)):
    print(i, v)
print(list(zip(range(2 ** 70, 2 ** 70 + 3), 'abc')))
for p, q in zip(range(2 ** 64, 2 ** 64 + 3), range(-2 ** 64, -2 ** 64 - 3, -1)):
    print(p, q)
print(list(reversed(range(2 ** 70, 2 ** 70 + 3))), list(reversed(range(2 ** 70, 2 ** 70))))
print(list(reversed(range(2 ** 63 - 3, 2 ** 63 + 2))), list(reversed(range(2 ** 70, 2 ** 70 + 7, 3))))
print(list(reversed(range(2 ** 70 + 6, 2 ** 70 - 1, -3))), list(reversed(range(5, 5 + 2 ** 64, 2 ** 63))))
for i in reversed(range(2 ** 70)):
    print(i)
    break
for i in reversed(range(0, 2 ** 70, 2 ** 69)):
    print(i)
