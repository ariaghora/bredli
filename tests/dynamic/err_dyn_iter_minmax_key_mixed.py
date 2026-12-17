# TypeError from comparing the keys of min()
print(min([1, 2], key=lambda v: v))
print(max([1, "a"], key=lambda v: v))
