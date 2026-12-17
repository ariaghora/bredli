# expect-error: depends on CPython's object caching
def make(k):
    if k:
        return 1000
    return "s"


x = make(1)
y = make(0)
print(x is y)
