import math
import random
from math import sqrt, pi


class Person:
    def __init__(self, name: str, age: int) -> None:
        self.name = name
        self.age = age

    def foo(self) -> list[int]:
        return [42]

    def age_root(self) -> float:
        return math.sqrt(self.age)


people = [
    Person("Alice", 25),
    Person("Bon", 24),
    Person("Charlie", 48),
    Person("Don", 40),
    Person("Evelyn", 38),
]
print(f"count of people = {len(people)}")

# math
print(f"pi = {pi:.4f}")
print(f"sqrt(16) = {sqrt(16)}")
print(f"floor(2.7) = {math.floor(2.7)}, ceil(2.1) = {math.ceil(2.1)}")
print(f"factorial(5) = {math.factorial(5)}")
print(f"Alice age root = {people[0].age_root()}")

ages = [p.age for p in people]
print(f"mean age = {sum(ages) / len(ages)}")

# random
random.seed(42)
people_chosen = random.sample(people, k=3)
for p in people_chosen:
    print(p.name, p.foo())

lucky = random.choice(people)
print(f"lucky = {lucky.name}")

dice = random.randint(1, 6)
print(f"dice = {dice}")

random.shuffle(ages)
print(f"shuffled ages = {ages}")
