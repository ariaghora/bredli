# Contradictions in a literal or comprehension at the annotation warn and widen the declared container.
# warning: 7: xs is declared list[int] at line 7, but list[Union[int, str]] is assigned here [-Wannotation]
# warning: 9: ys is declared list[int] at line 9, but list[str] is assigned here [-Wannotation]
# warning: 11: d is declared dict[str, int] at line 11, but dict[str, str] is assigned here [-Wannotation]
# warning: 13: t is declared tuple[int, str] at line 13, but tuple[str, int] is assigned here [-Wannotation]
# warning: 15: st is declared set[int] at line 15, but set[str] is assigned here [-Wannotation]
xs: list[int] = [1, "a"]
print(xs)
ys: list[int] = [str(i) for i in range(2)]
print(ys)
d: dict[str, int] = {"a": "x"}
print(d)
t: tuple[int, str] = ("a", 1)
print(t)
st: set[int] = {"a"}
print(sorted(st, key=str))
n: int = xs[1]
print(n)
m: int = ys[0]
print(m)
v: int = d["a"]
print(v)
w: int = t[0]
print(w)
