# GC stress test: arbitrary-precision big-int churn while retaining live big ints.
a: int = 0
b: int = 1
kept: list[int] = []
for i in range(15000):
    a, b = b, a + b
    if i == 1000 or i == 5000 or i == 10000:
        kept.append(a)

f: int = 1
for i in range(1, 3001):
    f *= i

print(a.bit_length(), f.bit_length())
print(kept[0].bit_length(), kept[1].bit_length(), kept[2].bit_length())
print((kept[2] + kept[1] - kept[1]) == kept[2])
