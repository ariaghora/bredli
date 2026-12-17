# Untyped code with one type per name has nothing to warn about; mixing in untyped code
# is only an opt-in hint (-Wmixed), so default warnings stay silent.
a = 1
b = "text"
c = [a]


class Box:
    def __init__(self) -> None:
        self.v = 1


box = Box()
print(a, b, c, box.v)
