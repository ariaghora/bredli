class Dog:
    def speak(self):
        return 'woof'


a = Dog()
b = Dog()
a.speak = lambda: 'custom bark'
print(a.speak(), b.speak())


def twice(x):
    return x * 2


a.double = twice
print(a.double(21))
print(hasattr(a, 'double'), hasattr(b, 'double'))
