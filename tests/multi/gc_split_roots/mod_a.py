# Module A: globals, big ints, strings, dicts, and closures that must survive GC in split builds.
G_LIST = [i * 2 for i in range(200)]
G_DICT = {"key_" + str(i): "val_" + str(i) for i in range(50)}
G_BIG = (1 << 300) + 123456789
G_STR = ("module_a_payload_" * 20)[17:51]


def make_a_closure(prefix):
    items = [prefix]

    def push(x):
        items.append(x)
        return len(items)

    return push


G_CLOSURE = make_a_closure("start")
