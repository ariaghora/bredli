# expect-error: 'sys.getrefcount(...)' is not supported
import sys
sys.getrefcount(0)
