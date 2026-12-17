# -Wmixed: an untyped field that starts int and is later assigned str.
# flag: -Wmixed
# warning: 9: field Box.v holds int and str, so it is stored as a tagged value and access is slower [-Wmixed]
class Box:
    def __init__(self) -> None:
        self.v = 1

b = Box()
b.v = "x"
print(b.v)
