# lists, dicts, sets and instances held in Values: `is` is identity, in lists of lists, copies and slices as well
class Box:
    pass


L1 = [1]
L2 = [1]
D1 = {1: 2}
S1 = {3}
b1 = Box()
vals = [L1, L2, D1, S1, b1, None, False]
for i in range(len(vals)):
    print(i, [vals[i] is vals[j] for j in range(len(vals))])
rows = [[L1, L2], [L2, L1]]
print(rows[0][0] is rows[1][1], rows[0][0] is rows[0][1], rows[0][1] is rows[1][0])
reg = [b1, L1]
reg2 = list(reg)
print(reg[0] is reg2[0], reg[1] is reg2[1], reg[0] is reg2[1])
sl = reg[:1]
print(sl[0] is b1, sl[0] is reg[0])
