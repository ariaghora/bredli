# Set stores: add, update and |= all warn and widen.
# warning: 6: s is declared set[int] at line 5, but str is added here [-Wannotation]
# warning: 8: s is declared set[int] at line 5, but str is added here [-Wannotation]
# warning: 10: s is declared set[int] at line 5, but str is added here [-Wannotation]
s: set[int] = {1}
s.add("a")
print(sorted(s, key=str))
s.update(["b"])
print(sorted(s, key=str))
s |= {"c"}
print(sorted(s, key=str))
print("a" in s, "b" in s, "c" in s)
ys = sorted(s, key=str)
z: int = ys[1]
print(z)
