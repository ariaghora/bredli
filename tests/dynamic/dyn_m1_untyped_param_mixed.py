# moved from tests/reject/untyped_param_mixed.py (unannotated parameters are item 4)
def add(a: int, b) -> int:
    return a + b


print(add(1, 2))
