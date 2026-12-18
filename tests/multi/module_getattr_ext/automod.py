# Module replacing itself in sys.modules[__name__] with a ModuleType subclass (like pygments.lexers).
import sys
import types

STATIC = "hello"

class _AutoModule(types.ModuleType):
    def __getattr__(self, name):
        if name == "PythonLexer":
            return "FakePythonLexer"
        raise AttributeError(name)

oldmod = sys.modules[__name__]
newmod = _AutoModule(__name__)
newmod.__dict__.update(oldmod.__dict__)
sys.modules[__name__] = newmod
