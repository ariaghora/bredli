# item 7 (run-time changes of classes and names): computed missing (error exit)
class Rec:
    pass


r = Rec()
setattr(r, 'a' + '1', 5)
print(getattr(r, 'a1'))
print(getattr(r, 'a' + '2'))
