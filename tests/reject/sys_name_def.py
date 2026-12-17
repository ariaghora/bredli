# expect-error: cannot define function 'sys'
import sys


def sys() -> int:
    return 1
