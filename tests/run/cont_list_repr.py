# print, str and repr of lists: nested, quotes in strings, floats, bools, None, empty lists
xs = [1, 2.5, True, None, "it's", 'say "hi"', "both ' and \"", [1, [2, [3]]], []]
print(xs)
print(repr(xs))
print(str(xs))
print([[]], [[], []], [[1], [2, 3]])
print(['a', 'b'], ["x"], [''])
print([1.0, -0.0, 1e16, 1e-5, 0.1 + 0.2, 1.5e300])
print([True, False], [None])
print(repr([1, 2]) + "!")
print(len(repr(xs)))
print(['tab\there', 'nl\nhere', 'back\\slash', 'nul\x00', 'é', '日本', '​'])
