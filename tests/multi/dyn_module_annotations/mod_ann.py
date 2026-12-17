print("mod_ann body")
count: int = 3
names: list[int] = [1, 2]
label: str
if count > 2:
    extra: int = count * 2


def total() -> int:
    return count + len(names) + extra
