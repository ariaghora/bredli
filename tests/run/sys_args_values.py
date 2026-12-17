# sys.argv with three arguments: len, slices, indexing and string methods on the elements
# args: alpha beta gamma
import sys

print(len(sys.argv))
print(sys.argv[1:])
print(sys.argv[2:])
print(sys.argv[1], sys.argv[3])
for a in sys.argv[1:]:
    print(a.upper(), len(a))
total = 0
for a in sys.argv[1:]:
    total += len(a)
print(total)
print(sys.argv[1] + "-" + sys.argv[2])
