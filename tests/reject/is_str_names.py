# expect-error: depends on CPython's object caching
a = "ab"
b = "a" + "b"
print(a is not b)
