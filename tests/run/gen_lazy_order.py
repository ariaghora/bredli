# the outermost iterable is evaluated when the generator is created; every inner iterable, condition and element lazily
def src(tag: str, items: list[int]) -> list[int]:
    print("iterable", tag)
    return items


def f(x: int) -> int:
    print("elem", x)
    return x


def ok(x: int) -> bool:
    print("cond", x)
    return x != 2


print(sum(f(x) for x in src("A", [1, 2])))
print(sum(f(x) + f(y) for x in src("B", [1, 2]) for y in src("C", [10, 20])))
print(sum(f(x) for x in src("D", []) for y in src("E", [1])))
print(sum(f(x * 10 + y) for x in src("F", [1, 2, 3]) if ok(x) for y in src("G", [1]) if ok(y)))
print(min(f(x) for x in src("H", [4, 3])), max(f(x) for x in src("I", [4, 3])))
print(any(f(x) > 3 for x in src("J", [1, 5, 2])), all(ok(x) for x in src("K", [1, 3, 2, 4])))
