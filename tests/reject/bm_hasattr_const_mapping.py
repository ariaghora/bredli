# expect-error: of the builtin attribute 'mapping' is not supported
class K:
    def __init__(self) -> None:
        self.mapping = 1


d = {'a': 1}
vs = [K(), d.keys()]
print(hasattr(vs[1], 'mapping'))
