# expect-error: depends on CPython's object caching
a: str = 'abc'
b: str = 'abc'
print(a is b)
