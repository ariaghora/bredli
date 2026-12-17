# CPython's own Lib/heapq.py and Lib/stat.py, unmodified. Each ends with `try: from _heapq import *` / `try: from _stat import *`
# / `except ImportError: pass`: the C module has no native core in canopy, so the except branch runs and the pure-Python
# functions stay, as in CPython when the accelerator is missing. python3 has the accelerators, and the results are the same.
import heapq
import stat
from heapq import heappush, heappop, nlargest, nsmallest, merge, heapify, heapreplace, heappushpop

h = []
for v in [5, 1, 9, 3, 7, 2]:
    heappush(h, v)
print(h)
print([heappop(h) for _ in range(len(h))])
data = [8, 3, 6, 1, 9, 4]
heapify(data)
print(data)
print(heapreplace(data, 0), heappushpop(data, 100), data)
print(nlargest(3, [4, 8, 1, 9, 2]), nsmallest(2, [4, 8, 1, 9, 2]))
print(list(merge([1, 4, 7], [2, 5, 8], [3, 6, 9])))
print(stat.S_ISDIR(0o40755), stat.S_ISREG(0o40755), stat.S_IMODE(0o100644), stat.S_IFMT(0o100644))
print(stat.filemode(0o100644), stat.filemode(0o40755), stat.filemode(0o120777))
print(stat.ST_MODE, stat.S_IRUSR, stat.S_IXOTH)
