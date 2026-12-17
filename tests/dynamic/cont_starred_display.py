# starred displays and unpacking in a value: [*xs, 3], *a, 3, a tuple of a star and items, a set and a dict with **
xs = [1, 2]
print([*xs, 3], [0, *xs, *xs])
a = [1, 2]
b = *a, 3
print(b, (*a,), {**{"k": 1}, "j": 2})
print([*range(3)], [*"ab"], (*xs, *b))
