# expect-error: depends on CPython's object caching
# two equal big ints built separately: CPython says False, a Value cannot tell them from the same object
def same(a, b):
    return a is b


a = 1000
b = 999
xs = [a * 1000, "z"]
ys = [(b + 1) * 1000, "z"]
print(same(xs[0], ys[0]))
