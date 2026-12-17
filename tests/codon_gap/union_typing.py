# codon_gap: typing.Union / Optional annotations and a list of a union type
from typing import Optional, Union


def describe(x: Union[int, str]) -> str:
    if isinstance(x, int):
        return 'int ' + str(x)
    return 'str ' + x


def first_or_none(xs: list, flag: bool) -> Optional[int]:
    if flag and len(xs) > 0:
        return xs[0]
    return None


vals: list[Union[int, str]] = [1, 'a', 2, 'b']
for v in vals:
    print(describe(v))
print(first_or_none([7, 8], True), first_or_none([], True), first_or_none([7], False))
