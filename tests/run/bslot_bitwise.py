# &, |, ^ between bool-holding int slots give a bool; with an int they give an int; >> gives an int
t: int = True
f: int = False
t2: int = True
n: int = 5
print(t & t2, t & f, f & f, f & t)
print(t | t2, t | f, f | f, f | t)
print(t ^ t2, t ^ f, f ^ f, f ^ t)
print(t & n, n & t, f & n, t | n, n | t, f | n, t ^ n, n ^ t, f ^ n)
print(t & 2, t | 2, t ^ 2, f | 2, True & False, True | 2, False ^ True, True & 3)
print(t >> 0, t >> 1, f >> 3, n >> t, 8 >> t, t >> t, -t >> 5)
print(t << 2, t << t)
x: int = t & f
y: int = t | f
z: int = t ^ t2
w: int = t & n
print(x, y, z, w)
print(str(t & f), str(t | n), (t & f) + 1, (t | f) + 1)
print(t & (n > 3), (n > 3) | f, (n > 3) ^ t)
print(-1 & t, -1 | f, -1 ^ t)
print((t & f) | t, (t | f) & t2, (t ^ t2) ^ t)
print(t & True, f | False, t ^ True, f ^ True)
