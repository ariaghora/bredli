class Base:
    tag = "base"


class slice(Base):
    kind = "ast-slice"


class Index(slice):
    def __init__(self, v):
        self.v = v


class range(Base):
    kind = "custom-range"


class SubRange(range):
    pass


def make_local():
    class bool:
        val = 7

    class SubBool(bool):
        pass

    return SubBool()


idx = Index(42)
sr = SubRange()
sb = make_local()
print(idx.v, idx.kind, idx.tag, isinstance(idx, slice), issubclass(Index, slice))
print(sr.kind, isinstance(sr, range), issubclass(SubRange, Base))
print(sb.val)
