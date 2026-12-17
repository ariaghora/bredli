# expect-error: cannot declare parameter 'sys'
import sys


def f(sys: int) -> int:
    return sys


print(f(1))
