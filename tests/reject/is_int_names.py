# expect-error: depends on CPython's object caching
a = 1000
b = 500 + 500
print(a is b)
