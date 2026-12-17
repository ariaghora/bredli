# Calls from the main file into two imported Lib modules in a hot loop (random.randint, bisect.bisect_left):
# the calls that a build with one C file per module cannot inline.
import bisect
import random

random.seed(7)
data: list[int] = []
for _ in range(2000):
    data.append(random.randint(0, 1000000))
data.sort()
hits = 0
for _ in range(300000):
    k = random.randint(0, 1000000)
    j = bisect.bisect_left(data, k)
    if j < len(data) and data[j] == k:
        hits += 1
print(hits, len(data))
