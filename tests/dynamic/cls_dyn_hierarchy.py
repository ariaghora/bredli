class Animal:
    count = 0

    def __init__(self, name, legs=4):
        self.name = name
        self.legs = legs
        Animal.count += 1

    def speak(self):
        return "..."

    def describe(self):
        return self.name + " says " + self.speak() + " on " + str(self.legs) + " legs"


class Dog(Animal):
    def speak(self):
        return "woof"


class Puppy(Dog):
    def __init__(self, name):
        super().__init__(name)
        self.age = 0

    def speak(self):
        return super().speak() + "!"


class Bird(Animal):
    def __init__(self, name):
        super().__init__(name, 2)


class MyErr(Exception):
    pass


class CodeErr(MyErr):
    def __init__(self, msg, code):
        super().__init__(msg)
        self.code = code


animals = [Animal("thing"), Dog("rex"), Puppy("bit"), Bird("tweety")]
for a in animals:
    print(a.describe())
print(Animal.count)
print(type(animals[2]) is Puppy, type(animals[2]) is Dog)
print(isinstance(animals[2], Dog), isinstance(animals[1], Puppy), isinstance(animals[3], Dog))
print(issubclass(Puppy, Animal), issubclass(Animal, Puppy))
print(type(animals[1]).__name__, animals[2].__class__.__name__)
m = animals[1].speak
print(m())

try:
    raise CodeErr("bad", 7)
except MyErr as e:
    print("caught", e, e.code, isinstance(e, CodeErr))
try:
    raise MyErr("plain")
except Exception as e:
    print(type(e).__name__, e)
