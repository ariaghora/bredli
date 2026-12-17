# methods that return self, chained calls, and methods returning new instances
class Builder:
    def __init__(self):
        self.parts = []

    def add(self, p):
        self.parts.append(p)
        return self

    def build(self):
        out = ""
        for p in self.parts:
            out = out + str(p)
        return out

    def copy(self):
        b = Builder()
        for p in self.parts:
            b.add(p)
        return b


b = Builder().add("a").add(1).add(2.5).add(None)
print(b.build())
c = b.copy().add("!")
print(b.build(), c.build())
print(b.add("z") == b, len(b.parts), len(c.parts))
