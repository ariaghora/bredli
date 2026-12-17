# instances that hold other instances: attribute chains and method calls through fields
class Engine:
    def __init__(self, hp):
        self.hp = hp
        self.running = False

    def start(self):
        self.running = True
        return self.hp


class Car:
    def __init__(self, name, hp):
        self.name = name
        self.engine = Engine(hp)
        self.trips = []

    def go(self, km):
        self.engine.start()
        self.trips.append(km)
        return sum(self.trips)


c = Car("mini", 70)
print(c.engine.running, c.engine.hp)
print(c.go(10), c.go(5))
print(c.engine.running, c.trips)
c.engine.hp += 30
c.engine.running = False
print(c.engine.hp, c.engine.running, c.engine.start(), c.engine.running)
garage = {"a": c, "b": Car("big", 300)}
garage["b"].go(100)
print(garage["a"].engine.hp, garage["b"].trips, garage["b"].engine.hp)
