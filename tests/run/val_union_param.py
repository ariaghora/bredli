# item 6 (tagged runtime value): union param
from typing import Optional, Union


def describe(x: Union[int, str]) -> str:
    if isinstance(x, int):
        return 'int ' + str(x + 1)
    return 'str ' + x.upper()


def maybe(x: Optional[int]) -> int:
    if x is None:
        return -1
    return x * 2


def pick(flag: bool) -> Union[int, str]:
    if flag:
        return 7
    return 'seven'


print(describe(3), describe('ab'))
print(maybe(None), maybe(5))
for f in [True, False]:
    r = pick(f)
    if isinstance(r, int):
        print('int', r + 1)
    else:
        print('str', r + '!')
