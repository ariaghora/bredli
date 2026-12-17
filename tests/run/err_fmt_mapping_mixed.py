# ValueError: format requires a parenthesised mapping key at position 6 (a positional % after a %(key))
first: str = "%s %(a)s"
second: str = "%(a)s %s"
print(first % {"a": 1})
print(second % {"a": 1})
print("unreachable")
