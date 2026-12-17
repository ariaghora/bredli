# isinstance with user classes, a tuple of classes and builtin types, on instances and on other values
class Cat:
    def __init__(self, name: str) -> None:
        self.name = name


class Dog:
    def __init__(self, name: str) -> None:
        self.name = name


pets = [Cat("tom"), Dog("rex"), 5, "text", Cat("kit")]
cats = 0
dogs = 0
other = 0
for p in pets:
    if isinstance(p, Cat):
        cats += 1
    elif isinstance(p, Dog):
        dogs += 1
    else:
        other += 1
print(cats, dogs, other)
c = Cat("x")
print(isinstance(c, Cat), isinstance(c, Dog), isinstance(c, (Dog, Cat)), isinstance(c, int))
print(isinstance(5, Cat), isinstance("s", (int, str)), isinstance(c, (int, str)))
