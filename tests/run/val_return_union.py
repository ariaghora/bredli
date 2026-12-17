# item 6 (tagged runtime value): return union
from typing import Union


def classify(n: int) -> Union[int, str, float]:
    if n < 0:
        return 'negative'
    if n == 0:
        return 0
    if n % 2 == 0:
        return n / 2
    return n


for n in [-3, 0, 4, 7]:
    r = classify(n)
    print(n, repr(r), type(r).__name__)
