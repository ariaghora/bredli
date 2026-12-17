# deep recursion at about 900 levels and mutual recursion at 800
def depth(n: int) -> int:
    if n == 0:
        return 0
    return 1 + depth(n - 1)


def sum_to(n: int) -> int:
    if n == 0:
        return 0
    return n + sum_to(n - 1)


def is_even(n: int) -> bool:
    if n == 0:
        return True
    return is_odd(n - 1)


def is_odd(n: int) -> bool:
    if n == 0:
        return False
    return is_even(n - 1)


def build(n: int) -> str:
    if n == 0:
        return ''
    return build(n - 1) + 'x'


print(depth(900))
print(sum_to(900))
print(is_even(800), is_odd(800), is_even(799), is_odd(799))
print(len(build(900)))
print(depth(0), depth(1), depth(10))
