# method calls on values of unknown type: append, keys, values, items, upper, lower; dispatch with isinstance
objs = [[1], [2, 3], "abc", {"x": 1, "y": 2}]
objs[0].append(9)
objs[1].append(objs[0])
print(objs)
print(objs[2].upper(), objs[2].lower(), "ÀÉ".lower())
print(list(objs[3].keys()), list(objs[3].values()), list(objs[3].items()))
for o in objs:
    if isinstance(o, list):
        o.append(0)
    elif isinstance(o, str):
        print(o.upper())
    elif isinstance(o, dict):
        for k in o.keys():
            print(k)
print(objs)
