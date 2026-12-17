# expect-error: method 'fromhex' of a builtin type is not supported
class K:
    def fromhex(self) -> int:
        return 1


vs = [K(), 2.5]
print(vs[1].fromhex('0x1p0'))
