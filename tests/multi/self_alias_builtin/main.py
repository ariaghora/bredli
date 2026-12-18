import excs
from excs import TimeoutError, SubTimeout, make_err

print(excs.TimeoutError is TimeoutError)
print(issubclass(SubTimeout, TimeoutError))
e = make_err()
print(isinstance(e, TimeoutError), type(e).__name__, str(e))
