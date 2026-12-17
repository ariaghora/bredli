# expect-error: depends on CPython's object caching
a: int = 1
b: int = 2
print(a is not b)
