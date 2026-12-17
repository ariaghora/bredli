# ~ on bool and on slots that may hold a bool (CPython 3.12+ only warns on stderr; stdout and exit code compare)
def inv(x: int) -> int:
    return ~x


a: int = True
b: int = 5
print(~True, ~False, ~a, ~b, ~(a + 1))
print(inv(True), inv(7), inv(-1))
print(~~True, ~-3)
