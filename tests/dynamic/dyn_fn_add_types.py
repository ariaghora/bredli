# one function body, called with int, float, bool, str, list and tuple arguments
def add(a, b):
    return a + b


print(add(1, 2))
print(add(1.5, 2))
print(add(2, 0.25))
print(add(True, True))
print(add(True, 2.5))
print(add("ab", "cd"))
print(add([1], [2, 3]))
print(add((1,), (2,)))
print(add(1, 2), add("x", "y"), add(1, 2))
