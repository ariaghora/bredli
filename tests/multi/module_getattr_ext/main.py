import dyn_global
from dyn_global import MAGIC
import automod
from automod import PythonLexer, STATIC

print(MAGIC, dyn_global.MAGIC)
print(STATIC, PythonLexer, automod.PythonLexer)

def in_fn():
    from automod import PythonLexer as PL
    from dyn_global import MAGIC as M
    return PL, M

print(in_fn())

try:
    from automod import MissingLexer
except ImportError as e:
    print("missing:", type(e).__name__)
