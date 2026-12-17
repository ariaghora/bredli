# expect-error: depends on CPython's object caching
a: int = 1000
b: int = 1000
print(a is b)
