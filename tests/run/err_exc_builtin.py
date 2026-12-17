# An uncaught built-in exception (KeyError) ends the program with exit code 1.
data = {"a": 1}
print(data["a"])
print(data["missing"])
