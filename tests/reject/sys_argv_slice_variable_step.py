# expect-error: the step of a slice of sys.argv must be a literal int >= 1
import sys
s = 2
print(sys.argv[1::s])
