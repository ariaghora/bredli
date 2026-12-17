# item 7 (run-time changes of classes and names): independent instances
class Box:
    def __init__(self, v: int) -> None:
        self.v = v


a = Box(1)
b = Box(2)
setattr(a, 'tag', 'first')
setattr(b, 'size', 20)
print(hasattr(a, 'tag'), hasattr(a, 'size'))
print(hasattr(b, 'tag'), hasattr(b, 'size'))
print(getattr(a, 'tag'), getattr(b, 'size'))
print(getattr(a, 'size', 'none'), getattr(b, 'tag', 'none'))
