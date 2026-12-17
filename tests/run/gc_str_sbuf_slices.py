# GC stress test: weak sbuf registry, interior string slices, and str_ncp cache safety across collections.
slices: list[str] = []
for i in range(400):
    s: str = ""
    tag: str = "T" + str(i) + ":"
    for j in range(90):
        s += tag + "0123456789"
    mid: int = len(s) // 2
    slices.append(s[mid:mid + 24])

# Churn >12 MB of dead sbuf buffers and mixed ASCII/non-ASCII strings to trigger multiple GCs
# and test str_ncp cache invalidation on reused addresses.
total_len: int = 0
for i in range(800):
    dead: str = ""
    for j in range(120):
        dead += "abcdefghij"
    total_len += len(dead)
    u: str = "é" * 80
    a: str = "z" * 160
    assert len(u) == 80 and u[40] == "é"
    assert len(a) == 160 and a[159] == "z"

ok: bool = True
for sl in slices:
    if len(sl) != 24:
        ok = False
    for ch in sl:
        if ch not in "T0123456789:":
            ok = False

print(ok, len(slices), total_len)
