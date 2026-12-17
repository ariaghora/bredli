# moved from tests/reject/missing_return_annotation.py (the return type is inferred now; mypy --strict wants an annotation)
def f(x: int):
    return x + 1


print(f(1))
