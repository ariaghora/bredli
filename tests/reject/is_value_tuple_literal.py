# expect-error: depends on CPython's object caching
v = [(1, 2)][0]
print(v is (1, 2))
