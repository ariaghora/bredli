# constant defaults on unannotated parameters: int, negative, float, str, bool and None
def scale(x, k=2):
    return x * k


def greet(name="you", punct="!"):
    return "hi " + name + punct


def offset(x, d=-1, f=1.5, ok=True, nothing=None):
    return [x + d, x * f, ok, nothing]


print(scale(5), scale(5, 3), scale(2.5), scale("ab"), scale("ab", 3))
print(greet(), greet("bob"), greet("al", "?"))
print(offset(10))
print(offset(10, 5, 2.0, False, "n"))
print(offset(1.5, 0))
