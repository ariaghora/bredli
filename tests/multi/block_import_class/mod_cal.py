# Class with non-constant body statements (comprehension + method call + lambda), like Lib/calendar.py:97.
class Localized:
    items = [f"m{i}" for i in range(1, 4)]
    items.insert(0, "")
    ops = [lambda x, k=k: f"{k}:{x}" for k in range(2)]

    def __init__(self, prefix):
        self.prefix = prefix

    def get(self, idx):
        return self.prefix + self.items[idx]

inst = Localized("v:")
