import sys

x = "global"


class A:
    if len(sys.argv) > 9:
        q = "class"
    else:
        q = "other"
    y = x
    for i in range(3):
        z = i * 2
    try:
        w = 1 // 0
    except ZeroDivisionError:
        w = -1
    assert y == "global"
    tmp = [1, 2]
    del tmp

    def m(self):
        return self.y, self.z, self.w


print(A.q, A.y, A.z, A.w, A.i, hasattr(A, "tmp"), A().m())
print(sorted(k for k in A.__dict__ if not k.startswith("__")))
