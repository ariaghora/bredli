# Importing a module with a class that has non-constant body statements inside a block/function.
def load_it(flag):
    if flag:
        import mod_cal
        return mod_cal.inst.get(2), len(mod_cal.Localized.items), mod_cal.Localized.ops[1]("ok")
    return None

print(load_it(True))
