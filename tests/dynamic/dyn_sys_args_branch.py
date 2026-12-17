# a variable that gets an int or a str depending on len(sys.argv) (the same shape as the codon gap program)
# args: a b
import sys

n = len(sys.argv) + 4
if n % 2 == 0:
    v = n
else:
    v = "odd" + str(n)
print(v)
print(type(v).__name__)
rest = sys.argv[1:]
first = rest[0]
if len(rest) > 1:
    first = len(rest)
print(first)
x = 5
x = sys.argv[1]
print(x)
