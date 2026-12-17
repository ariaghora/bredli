# expect-error: deleting a global through it is not supported
def helper() -> int:
    return 1


print(globals()['helper']())
del globals()['helper']
