# was a reject test (F7: imports inside functions the program can reach are compiled)
def f() -> int:
    import math
    return int(math.sqrt(16.0)) + 1


print(f())
