def live_mod_helper(n: int) -> int:
    return n * 3


def dead_mod_helper(n: int) -> int:
    return n * 999


class Worker:
    def __init__(self, base: int) -> None:
        self.base = base

    def used_entry(self, v: int) -> int:
        return self.used_helper(v) + 1

    def used_helper(self, v: int) -> int:
        return live_mod_helper(self.base + v)

    def dead_entry(self, v: int) -> int:
        return self.dead_helper(v) + 2

    def dead_helper(self, v: int) -> int:
        return dead_mod_helper(self.base + v)


class CompletelyUnused:
    def __init__(self, z: int) -> None:
        self.z = z

    def never_called(self) -> int:
        return dead_mod_helper(self.z)


w = Worker(4)
print(w.used_entry(5))
