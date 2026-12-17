class Meta(type):
    pass


class Plain(metaclass=type):
    x = 1


class Tagged(metaclass=Meta):
    y = 2


print(type(Plain) is type, type(Tagged) is Meta, Plain.x, Tagged.y)
print(isinstance(Tagged, Meta), isinstance(Tagged, type), isinstance(Plain, Meta))
print(Tagged.__name__, type(Tagged).__name__)
