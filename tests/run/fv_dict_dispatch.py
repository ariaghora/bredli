# a dispatch table: functions as dict values, looked up by name
def inc(x: int) -> int:
    return x + 1


def dec(x: int) -> int:
    return x - 1


table = {"inc": inc, "dec": dec}
print(table["inc"](3), table["dec"](3))
for name in table:
    print(name, table[name](7))
print("inc" in table, "mul" in table, len(table))
table["dec"] = inc
print(table["dec"](3))
