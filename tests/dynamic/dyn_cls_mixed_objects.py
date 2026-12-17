# a list of unrelated instances and builtin values; a method with the same name in two classes
class Dog:
    def __init__(self, name):
        self.name = name

    def speak(self):
        return self.name + " says woof"


class Robot:
    def __init__(self, serial):
        self.serial = serial

    def speak(self):
        return "beep " + str(self.serial)


things = [Dog("rex"), Robot(7), Dog("fido"), Robot("x1")]
for t in things:
    print(t.speak())
names = [t.speak() for t in things if isinstance(t, Dog)]
print(names)
mixed = [Dog("a"), 3, "s", Robot(1)]
count = 0
for m in mixed:
    if isinstance(m, (Dog, Robot)):
        count += 1
print(count)
