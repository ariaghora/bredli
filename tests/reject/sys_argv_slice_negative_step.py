# expect-error: the step of a slice of sys.argv must be a literal int >= 1
import sys
print(sys.argv[1::-1])
