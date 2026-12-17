# abc with a __subclasshook__, a registered class that has subclasses, abstract properties, the cache token and an ABCMeta subclass.
import abc


class Quacker(abc.ABC):
    @classmethod
    def __subclasshook__(cls, sub):
        if cls is Quacker:
            return True if hasattr(sub, "quack") else NotImplemented
        return NotImplemented


class Duck:
    def quack(self):
        return "quack"


class Dog:
    pass


print(isinstance(Duck(), Quacker), issubclass(Duck, Quacker), issubclass(Dog, Quacker), isinstance(Dog(), Quacker))
print(issubclass(Duck, Quacker), issubclass(Dog, Quacker))


class Base(abc.ABC):
    pass


class Mid:
    pass


class Leaf(Mid):
    pass


Base.register(Mid)
print(issubclass(Leaf, Base), isinstance(Leaf(), Base), issubclass(Base, Mid))


class Prop(abc.ABC):
    @property
    @abc.abstractmethod
    def value(self):
        pass


try:
    Prop()
except TypeError as e:
    print(e)


class Impl(Prop):
    @property
    def value(self):
        return 7


print(Impl().value)
token = abc.get_cache_token()
Base.register(Dog)
print(abc.get_cache_token() > token)
print(issubclass(Dog, Base))


class Meta2(abc.ABCMeta):
    pass


class Using(metaclass=Meta2):
    @abc.abstractmethod
    def f(self):
        pass


try:
    Using()
except TypeError as e:
    print(e)
print(issubclass(Using, Using), type(Using).__name__)
