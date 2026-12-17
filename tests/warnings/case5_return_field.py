# Case 5: a function declared -> int returns a str field; warn and behave like python3.
# warning: 8: get is declared to return int (line 7), but str is returned here [-Wannotation]
class Box:
    def __init__(self, label: str) -> None:
        self.label = label

def get() -> int:
    return b.label

b = Box("hi")
print(get())
