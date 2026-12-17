# expect-error: the builtin 'vars'
class Point:
    def __init__(self) -> None:
        self.x = 1


print(vars(Point()))
