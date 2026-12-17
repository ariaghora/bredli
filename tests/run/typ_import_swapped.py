# the import lists the two names in the other order and the names are used inside nested annotations
from typing import Union, Optional


def pick(flag: bool, a: Union[int, str]) -> Optional[Union[int, str]]:
    if flag:
        return a
    return None


print(pick(True, 1), pick(False, 1), pick(True, "s"), pick(False, "s"))
items: list[Optional[Union[int, str]]] = [pick(True, 4), pick(False, 4), pick(True, "z")]
print(items)
