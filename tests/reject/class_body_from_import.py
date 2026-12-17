# expect-error: an import inside a class body is not supported
class A:
    from math import floor


print(A.floor(2.5))
