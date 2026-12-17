# ValueError: Sign not allowed in string format specifier
s: str = "x"
print(f"{s:>3}")
print(f"{s:+3}")
print("unreachable")
