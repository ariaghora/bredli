print(isinstance(3, (int, None)))
for v in (None, "s"):
    try:
        print(isinstance(v, (int, None)))
    except TypeError as e:
        print("TypeError", e)
try:
    print(isinstance(3, None))
except TypeError as e:
    print("TypeError", e)
