# sys.argv with no arguments in dynamic code: argc is 1 and the tail is empty
import sys

k = len(sys.argv)
val = k
if k == 1:
    val = "just the program"
print(val)
tail = sys.argv[1:]
tail.append(k)
print(tail)
print(len(sys.argv[1:]) == 0)
