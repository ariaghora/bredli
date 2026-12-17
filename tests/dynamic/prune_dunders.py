class Vec:
    def __init__(self, xs: list[int]) -> None:
        self.xs = xs

    def __repr__(self) -> str:
        return f"Vec({self.xs!r})"

    def __str__(self) -> str:
        return "V:" + ",".join(str(x) for x in self.xs)

    def __eq__(self, other) -> bool:
        if not isinstance(other, Vec):
            return False
        return self.xs == other.xs

    def __len__(self) -> int:
        return len(self.xs)

    def __bool__(self) -> bool:
        return len(self.xs) > 0

    def __iter__(self):
        return iter(self.xs)

    def __getitem__(self, i: int) -> int:
        return self.xs[i]

    def __contains__(self, v: int) -> bool:
        return v in self.xs

    def __add__(self, other):
        if isinstance(other, Vec):
            return Vec(self.xs + other.xs)
        return NotImplemented

    def __radd__(self, other):
        if isinstance(other, int):
            return Vec([other + x for x in self.xs])
        return NotImplemented

    def __iadd__(self, other):
        if isinstance(other, Vec):
            self.xs = self.xs + other.xs
            return self
        return NotImplemented

    def __neg__(self):
        return Vec([-x for x in self.xs])

    def __call__(self, idx: int) -> int:
        return self.xs[idx] * 10

    def unused_helper_a(self) -> int:
        return 1

    def unused_helper_b(self) -> int:
        return 2


class Ctx:
    def __init__(self, tag: str) -> None:
        self.tag = tag

    def __enter__(self) -> str:
        print("enter", self.tag)
        return self.tag

    def __exit__(self, exc_type, exc_val, exc_tb) -> bool:
        print("exit", self.tag, exc_type is None)
        return False

    def unused_ctx_method(self) -> None:
        pass


log = []


class Finalized:
    def __init__(self, label: str) -> None:
        self.label = label

    def __del__(self) -> None:
        log.append(self.label)

    def unused_fin(self) -> None:
        pass


a = Vec([1, 2])
b = Vec([3])
print(repr(a), str(a), a == Vec([1, 2]), a == b)
print(len(a), bool(a), bool(Vec([])))
print([x * 2 for x in a], a[1], 2 in a, 9 in a)
c = a + b
print(c, 10 + a, -b, a(1))
c += Vec([4])
print(c)

with Ctx("work") as t:
    print("inside", t)


def make_temp() -> None:
    tmp = Finalized("gone")
    _ = tmp


make_temp()
import gc
gc.collect()
print("del_ran:", len(log) >= 1)
