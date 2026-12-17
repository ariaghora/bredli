# constant defaults on __init__ and on methods
class User:
    def __init__(self, name, age=0, admin=False, nick=None):
        self.name = name
        self.age = age
        self.admin = admin
        self.nick = nick

    def birthday(self, years=1):
        self.age += years
        return self.age

    def label(self, prefix="user", sep=":"):
        return prefix + sep + self.name


u = User("ann")
print(u.name, u.age, u.admin, u.nick)
v = User("bob", 41, True, "b")
print(v.name, v.age, v.admin, v.nick)
w = User("cy", 5)
print(w.birthday(), w.birthday(10), w.age)
print(u.label(), u.label("admin"), u.label("x", "="))
