# expect-error: sys.argv cannot be modified
import sys
del sys.argv[1]
