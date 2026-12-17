# Case 4: an annotated int parameter receives a str field; warn and behave like python3.
# warning: 11: parameter 'n' of take is int (line 7), but str is passed here [-Wannotation]
class Box:
    def __init__(self, label: str) -> None:
        self.label = label

def take(n: int) -> None:
    print(n)

b = Box("hi")
take(b.label)
