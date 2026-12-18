# PEP 3135 implicit __class__ cell, Ellipsis in class body, and 0-arg def in class body

class EllipsisExc(Exception):
    ...

try:
    raise EllipsisExc("boom")
except EllipsisExc as e:
    print("ellipsis_exc:", str(e))

class StaticCls:
    def who(self):
        return __class__.__name__
    def via_lambda(self):
        return (lambda: __class__.__name__)()

class SubStatic(StaticCls):
    pass

print("static_who:", StaticCls().who(), SubStatic().who())
print("static_lambda:", StaticCls().via_lambda(), SubStatic().via_lambda())

def make_rt_cls():
    class LocalCls:
        def who(self):
            return __class__.__name__
        def check_is(self):
            return __class__ is LocalCls
    return LocalCls

LC = make_rt_cls()
print("local_cls:", LC().who(), LC().check_is())

class ZeroArgHolder:
    def helper():
        return 123

print("zero_arg:", ZeroArgHolder.helper())
