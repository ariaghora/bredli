import os


class DynamicTarget:
    def __init__(self, x: int) -> None:
        self.x = x

    def alpha(self) -> int:
        return self.x + 1

    def beta(self) -> int:
        return self.x + 2

    def gamma(self) -> int:
        return self.x + 3


obj = DynamicTarget(10)
for nm in ["alpha", "beta", "gamma", "missing"]:
    h = hasattr(obj, nm)
    if h:
        print(nm, h, getattr(obj, nm)())
    else:
        print(nm, h, getattr(obj, nm, -1))

k_name = "be" + "ta"
setattr(obj, k_name, 99)
print("after setattr:", getattr(obj, k_name))
delattr(obj, k_name)
print("after delattr:", getattr(obj, k_name)())

# Class __dict__ inspection must preserve every method on reachable classes
keys = sorted(k for k in DynamicTarget.__dict__ if not k.startswith("__"))
print("dict keys:", keys)
print("via __dict__:", DynamicTarget.__dict__["gamma"](obj))
print("os.sep non-empty:", len(os.sep) > 0)
