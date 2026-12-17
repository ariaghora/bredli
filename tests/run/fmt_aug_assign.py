# `s %= args` on a str variable, in a loop and in a function; the result is a str
s: str = "x=%d"
s %= 5
print(s)
t: str = "%s-%s"
t %= ("a", "b")
print(t)
t %= ()
print(t)
u: str = "%d%%"
u %= 50
print(u)


def tag(fmt: str, n: int) -> str:
    fmt %= n
    return fmt


print(tag("<%03d>", 7))
rows: list[str] = []
for i in range(3):
    row: str = "row %d of %d"
    row %= (i, 3)
    rows.append(row)
print(rows)
line: str = "%-6s|%6s|"
line %= ("ab", "cd")
print(line, len(line))
