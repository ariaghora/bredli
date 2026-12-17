# AttributeError: 'Dog' object has no attribute 'fly' (the receiver is a Value)
class Dog:
    def speak(self):
        return "woof"


pets = [Dog(), Dog()]
print(pets[0].speak())
print(pets[1].fly())
