# code that is ill-typed for one argument type is dead for that type and must not break the program
def shout(x):
    if isinstance(x, str):
        return x + "!"
    return x + 1


def length(x):
    if isinstance(x, int):
        return x
    return len(x)


print(shout("hey"), shout(41), shout(1.5))
print(length("four"), length([1, 2]), length(9), length((1, 2, 3)))
