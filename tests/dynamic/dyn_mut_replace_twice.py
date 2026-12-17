class Greeter:
    def hello(self):
        return 'hello'


def loud(self):
    return 'HELLO!'


def quiet(self):
    return 'psst'


g = Greeter()
print(g.hello())
Greeter.hello = loud
print(g.hello())
Greeter.hello = quiet
print(g.hello(), Greeter().hello())
Greeter.hello = loud
print(g.hello())
