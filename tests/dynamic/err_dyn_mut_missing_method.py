class Dog:
    def speak(self):
        return 'woof'


def fly(self):
    return 'up'


d = Dog()
print(d.speak())
Dog.fly = fly
print(d.fly())
print(d.swim())
