# GC stress test: list[int], boxed list, dict, set, tuple, bytes/bytearray/memoryview slices under churn.
kept_ints: list[int] = [k * 3 for k in range(500)]
kept_dict: dict[str, int] = {"k" + str(k): k * k for k in range(200)}
kept_tup: tuple[int, str, int] = (7, "kept_tuple_payload" * 5, 9)
raw_ba: bytearray = bytearray(b"0123456789abcdefghijklmnopqrstuvwxyz" * 20)
mv: memoryview = memoryview(raw_ba)
mv_slice: memoryview = mv[10:200:3]
mv_rev: memoryview = mv[200:10:-4]

acc: int = 0
for i in range(1200):
    xs: list[int] = [j for j in range(1000)]
    d: dict[int, int] = {j: j + 1 for j in range(60)}
    st: set[int] = {j for j in range(60)}
    t: tuple[int, int] = (xs[-1], len(d) + len(st))
    bs: bytes = bytes(b"abcd" * 200)
    acc += t[0] + t[1] + bs[0]

print(acc)
print(kept_ints[0], kept_ints[250], kept_ints[499])
print(kept_dict["k0"], kept_dict["k100"], kept_dict["k199"])
print(kept_tup[0], len(kept_tup[1]), kept_tup[2])
print(len(mv_slice), mv_slice[0], mv_slice[-1])
print(len(mv_rev), mv_rev[0], mv_rev[-1])
