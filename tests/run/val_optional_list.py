# item 6 (tagged runtime value): optional list
from typing import Optional

items: list[Optional[int]] = [1, None, 3, None, 5]
total = 0
nones = 0
for it in items:
    if it is None:
        nones += 1
    else:
        total += it
print(total, nones, len(items))
items[1] = 10
items.append(None)
print(items)
