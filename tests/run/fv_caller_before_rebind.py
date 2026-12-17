# a function defined before a name is rebound sees the new binding when called later
def hello() -> str:
    return "hello"


def bye() -> str:
    return "bye"


greet = hello


def caller() -> str:
    return greet() + "!"


print(caller())
greet = bye
print(caller())
print(caller(), hello())
