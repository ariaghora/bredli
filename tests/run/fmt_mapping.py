# printf-style formatting with a dict: %(name)s keys, flags and width after the key
from typing import Union

d: dict[str, Union[int, str, float]] = {"name": "canopy", "n": 3, "x": 3.14159, "": "empty key", "a b": 1, "a(b)": 2}
print("%(name)s has %(n)d parts" % d)
print("%(x)8.3f|%(x)-8.1f|%(n)05d" % d)
print("%(n)s %(n)s %(name)r" % d)
print("%()s|%(a b)s|%(a(b))s" % d)
print("%(n)+d %(n)x %(n)#o %(n)c" % d)
no_keys: str = "no keys here"
print(no_keys % d)
print("100%% %(n)d%%" % d)
one: dict[str, int] = {"k": 1}
print("%s" % one)
mixed: str = "%s %(k)s"
print(mixed % one)
print("%(k)s" % {"k": [1, 2]})
print("%(k)s" % {"k": (1, 2)})
print("%(k)s%(k)s" % {"k": None})
empty: dict[str, int] = {}
nothing: str = "empty dict"
print(nothing % empty)
