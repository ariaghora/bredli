# IndexError: pop from empty list (list.pop on a typed list)
xs: list[int] = [1]
print(xs.pop())
print(xs.pop())
