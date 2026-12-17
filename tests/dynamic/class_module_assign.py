# A class attribute __module__ can be stored (CPython: abc.py sets ABCMeta.__module__ = "abc" after importing ABCMeta from _py_abc).
class A:
    pass


A.__module__ = "Z"
print(A.__module__)
