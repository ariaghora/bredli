# Differential test for itertools.batched(iterable, n, *, strict=False)
import itertools

print("basic:", list(itertools.batched("ABCDEFG", 3)))
print("exact:", list(itertools.batched([1, 2, 3, 4], 2)))
print("empty:", list(itertools.batched([], 3)))
print("n1:", list(itertools.batched((10, 20, 30), 1)))
print("strict_ok:", list(itertools.batched(range(6), 2, strict=True)))
print("strict_empty:", list(itertools.batched((), 4, strict=True)))
print("gen:", list(itertools.batched((x * x for x in range(5)), 2)))

for label, fn in [
    ("strict_incomplete", lambda: list(itertools.batched("ABCDE", 2, strict=True))),
    ("n_zero", lambda: list(itertools.batched("ABC", 0))),
    ("n_neg", lambda: list(itertools.batched("ABC", -2))),
    ("n_float", lambda: list(itertools.batched("ABC", 2.0))),  # type: ignore[arg-type]
]:
    try:
        fn()
        print(label, "NO_ERR")
    except Exception as e:
        print(label, type(e).__name__, str(e))

try:
    list(itertools.batched("ABC", 2, True))  # type: ignore[call-arg]
    print("pos_strict NO_ERR")
except TypeError:
    print("pos_strict TypeError")
