# functions replaced inside lists and dicts between two calls
def inc(x):
    return x + 1


def dec(x):
    return x - 1


fs = [inc, dec]
handlers = {"a": inc}
print(fs[0](10), handlers["a"](10))
fs[0] = fs[1]
handlers["a"] = dec
print(fs[0](10), handlers["a"](10))
fs[1] = lambda x: x * 100
print(fs[1](2), fs[0](2))
