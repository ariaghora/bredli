def total(*xs):
    return sum(xs)


print(total(1, 2))
print(total())
print(total(*[3, 4, 5]))
print(total(1, *[2], 3, *(4, 5)))
print(total(*"" or [9]))
