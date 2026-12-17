# TypeError: format argument: %f requires a real number, not NoneType
f: str = "%f"
print(f % 1)
print(f % None)
print("unreachable")
