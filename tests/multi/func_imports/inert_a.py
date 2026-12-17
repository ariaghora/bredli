VALUE = 41


def get() -> int:
    return VALUE + 1


class Box:
    def __init__(self, n: int) -> None:
        self.n = n

    def double(self) -> int:
        return self.n * 2
