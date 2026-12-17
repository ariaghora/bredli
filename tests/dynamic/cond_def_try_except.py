try:
    from posix import splitroot_missing as pick
except ImportError:
    def pick(p):
        return p


print(pick(1))
