import random
import math


class Item:
    def __init__(self, name, price):
        self.name = name
        self.price = price

    def __eq__(self, other):
        return self.name == other.name and self.price == other.price

    def __lt__(self, other):
        return self.price < other.price

    def __repr__(self):
        return "Item(%s, %.2f)" % (self.name, self.price)


class Weapon(Item):
    def __init__(self, name, price, damage):
        Item.__init__(self, name, price)
        self.damage = damage

    def __repr__(self):
        return "Weapon(%s, %.2f, %d)" % (self.name, self.price, self.damage)


class Inventory:
    def __init__(self, items):
        self.items = list(items)

    def __len__(self):
        return len(self.items)

    def __iter__(self):
        return iter(self.items)

    def draw(self):
        i = random.randrange(len(self.items))
        return self.items.pop(i)


random.seed(99)
inv = Inventory([Item("rope", 2.5), Weapon("axe", 30.0, 7), Item("lamp", 8.25), Weapon("bow", 45.5, 5), Item("map", 1.0)])
print(len(inv), list(inv))
first = inv.draw()
print(first, len(inv))
print(random.sample(list(inv), 2))
items = list(inv)
random.shuffle(items)
print(items, sorted(items), items[0] == items[0])
print(math.floor(random.gauss(10, 2)), random.choice(items))
print(random.sample(range(100), 5), random.getrandbits(16))
