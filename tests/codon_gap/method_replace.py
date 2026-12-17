# codon_gap: replace an existing method on the class; an existing instance sees the new one
class Greeter:
    def hello(self):
        return 'hello'


g = Greeter()
print(g.hello())


def loud(self):
    return 'HELLO!'


Greeter.hello = loud
print(g.hello())
print(Greeter().hello())
