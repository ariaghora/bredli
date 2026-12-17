# expect-error: this slice of sys.argv can include sys.argv[0]
import sys
print(sys.argv[-2:])
