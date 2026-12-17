# abc.ABC, abstractmethod, register, isinstance and issubclass: CPython's own Lib/abc.py on the native _abc core.
import abc


class Shape(abc.ABC):
    @abc.abstractmethod
    def area(self):
        pass

    @abc.abstractmethod
    def name(self):
        pass


class Square(Shape):
    def area(self):
        return 4

    def name(self):
        return "square"


class Half(Shape):
    def area(self):
        return 1


class Unrelated:
    pass


class Other:
    pass


Shape.register(Unrelated)
print(isinstance(Square(), Shape), isinstance(Unrelated(), Shape), isinstance(Other(), Shape))
print(issubclass(Square, Shape), issubclass(Unrelated, Shape), issubclass(Other, Shape), issubclass(Shape, Shape))
try:
    Shape()
except TypeError as e:
    print(e)
try:
    Half()
except TypeError as e:
    print(e)
print(Square().area(), Square().name())
try:
    Shape.register(5)
except TypeError as e:
    print(e)
try:
    Shape.register(Square)
    print("no error")
except RuntimeError as e:
    print(e)
print(Shape.__module__, type(Shape).__name__, abc.get_cache_token() > 0)
