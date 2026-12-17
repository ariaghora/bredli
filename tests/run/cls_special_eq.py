# The special method __eq__ and the comparisons it drives.
class Point:
    def __init__(self, x: int) -> None:
        self.x = x

    def __eq__(self, other: object) -> bool:
        return True


print(1)
