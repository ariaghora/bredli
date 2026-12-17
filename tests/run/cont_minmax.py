# min and max of one iterable (list, tuple, str, dict, generator expression) and with several arguments
xs: list[int] = [3, 9, -2, 7]
print(min(xs), max(xs), min(xs[1:]), max(xs[:2]))
print(min((4, 1, 8)), max((4, 1, 8)), min("héllo"), max("héllo"))
d: dict[str, int] = {"b": 1, "a": 2, "c": 0}
print(min(d), max(d), min(d.values()), max(d.values()))
print(max(x * x for x in xs), min(len(w) for w in ["abc", "d", "ee"]), max(x for x in xs if x < 5))
print(min([2.5, 1]), max([1, 2.5, True]), min([True, 2]), max(["b", "a"]))
print(min(3, 1, 2), max("a", "b"), max([[1, 2], [1, 3]]), min([(2, 1), (1, 9)]))
first = [5, 5.0]
print(max(first), min(first), max(5.0, 5), max(5, 5.0))
