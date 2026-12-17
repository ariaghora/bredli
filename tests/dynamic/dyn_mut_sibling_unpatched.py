class Dog:
    def speak(self):
        return 'woof'

    def kind(self):
        return 'dog'


class Cat:
    def speak(self):
        return 'meow'

    def kind(self):
        return 'cat'


def howl(self):
    return 'AWOO'


Dog.speak = howl
animals = [Dog(), Cat(), Dog()]
for a in animals:
    print(a.kind(), a.speak())
