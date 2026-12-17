# a name bound to different functions at different times
def hello() -> str:
    return "hello"


def bye() -> str:
    return "bye"


greet = hello
print(greet())
greet = bye
print(greet())
greet = hello
print(greet(), bye())
