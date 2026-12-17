def make():
    class Meta(type):
        pass

    class W(metaclass=Meta):
        pass

    return Meta, W


Meta, W = make()
print(type(W).__name__, 'x' in W.__dict__)
W.x = 1
print('x' in W.__dict__, W.__dict__['x'])
