# ValueError: stray % at position 3 (a trailing %)
trailing: str = "100%"
print("%d%%" % 1)
print(trailing % ())
print("unreachable")
