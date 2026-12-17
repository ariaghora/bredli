# TypeError: object of type 'int' has no len()
def size(x):
    return len(x)


print(size([1, 2]), size("abc"), size({}))
print(size(5))
