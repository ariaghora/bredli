# isinstance and type(x).__name__ on values whose type is only known at run time (bool is an int)
vals = [1, 2.5, "s", True, None, [1], {"a": 1}, (1,), 0, False, ""]
for v in vals:
    kinds = []
    if isinstance(v, bool):
        kinds.append("bool")
    if isinstance(v, int):
        kinds.append("int")
    if isinstance(v, float):
        kinds.append("float")
    if isinstance(v, str):
        kinds.append("str")
    if isinstance(v, list):
        kinds.append("list")
    if isinstance(v, dict):
        kinds.append("dict")
    if isinstance(v, tuple):
        kinds.append("tuple")
    if v is None:
        kinds.append("None")
    print(repr(v), type(v).__name__, kinds, isinstance(v, (int, float)), isinstance(v, (list, tuple)))
