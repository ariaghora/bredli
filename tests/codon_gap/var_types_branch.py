# codon_gap: variable gets a different type depending on a runtime condition
import sys

n = len(sys.argv) + 4
if n % 2 == 0:
    v = n
else:
    v = 'odd:' + str(n)
print(v, type(v).__name__)
w = n if n > 100 else 'small'
print(w, type(w).__name__)
for i in range(3):
    if i == 0:
        u = 0
    elif i == 1:
        u = 'one'
    else:
        u = 2.0
    print(i, u, type(u).__name__)
