# a str method called through a value of unknown type that holds an int: AttributeError as in CPython, after the earlier output
mixed = ['  a ', 5]
print(mixed[0].strip())
print(mixed[1].strip())
