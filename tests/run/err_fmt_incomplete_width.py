# ValueError: stray % at position 0 (the conversion character is missing after the width)
cut: str = "%-5"
print("%5d" % 1)
print(cut % 1)
print("unreachable")
