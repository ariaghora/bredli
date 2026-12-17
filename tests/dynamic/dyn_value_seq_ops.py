# operators on strs, lists and tuples whose types are only known at run time
vals = ["ab", [1, 2], (3, 4), "cd", [5], (6,)]
print(vals[0] + vals[3], vals[1] + vals[4], vals[2] + vals[5], vals[0] * 2, 3 * vals[1], vals[2] * 2)
print(vals[0] < vals[3], vals[1] < vals[4], vals[2] < vals[5], vals[0] == "ab", vals[1] == [1, 2], vals[2] == (3, 4), vals[1] == vals[2])
print(len(vals[0]), len(vals[1]), len(vals[2]), vals[0][1], vals[1][-1], vals[2][0])
print(vals[0][::-1], vals[1][::-1], vals[2][::-1], vals[0][1:], vals[1][:1], vals[2][1:])
print("a" in vals[0], 2 in vals[1], 4 in vals[2], "z" in vals[0], 9 in vals[1], 5 not in vals[2])
print(vals[0] * 0, vals[1] * 0, vals[2] * -1, vals[0] + vals[0] + vals[3])
s = vals[0]
s += "!"
l = vals[1]
l += [3]
print(s, l, vals[1])
