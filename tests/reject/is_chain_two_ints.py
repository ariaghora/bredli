# expect-error: depends on CPython's object caching
a: int = 1
b: int = 1
print(a is b is None)
