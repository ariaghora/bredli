# sys.argv: len(sys.argv) counts argv[0], so it is 1 when the program gets no arguments
import sys

print(len(sys.argv))
print(len(sys.argv) == 1)
n = len(sys.argv) + 4
print(n)
if len(sys.argv) > 1:
    print("arguments given")
else:
    print("no arguments")
