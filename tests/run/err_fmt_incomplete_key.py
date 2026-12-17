# ValueError: stray % or incomplete format key at position 0
cut: str = "%(a"
print("%(a)s" % {"a": 1})
print(cut % {"a": 1})
print("unreachable")
