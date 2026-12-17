# arguments that look like numbers are still strings: comparisons, repetition, concatenation, len
# args: 10 20 -5 7
import sys

total = 0
for a in sys.argv[1:]:
    total += len(a)
print(total)
print(sys.argv[1] < sys.argv[2], sys.argv[2] == "20", sys.argv[3] == "-5")
print([a + a for a in sys.argv[1:]])
print(sys.argv[3] * 3)
print(len(sys.argv[3]) * 2)
