# Single inheritance: inherited and overridden methods.
class Animal:
    def speak(self) -> str:
        return "..."


class Dog(Animal):
    def speak(self) -> str:
        return "woof"


print(Dog().speak())
