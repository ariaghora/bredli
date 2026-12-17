# -w turns warnings off: this program has the Person.age conflict but prints no warning.
# flag: -w
class Person:
    def __init__(self, name: str, age: int) -> None:
        self.name = name
        self.age = age

p = Person("John", 40)
p.age = "22"
print(type(p.age).__name__)
