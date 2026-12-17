# empty-string arguments are real arguments
# args: '' x ''
import sys

print(len(sys.argv))
print(sys.argv[1:])
print(repr(sys.argv[1]), repr(sys.argv[3]))
print(sys.argv[1] == "", sys.argv[2] == "x")
print(len(sys.argv[1]) + len(sys.argv[2]) + len(sys.argv[3]))
