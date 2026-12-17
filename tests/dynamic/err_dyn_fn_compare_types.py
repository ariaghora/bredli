# TypeError: '<' not supported between instances of 'int' and 'str'
def less(a, b):
    return a < b


print(less(1, 2), less("a", "b"), less(1.5, 2))
print(less(1, "a"))
