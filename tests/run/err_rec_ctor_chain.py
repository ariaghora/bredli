# a constructor call that runs a Python __init__ uses two frames in CPython 3.13+: a chain of nested constructors stops after ~500 levels
from typing import Optional


class Node:
    def __init__(self, depth: int) -> None:
        self.child = Node(depth - 1) if depth > 0 else None


def length(n: Optional[Node]) -> int:
    count = 0
    while n is not None:
        count += 1
        n = n.child
    return count


print(length(Node(200)))
print(length(Node(700)))
