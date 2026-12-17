# Untyped variables, fields and returns that become mixed do not warn by default (-Wmixed is opt-in).
class Box:
    def __init__(self, v):
        self.v = v

    def put(self, x):
        self.v = x

b = Box(1)
b.v = "x"
x = 1
x = "two"

def choose(flag: bool):
    if flag:
        return 1
    return "two"

print(b.v, x, choose(True), choose(False))
