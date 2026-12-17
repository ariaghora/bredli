class Dog:
    def speak(self):
        return 'woof'


def chorus(dogs):
    out = []
    for d in dogs:
        out.append(d.speak())
    return out


dogs = [Dog(), Dog()]
print(chorus(dogs))


def meow(self):
    return 'meow'


Dog.speak = meow
print(chorus(dogs))
print(chorus([Dog()]))
