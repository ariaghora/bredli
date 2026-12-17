# item 6 (tagged runtime value): isinstance narrow
items = [1, 2.5, 'ab', [1, 2, 3], True, None, 'cd', 4, 0.5, [9], False]
ints = 0
floats = 0.0
text = ''
lens = 0
bools = 0
nones = 0
for x in items:
    if isinstance(x, bool):
        bools += 1
    elif isinstance(x, int):
        ints += x
    elif isinstance(x, float):
        floats += x
    elif isinstance(x, str):
        text += x
    elif isinstance(x, list):
        lens += len(x)
    elif x is None:
        nones += 1
print(ints, floats, text, lens, bools, nones)
