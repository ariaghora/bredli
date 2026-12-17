# locals of an unannotated function take different types in different copies
def work(x):
    y = x
    z = y * 2
    y = z + y
    return [x, y, z]


print(work(1))
print(work(1.5))
print(work("ab"))
print(work([1]))
print(work(True))
