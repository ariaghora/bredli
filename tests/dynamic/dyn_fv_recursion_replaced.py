# an old function that recurses through its own name sees the replacement
def count(n):
    if n == 0:
        return 0
    return 1 + count(n - 1)


print(count(3))
orig = count


def count(n):
    return 100


print(orig(3), count(3))
