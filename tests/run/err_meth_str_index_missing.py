# ValueError: substring not found (str.index on a typed str)
s: str = "x"
print(s.index("x"), s.find("y"))
print(s.index("y"))
