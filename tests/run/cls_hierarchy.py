# A class hierarchy: overriding methods and isinstance checks.
class Animal:
    def __init__(self, name: str) -> None:
        self.name = name

    def speak(self) -> str:
        return "..."

    def describe(self) -> str:
        return self.name + " says " + self.speak()


class Dog(Animal):
    def __init__(self, name: str, tricks: int) -> None:
        super().__init__(name)
        self.tricks = tricks

    def speak(self) -> str:
        return "woof"


class Puppy(Dog):
    def speak(self) -> str:
        return super().speak() + "!"


class Cat(Animal):
    pass


def chorus(items: list[Animal]) -> None:
    for a in items:
        print(a.describe())


zoo = [Animal("generic"), Dog("rex", 3), Puppy("bit", 1), Cat("tom")]
chorus(zoo)
d = Dog("rex", 3)
p = Puppy("bit", 1)
print(d.tricks + p.tricks, Dog.__name__, Puppy.__name__)
print(isinstance(p, Animal), isinstance(p, Dog), isinstance(zoo[3], Dog))
print(issubclass(Puppy, Animal), issubclass(Animal, Puppy))
print(type(p) is Puppy, type(p) is Dog, type(p).__name__, p.__class__.__name__)
bound = p.speak
print(bound(), Dog.speak(p), Animal.speak(p))
print(Animal.describe(p))
