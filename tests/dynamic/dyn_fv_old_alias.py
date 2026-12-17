# an alias taken before a redefinition keeps the old function
def greet():
    return "v1"


old = greet


def greet():
    return "v2"


print(old(), greet())
older = greet
greet = old
print(older(), greet(), old())
