print("ca start")
EARLY = 5
import cb
A_VALUE = 1


def a_func(n: int) -> int:
    return n * 2


print("ca end", cb.late())
