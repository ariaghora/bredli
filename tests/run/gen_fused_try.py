# an exception inside a fused generator expression is caught by the try around it, in every consumer; the frame count is restored
def boom(x: int) -> int:
    return 10 // x


def run(xs: list[int]) -> str:
    out = ""
    try:
        out += str(sum(boom(x) for x in xs))
    except ZeroDivisionError as e:
        out += "sum:" + str(e)
    try:
        out += " " + str(min(boom(x) for x in xs))
    except ZeroDivisionError:
        out += " min"
    try:
        out += " " + str(max((boom(x) for x in xs), default=0))
    except ZeroDivisionError:
        out += " max"
    try:
        out += " " + str(any(boom(x) > 20 for x in xs))
    except ZeroDivisionError:
        out += " any"
    try:
        out += " " + str(all(boom(x) > 0 for x in xs))
    except ZeroDivisionError:
        out += " all"
    try:
        out += " " + str(len(set(boom(x) for x in xs)))
    except ZeroDivisionError:
        out += " set"
    finally:
        out += " done"
    return out


print(run([5, 2, 1]))
print(run([5, 0, 1]))
print(run([0]))


def depth(n: int) -> int:
    if n == 0:
        return 0
    return 1 + depth(n - 1)


for _ in range(2000):
    try:
        sum(boom(x) for x in [1, 0])
    except ZeroDivisionError:
        pass
print(depth(900))


def first_big(xs: list[int]) -> int:
    for x in xs:
        try:
            if any(boom(y) < 0 for y in [x, 0]):
                return x
        except ZeroDivisionError:
            return -x
    return 0


print(first_big([1, 2]), first_big([]))
