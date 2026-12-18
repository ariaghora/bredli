class Grid:
    def __init__(self) -> None:
        self.log: list[str] = []
        self.store: dict[tuple[object, ...], object] = {}

    def __getitem__(self, key: object) -> object:
        self.log.append("get:" + repr(key))
        return self.store.get(key, "miss")

    def __setitem__(self, key: object, val: object) -> None:
        self.log.append("set:" + repr(key) + "=" + repr(val))
        self.store[key] = val

    def __delitem__(self, key: object) -> None:
        self.log.append("del:" + repr(key))
        del self.store[key]


g = Grid()
g[:, 0] = 42
g[1:3, ::2] = "ok"
print(g[:, 0])
print(g[1:3, ::2])
print(g[0, 1:5:2])
del g[:, 0]
print(g[:, 0])
print(g.log)

d: dict[object, str] = {}
d[slice(None, None, None), 0] = "dict-hit"
print(d[:, 0])

xs = [[1, 2], [3, 4]]
try:
    _ = xs[0:1, 0]
except TypeError as e:
    print("list-err:", e)
