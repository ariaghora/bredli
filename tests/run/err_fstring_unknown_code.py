# ValueError: Unknown format code 'z' for object of type 'int'
n: int = 7
print(f"{n:5d}")
print(f"{n:z}")
print("unreachable")
