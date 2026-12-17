# codon_gap: assign a new method to a class at runtime (class had no such method)
class Dog:
    def __init__(self, name):
        self.name = name


d = Dog('Rex')
print(hasattr(d, 'speak'))


def speak(self):
    return self.name + ' says woof'


Dog.speak = speak
print(hasattr(d, 'speak'))
print(d.speak())
print(Dog('Fido').speak())
