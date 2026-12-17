# Annotated variable conflicts: Optional[int] receiving str, Union[int, str] reassigned float.
# warning: 6: x is declared Optional[int] at line 6, but str is assigned here [-Wannotation]
# warning: 8: y is declared Union[int, str] at line 7, but float is assigned here [-Wannotation]
from typing import Optional, Union

x: Optional[int] = "bad"
y: Union[int, str] = 1
y = 2.5
print(x, y)
