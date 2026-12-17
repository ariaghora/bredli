def f(v: object) -> str:
    match v:
        case [a, b] | (a, b, _):
            return "pair " + str(a)
        case {"x": 1 | 2 as k}:
            return "x " + str(k)
        case str(w) | bytes(w):
            return "text"
        case [1, [2, [3, *deep]]]:
            return "deep " + str(deep)
    return "fall"


print(f([1, 2]), f((3, 4, 5)), f({"x": 2}), f("s"), f(3), f([1, [2, [3, 4, 5]]]))
print(match := 5)
case = 2
match case:
    case 2:
        print("two")
match (n := 3):
    case 3:
        print("three", n)
