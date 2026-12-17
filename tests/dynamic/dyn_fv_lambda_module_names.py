# a lambda reads module-level names when it is called, not when it is created
base = 10
add_base = lambda x: x + base
print(add_base(1))
base = 20
print(add_base(1))


def helper(x):
    return x * 100


call_helper = lambda x: helper(x) + base
print(call_helper(2))
twice = lambda f, x: f(f(x))
print(twice(helper, 1), twice(add_base, 0))
