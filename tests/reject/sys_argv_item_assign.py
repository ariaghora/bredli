# expect-error: sys.argv cannot be modified
import sys
sys.argv[1] = "x"
