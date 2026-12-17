# was tests/reject/bm_getattr_const_isdigit.py (a builtin method read by a constant name through a value of unknown type, a class
# of the program defines the same name). Now isdigit is implemented; the bound method is called instead of printed (its repr has an address).
class K:
    def isdigit(self) -> bool:
        return True


vs = [K(), '12', 'a1', '']
for v in vs:
    print(getattr(v, 'isdigit')())
print(hasattr(vs[1], 'isdigit'), hasattr(5, 'isdigit'), hasattr(vs[0], 'isdigit'))
