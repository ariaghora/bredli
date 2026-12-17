match [1, 2]:
    case [a, b] if b > 5:
        print("big")
    case _:
        print("fallback", a)

match (1, 2):
    case (c, 3):
        print("no")
    case (c, d):
        print("yes", c, d)

print(c)


def f(v: object) -> str:
    match v:
        case [p, 99]:
            return "A"
        case [p, q]:
            return "B" + str(p) + str(q)
        case _:
            return "C" + str(p)


print(f([1, 99]), f([1, 2]))
