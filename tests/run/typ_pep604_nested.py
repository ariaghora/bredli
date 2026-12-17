# PEP 604 unions in nested container and Optional/Union annotations
from typing import Optional, Union

items: list[int | str] = [1, "a"]
table: dict[str, int | None] = {"a": 1, "b": None}
pair: tuple[int | None, str] = (None, "t")
opt_union: Optional[int | str] = None
union_pipe: Union[int | str, None] = 1
nested: list[Optional[int | str]] = [1, None, "a"]
grid: list[list[int | str]] = [[1, "x"], [2, "y"]]


def first_int(xs: list[int | str]) -> int | None:
    for v in xs:
        if isinstance(v, int | str):
            if isinstance(v, int):
                return v
    return None


def lookup(d: dict[str, int | None], key: str) -> int | None:
    if key in d:
        return d[key]
    return None


print(items, table, pair, opt_union, union_pipe)
print(nested, grid, first_int(items), first_int(["a"]), lookup(table, "a"), lookup(table, "z"))
opt_union = 3
print(opt_union)
opt_union = "s"
print(opt_union)
union_pipe = None
union_pipe = "x"
print(union_pipe)
