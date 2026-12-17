# expect-error: this slice of sys.argv can include sys.argv[0]
import sys
n = 1
print(sys.argv[n:])
