# a bool passed to an int or float parameter, or returned from -> int / -> float, stays a bool
def ident_int(x: int) -> int:
    return x


def ident_float(x: float) -> float:
    return x


def ret_true_int() -> int:
    return True


def ret_false_int() -> int:
    return False


def ret_true_float() -> float:
    return True


def ret_false_float() -> float:
    return False


def show_int(x: int) -> None:
    print('int', x, str(x))


def show_float(x: float) -> None:
    print('float', x, str(x))


def pick_int(c: bool) -> int:
    if c:
        return True
    return 7


def pick_float(c: bool) -> float:
    if c:
        return False
    return 2.5


def forward(x: float) -> float:
    return ident_float(ident_float(x))


def add_one(x: float) -> float:
    return x + 1


def from_bool_int(x: bool) -> int:
    return x


def from_bool_float(x: bool) -> float:
    return x


print(ident_int(True), ident_int(False), ident_int(5))
print(ident_float(True), ident_float(False), ident_float(5), ident_float(0.5))
print(ret_true_int(), ret_false_int(), ret_true_float(), ret_false_float())
show_int(True)
show_int(False)
show_int(3)
show_float(True)
show_float(False)
show_float(3)
show_float(3.5)
show_int(3 > 2)
show_float(ident_int(1) == 2)
print(pick_int(True), pick_int(False), pick_float(True), pick_float(False))
print(forward(True), forward(False), forward(4), forward(0.25))
print(add_one(True), add_one(False), add_one(2.5), add_one(7))
print(from_bool_int(True), from_bool_int(False), from_bool_float(True), from_bool_float(False))
x: int = ident_int(True)
y: float = ident_float(False)
print(x, y)
print(ident_int(ident_int(True)), forward(forward(False)))
print(ident_int(True) + 1, ident_float(False) + 1, ident_float(True) + 0.5)
