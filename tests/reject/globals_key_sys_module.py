# expect-error: globals()['sys'] is not supported
import sys
print(len(sys.argv))
print(globals()['sys'])
