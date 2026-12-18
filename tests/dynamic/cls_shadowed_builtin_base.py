class Base:
    tag = "base"


class NS:
    class slice(Base):
        kind = "ast-slice"

    class Index(slice):
        def __init__(self, v):
            self.v = v

    class range(Base):
        kind = "custom-range"

    class SubRange(range):
        pass

    class bool:
        val = 7

    class SubBool(bool):
        pass


idx = NS.Index(42)
sr = NS.SubRange()
sb = NS.SubBool()
print(idx.v, idx.kind, idx.tag, isinstance(idx, NS.slice), issubclass(NS.Index, NS.slice))
print(sr.kind, isinstance(sr, NS.range), issubclass(NS.SubRange, Base))
print(sb.val)
