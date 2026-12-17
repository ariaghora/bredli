# was tests/reject/val_union_pep604.py: PEP 604 `int | str` parameter and method return
class C:
    def foo(self) -> int | str:
        return 0


def show(x: int | str) -> str:
    return str(x)


print(C().foo())
print(show(1))
