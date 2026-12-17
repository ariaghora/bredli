# TypeError: format requires a mapping, not tuple (a %(key) with a tuple of arguments)
key: str = "%(a)s"
print(key % {"a": 1})
print(key % (1,))
print("unreachable")
