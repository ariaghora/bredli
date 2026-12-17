# A class-level field annotation: Person.age is declared int in the class body.
# warning: 7: Person.age is declared int at line 4, but str is assigned here [-Wannotation]
class Person:
    age: int

p = Person()
p.age = "22"
print(p.age)
