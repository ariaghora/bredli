# before its class statement the class name is not a global: KeyError
print(globals()['K'])
class K:
    pass
