# -Werror makes the warning an error: exit 1 and no C file is written.
# flag: -Werror
# expect-error: Person.age is int (from parameter 'age: int' at line 5)
class Person:
    def __init__(self, name: str, age: int) -> None:
        self.name = name
        self.age = age

p = Person("John", 40)
p.age = "22"
print(type(p.age).__name__)
