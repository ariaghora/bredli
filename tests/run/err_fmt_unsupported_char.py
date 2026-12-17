# ValueError: unsupported format %y at position 2
bad: str = "ab%y"
print("%d%%" % 1)
print(bad % 1)
print("unreachable")
