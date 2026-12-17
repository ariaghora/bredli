vals = [0, 'a', [], None, 2.5, [0]]
for a in vals:
    for b in vals:
        print(repr(a and b), repr(a or b), end=' | ')
    print()
