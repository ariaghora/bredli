# classes without __init__: no fields, methods calling methods, pass-only class
class Greeter:
    def hello(self) -> str:
        return "hello"

    def twice(self) -> str:
        return self.hello() + " " + self.hello()


class Empty:
    pass


g = Greeter()
print(g.hello())
print(g.twice())
e = Empty()
print(isinstance(e, Empty), isinstance(e, Greeter))
print(type(e).__name__, type(g).__name__)
