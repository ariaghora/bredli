# was a reject test (F7: imports inside functions the program can reach are compiled)
def f() -> int:
    import sys
    return len(sys.argv)


print(f())
