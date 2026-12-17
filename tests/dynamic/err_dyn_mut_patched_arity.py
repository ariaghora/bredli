class Dog:
    def speak(self):
        return 'woof'


def speak2(self, times):
    return 'woof' * times


d = Dog()
print(d.speak())
Dog.speak = speak2
print(d.speak(2))
print(d.speak())
