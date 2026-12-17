# was a reject test (F7: imports inside functions the program can reach are compiled)
def f() -> int:
    from typing import Optional
    return 1


print(f())
