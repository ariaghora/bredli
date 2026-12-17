# sys.argv[2] with a single argument is an IndexError like any list index, after the first argument was printed
# args: only
import sys

print(sys.argv[1])
print(len(sys.argv))
print(sys.argv[2])
print("not reached")
