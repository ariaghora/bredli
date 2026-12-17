# an instance field holds a function; the function is called without the instance (it is not a method)
class Op:
    def __init__(self, fn, name):
        self.fn = fn
        self.name = name

    def run(self, x):
        return self.fn(x)


def inc(x):
    return x + 1


ops = [Op(inc, "inc"), Op(lambda x: x * 2, "dbl")]
for o in ops:
    print(o.name, o.run(5), o.fn(6))
