# 0-argument dir() across module, function, and class scopes.
ALPHA = 1
BETA = 2

mod_names_early = [n for n in dir() if n.isupper() and not n.startswith("_")]
GAMMA = 3
mod_names_late = [n for n in dir() if n.isupper() and not n.startswith("_")]
print("early:", mod_names_early)
print("late:", mod_names_late)

# Module-level generator expression (as in Lib/pickle.py:189)
exported = []
exported.extend(x for x in dir() if x.isupper() and not x.startswith("_"))
print("genexp:", exported)

def func_scope(p, q=2):
    a = 10
    if p:
        b = 20
    res = dir()
    c = 30
    return res

print("func True:", func_scope(True))
print("func False:", func_scope(False))

class ClassScope:
    x = 1
    names_mid = [n for n in dir() if not n.startswith("_")]
    y = 2
    names_end = [n for n in dir() if not n.startswith("_")]

print("cls mid:", ClassScope.names_mid)
print("cls end:", ClassScope.names_end)
