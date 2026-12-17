# ValueError: Invalid format specifier '    4' for object of type 'int'
x: int = 3
y: int = 4
z: int = 5
print(f"{x:{y:{z}}}")
print("unreachable")
