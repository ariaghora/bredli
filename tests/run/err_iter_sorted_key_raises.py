# ZeroDivisionError from the key function, after the first line
print(sorted([3, 1, 2], key=lambda v: 6 // v))
print(sorted([1, 0, 2], key=lambda v: 6 // v))
