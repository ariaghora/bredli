# was tests/reject/bm_user_method_isalpha_call.py: a class of the program defines isalpha, and a value of unknown type may be a str.
class K:
    def isalpha(self) -> bool:
        return True


vs = [K(), 'abc', 'ab1', '', 'é世']
print(vs[1].isalpha())
for v in vs:
    print(v.isalpha())
