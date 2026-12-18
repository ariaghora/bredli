# Module-level self-alias of builtins (as in Lib/asyncio/exceptions.py:14).
TimeoutError = TimeoutError
OSError = OSError
print(TimeoutError is BaseException, issubclass(TimeoutError, OSError))
try:
    raise TimeoutError("timed out")
except TimeoutError as e:
    print(type(e).__name__, str(e))
