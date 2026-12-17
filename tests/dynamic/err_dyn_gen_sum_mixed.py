# a generator expression over mixed types: the TypeError comes at the second item, the third is never produced (an eager list printed `visit 3` too)
def g(x):
    print("visit", x)
    return x


print(sum(g(x) for x in [1, "a", 3]))
