from enum import Enum, IntEnum, StrEnum, Flag, IntFlag, auto, unique


class Color(Enum):
    RED = 1
    GREEN = 2
    BLUE = 3
    CRIMSON = 1


print("Color:", repr(Color), str(Color))
print("RED:", Color.RED, repr(Color.RED), Color.RED.name, Color.RED.value)
print("alias:", id(Color.CRIMSON) == id(Color.RED), id(Color["CRIMSON"]) == id(Color.RED))
print("iter:", list(Color), len(Color), list(reversed(Color)))
print("in:", Color.RED in Color, 1 in Color, 99 in Color, "RED" in Color)
print("lookup:", Color(2), Color["BLUE"])
try:
    Color(99)
except ValueError as e:
    print("bad value:", type(e).__name__, e)
try:
    _ = Color["NOPE"]
except KeyError as e:
    print("bad name:", type(e).__name__, e)


class Priority(IntEnum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3


print("IntEnum:", Priority.HIGH, repr(Priority.HIGH), Priority.HIGH + 10, Priority.LOW < Priority.HIGH, Priority.MEDIUM == 2, f"{Priority.HIGH:03d}")


class Mode(StrEnum):
    READ = auto()
    WRITE = auto()
    EXEC = "x"


print("StrEnum:", Mode.READ, repr(Mode.READ), Mode.WRITE.upper(), Mode.READ == "read", Mode.EXEC, f"{Mode.READ}")


class Perm(Flag):
    R = auto()
    W = auto()
    X = auto()
    RW = R | W


rw = Perm.R | Perm.W
print("Flag:", Perm.R, repr(Perm.R), rw, repr(rw), id(rw) == id(Perm.RW))
print("Flag ops:", rw & Perm.R, rw ^ Perm.W, ~Perm.R, Perm.R in rw, Perm.X in rw)
print("Flag list:", list(Perm), len(Perm), list(rw))


class Bits(IntFlag):
    A = 1
    B = 2
    C = 4


ab = Bits.A | Bits.B
print("IntFlag:", ab, repr(ab), int(ab), ab == 3, Bits.A in ab, Bits(5))


@unique
class UniqueOK(Enum):
    X = 10
    Y = 20


print("UniqueOK:", list(UniqueOK))
try:
    @unique
    class UniqueBad(Enum):
        X = 10
        Y = 10
except ValueError as e:
    print("UniqueBad:", type(e).__name__, e)
