# item 6 (tagged runtime value): instances in values
class Cat:
    def __init__(self, name: str) -> None:
        self.name = name

    def speak(self) -> str:
        return self.name + ' meows'


class Dog:
    def __init__(self, name: str) -> None:
        self.name = name

    def speak(self) -> str:
        return self.name + ' barks'


things = [Cat('tom'), Dog('rex'), 3, 'text', Cat('kit')]
for t in things:
    print(type(t).__name__, isinstance(t, Cat), isinstance(t, Dog))
    if isinstance(t, Cat) or isinstance(t, Dog):
        print(t.speak())
