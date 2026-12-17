# Module B: class attributes, method defaults, and function defaults surviving GC in split builds.

def with_defaults(x, items=("d0", "d1", "d2"), tag="default_tag"):
    return tag + ":" + items[x]


class Registry:
    shared = {"origin": "mod_b"}

    def __init__(self, name):
        self.name = name

    def describe(self, suffix="end"):
        return self.name + ":" + self.shared["origin"] + ":" + suffix


G_REG = Registry("singleton")
