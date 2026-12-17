# was tests/reject/typ_union_bad_member.py: `set` is a supported type now, so it can be a Union member
from typing import Union
x: Union[int, set] = 1
print(x)
x = {1, 2}
print(x)
