import excs
from excs import TimeoutError, CancelledError, make_err

print(excs.TimeoutError is TimeoutError)
print(issubclass(CancelledError, BaseException))
e = make_err()
print(isinstance(e, TimeoutError), type(e).__name__, str(e))
