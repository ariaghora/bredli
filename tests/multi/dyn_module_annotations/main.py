# A module whose body runs in its init function (its first import is inside a function) keeps its module variables, annotated or not.
def go() -> int:
    import mod_ann
    return mod_ann.total()


print(go(), go())
print(go() + 1)
