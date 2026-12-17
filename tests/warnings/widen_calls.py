# Mismatched constructor, method and keyword arguments all warn and behave like python3.
# warning: 16: parameter 'name' of P.__init__ is str (line 9), but int is passed here [-Wannotation]
# warning: 16: parameter 'age' of P.__init__ is int (line 9), but str is passed here [-Wannotation]
# warning: 17: parameter 'tag' of P.show is str (line 12), but int is passed here [-Wannotation]
# warning: 17: parameter 'n' of P.show is int (line 12), but str is passed here [-Wannotation]
# warning: 24: parameter 'a' of f is int (line 20), but str is passed here [-Wannotation]
# warning: 24: parameter 'b' of f is str (line 20), but int is passed here [-Wannotation]
class P:
    def __init__(self, name: str, age: int) -> None:
        print(name, age)

    def show(self, tag: str, n: int) -> None:
        print(tag, n)


p = P(1, "x")
p.show(5, "z")


def f(a: int, b: str) -> None:
    print(a, b)


f(a="x", b=2)
