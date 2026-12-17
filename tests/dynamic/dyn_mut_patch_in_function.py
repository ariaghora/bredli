class Dog:
    def speak(self):
        return 'woof'


def howl(self):
    return 'AWOO'


def patch():
    Dog.speak = howl


d = Dog()
print(d.speak())
patch()
print(d.speak())
