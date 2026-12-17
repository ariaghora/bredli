# expect-error: depends on CPython's object caching
a: float = 1.5
b: float = 1.5
print(a is not b)
