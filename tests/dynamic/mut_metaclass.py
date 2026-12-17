class Meta(type):
    def __new__(mcls, name, bases, ns):
        ns["made_by"] = "Meta"
        return super().__new__(mcls, name, bases, ns)

    def __call__(cls, *args):
        obj = super().__call__(*args)
        obj.called = True
        return obj


class Widget(metaclass=Meta):
    def __init__(self, n=1):
        self.n = n


w = Widget(5)
print(type(w).__name__, type(Widget).__name__, Widget.made_by, w.n, w.called)
