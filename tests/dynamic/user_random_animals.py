import random


class Animal:
    count = 0

    def __init__(self, name, weight):
        self.name = name
        self.weight = weight
        Animal.count += 1

    def speak(self):
        return "..."

    def __repr__(self):
        return f"{type(self).__name__}({self.name!r}, {self.weight})"

    def __lt__(self, other):
        return self.weight < other.weight


class Dog(Animal):
    def __init__(self, name, weight, tricks):
        super().__init__(name, weight)
        self.tricks = tricks

    def speak(self):
        return "woof"


class Cat(Animal):
    def speak(self):
        return "meow"


class Shelter:
    def __init__(self, rng):
        self.rng = rng
        self.animals = []

    def add(self, a):
        self.animals.append(a)

    def pick(self, k):
        return self.rng.sample(self.animals, k)


rng = random.Random(7)
s = Shelter(rng)
for i, n in enumerate(["Rex", "Tom", "Fido", "Kit", "Max", "Zoe"]):
    if i % 2:
        s.add(Cat(n, 3 + i))
    else:
        s.add(Dog(n, 10 + i, ["sit"] * i))
print(Animal.count)
print(s.pick(3))
print([a.speak() for a in s.pick(4)])
random.seed(5)
xs = list(s.animals)
random.shuffle(xs)
print(xs)
print(sorted(xs))
print(random.choice(xs).speak(), random.choices(xs, k=2))
print(random.randrange(10), random.uniform(1, 2), random.random() < 1)
print(rng.randint(1, 100), rng.choice(xs))
