# The person's example: Person.age is inferred from the annotated parameter age: int in __init__; assigning a str warns.
# warning: 10: Person.age is int (from parameter 'age: int' at line 5), but str is assigned here [-Wannotation]
# warning-col: 10: 4
class Person:
    def __init__(self, name: str, age: int) -> None:
        self.name = name
        self.age = age

p1 = Person("John", 40)
p1.age = "22"
people = [p1]
print(type(p1.age).__name__)
