# setattr / delattr / hasattr with a class name as the first argument
# (moved here from tests/reject: mut_delattr_class, mut_hasattr_class, mut_inherit_patch, class_setattr_on_class_name)
class Config:
    pass


Config.level = 3
delattr(Config, 'level')
print(hasattr(Config, 'level'))
Config.debug = True
print(hasattr(Config, 'debug'))


class Animal:
    def speak(self) -> str:
        return 'generic'


class Cat(Animal):
    pass


def loud(self: Animal) -> str:
    return 'LOUD'


print(Cat().speak())
setattr(Animal, 'speak', loud)
print(Cat().speak(), Animal().speak())


class A:
    pass


setattr(A, 'zz', 'Z')
print(getattr(A, 'zz'), hasattr(A(), 'zz'))
