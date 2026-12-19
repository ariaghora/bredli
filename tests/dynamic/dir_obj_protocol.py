# Differential test for 1-arg dir(obj) on instances, classes, builtins, modules, and __dir__ protocol
import sys


class Base:
    b_attr = 1

    def b_meth(self) -> int:
        return 1


class Child(Base):
    c_attr = 2

    def __init__(self) -> None:
        self.inst_x = 10

    def c_meth(self) -> int:
        return 2


class CustomDir:
    def __dir__(self) -> list[str]:
        return ["zebra", "alpha", "mid"]


class SuperDir(Base):
    def __dir__(self) -> list[str]:
        res = list(super().__dir__())
        res.append("extra_from_super")
        return res


c = Child()
dc = dir(c)
print("inst_has:", "inst_x" in dc, "c_attr" in dc, "b_attr" in dc, "c_meth" in dc, "b_meth" in dc)
print("inst_sorted:", dc == sorted(dc))

dcls = dir(Child)
print("cls_has:", "c_attr" in dcls, "b_attr" in dcls, "c_meth" in dcls, "inst_x" in dcls)
print("cls_sorted:", dcls == sorted(dcls))

print("custom_dir:", dir(CustomDir()))
sd = dir(SuperDir())
print("super_dir:", "b_attr" in sd, "extra_from_super" in sd, sd == sorted(sd))

print("str_upper:", "upper" in dir("hi"), "split" in dir("hi"))
print("list_append:", "append" in dir([]), "sort" in dir([]))
print("dict_get:", "get" in dir({}), "items" in dir({}))
print("sys_path:", "path" in dir(sys), "modules" in dir(sys))
