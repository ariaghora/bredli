# expect-error: attribute '.hex' of a builtin type is not supported
class Color:
    def __init__(self) -> None:
        self.hex = 'ff'


vs = [Color(), 2.5]
print(vs[0].hex)
print(vs[1].hex)
