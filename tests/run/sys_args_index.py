# sys.argv[k] with a literal k >= 1 is the k-th argument
# args: first second
import sys

print(sys.argv[1])
print(sys.argv[2])
x = sys.argv[1] + sys.argv[2]
print(x)
print(sys.argv[1] == "first")
print(sys.argv[2] < sys.argv[1])
print(len(sys.argv[1]) * 2)
