# expect-exit: 1
# expect-stdout: inner: invalid literal for int() with base 10: 'zz'
# expect-stderr: Outer: outer failed
class Outer(Exception):
    pass


try:
    int("zz")
except ValueError as e:
    print("inner:", e)
    raise Outer("outer failed") from e
