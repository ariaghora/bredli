# sys.argv used inside functions
# args: p q
import sys


def argc() -> int:
    return len(sys.argv)


def tail_count() -> int:
    rest = sys.argv[1:]
    return len(rest)


def second() -> str:
    return sys.argv[2]


print(argc())
print(tail_count())
print(second())
print(argc() + tail_count())
