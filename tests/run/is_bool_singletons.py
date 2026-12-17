# `is` / `is not` between bools: True and False are singletons, so CPython's answer does not depend on caching (was a reject test: only None was allowed)
flag: bool = True
print(flag is True)
print(flag is False)
print(flag is not True)
a: bool = True
b: bool = False
print(a is b)
print(a is not b)
print(a is a)
c: bool = 1 < 2
print(c is a)
print(c is b)
