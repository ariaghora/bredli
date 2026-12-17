xs = [1, 2]
try:
    print(len(x for x in xs))
except TypeError as e:
    print(e)
