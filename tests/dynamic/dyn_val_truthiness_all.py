vals = [0, 1, '', 'x', [], [0], None, 0.0, 2.5, {}, (), (1,)]
for v in vals:
    print(repr(v), not v, v or 'dflt', v and 'yes', 1 if v else 2)
