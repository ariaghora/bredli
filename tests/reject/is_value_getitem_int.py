# expect-error: depends on CPython's object caching
class Seq:
    def __getitem__(self, i):
        return i * 1000


s = Seq()
print(s[1] is s[1])
