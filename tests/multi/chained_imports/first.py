print("first init")
import second
from second import G
F = G + 1
def from_second() -> int:
    return second.G + F
