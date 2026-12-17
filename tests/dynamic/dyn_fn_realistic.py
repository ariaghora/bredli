# a small data-processing program with untyped helpers
def clamp(x, lo, hi):
    if x < lo:
        return lo
    if x > hi:
        return hi
    return x


def mean(xs):
    return sum(xs) / len(xs)


def describe(name, value):
    return name + ": " + str(value)


def summarize(xs):
    return [min(xs), max(xs), mean(xs)]


readings = [3, 15, -4, 8, 22]
print([clamp(r, 0, 10) for r in readings])
print(describe("mean", mean(readings)))
print(summarize(readings))
print(summarize([1.5, 2.5, 0.5]))
print(clamp(2.5, 0, 1), clamp(-0.5, 0.0, 1.0), clamp("m", "a", "f"))
