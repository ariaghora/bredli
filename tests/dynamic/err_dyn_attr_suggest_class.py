# AttributeError of a class: the suggestion names a method of the class
class Shape:
    sides = 4

    def area(self) -> int:
        return self.sides


print(callable(getattr(Shape, "ar" + "ea")))
print(getattr(Shape, "arae"))
print("unreachable")
