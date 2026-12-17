# NotImplemented prints and reprs as itself, also through builtins
import builtins

print(NotImplemented, repr(NotImplemented), [NotImplemented], builtins.NotImplemented, str(NotImplemented), type(NotImplemented).__name__)
print(builtins.abs(-3), builtins.len('abc'), builtins.repr('x'), builtins.ord('a'), builtins.chr(97), builtins.str is str, builtins.Ellipsis)
