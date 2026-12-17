mixed = [1, 'a', 2.5, None, [1, 2], (3,), {'k': 1}, True]
print([type(x).__name__ for x in mixed])
print([x for x in mixed if isinstance(x, int)])
print([x for x in mixed if x])
print([len(x) for x in mixed if isinstance(x, list) or isinstance(x, tuple) or isinstance(x, str)])
print([repr(x) for x in mixed][::2])
