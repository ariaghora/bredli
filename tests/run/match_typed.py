# match statement over str, int and None with guards.
def s(x: str) -> str:
    match x:
        case "a":
            return "A"
        case "b" | "c":
            return "BC"
    return "-"


def i(x: int) -> str:
    match x:
        case 1:
            return "one"
        case "a":
            return "never"
        case None:
            return "none"
    return "-"


print(s("a"), s("c"), s("q"), i(1), i(2))
t = (3, "x")
match t:
    case (int(n), str(m)):
        print(n, m)
k = 5
match k:
    case n if n > 3:
        print("gt3", n)
    case _:
        print("small")
print(n)
