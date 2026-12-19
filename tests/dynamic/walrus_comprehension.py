# Differential test for PEP 572 walrus expressions (:=) inside comprehensions
vals = [1, 2, 3, 4, 5]
doubled = [y for x in vals if (y := x * 2) > 4]
print("mod_list:", doubled, "y:", y)

s = {z for x in [1, 2, 3] if (z := x + 10) % 2 == 1}
print("mod_set:", sorted(s), "z:", z)

d = {x: w for x in range(3) if (w := x * x) >= 0}
print("mod_dict:", d, "w:", w)

g = list(t for x in [10, 20] if (t := x + 1) > 10)
print("mod_gen:", g, "t:", t)


def in_func(xs: list[int]) -> tuple[list[int], int]:
    res = [last := x * 3 for x in xs]
    return res, last


print("in_func:", in_func([2, 4, 6]))


def zero_iter(xs: list[int]) -> str:
    _ = [seen := x for x in xs]
    try:
        return f"seen={seen}"
    except UnboundLocalError:
        return "unbound"


print("zero_iter_empty:", zero_iter([]))
print("zero_iter_nonempty:", zero_iter([7, 8]))


def nested(mat: list[list[int]]) -> tuple[list[int], int]:
    out = [total := a + b for row in mat for a in row for b in [10] if (a + b) > 11]
    return out, total


print("nested:", nested([[1, 2], [3]]))
