# An uncaught exception raised with "from": the program exits with code 1.
class OuterError(Exception):
    pass


try:
    int("zz")
except ValueError as e:
    print("inner:", e)
    raise OuterError("outer failed") from e
