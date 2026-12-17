# only Union is imported from typing; the name is used in an annotation of a variable and of a function
from typing import Union

x: Union[int, str] = 3
print(x)
x = "three"
print(x)


def f(a: Union[int, str]) -> Union[int, str]:
    return a


print(f(1), f("b"))
