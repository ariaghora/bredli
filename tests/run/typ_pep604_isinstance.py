# isinstance(x, int | str) behaves like isinstance(x, (int, str))
class Cat:
    pass


class Dog:
    pass


def classify(x: int | str | float | None) -> str:
    if isinstance(x, int | str):
        return type(x).__name__
    return "other"


def pet(p: Cat | Dog) -> str:
    if isinstance(p, Cat | Dog):
        return "pet"
    return "none"


print(classify(1), classify("s"), classify(1.5), classify(None))
print(isinstance(True, int | str), isinstance(2.5, int | str))
print(isinstance(1, int | str | float), isinstance(None, int | str))
print(pet(Cat()), pet(Dog()))
