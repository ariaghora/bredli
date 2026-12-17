# Container parameters of a method and a constructor: the typed store warns and widens the caller's list.
# warning: 6: parameter 'a' of B.add is declared list[int] at line 5, but str is appended here [-Wannotation]
# warning: 8: parameter 'a' of B.__init__ is declared list[int] at line 7, but str is appended here [-Wannotation]
class B:
    def add(self, a: list[int]) -> None:
        a.append("s")
    def __init__(self, a: list[int]) -> None:
        a.append("t")

xs: list[int] = [1]
B().add(xs)
B(xs)
print(xs)
y: int = xs[2]
print(y)
