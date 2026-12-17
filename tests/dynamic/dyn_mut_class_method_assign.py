class Dog:
    def __init__(self, name):
        self.name = name


d = Dog('Rex')
print(hasattr(d, 'speak'))


def speak(self):
    return self.name + ' says woof'


def fetch(self, item):
    return self.name + ' fetches ' + item


Dog.speak = speak
print(hasattr(d, 'speak'), hasattr(d, 'fetch'))
print(d.speak())
print(Dog('Fido').speak())
Dog.fetch = fetch
print(d.fetch('a stick'))
print(speak(d))
