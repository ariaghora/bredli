# expect-error: attributes of functions are not supported
def counter() -> int:
    return 1


counter.calls = 0
print(counter.calls)
