print("start")


def use_a() -> int:
    import inert_a
    return inert_a.get()


def use_from() -> int:
    from inert_a import Box, VALUE
    return Box(VALUE).double()


def use_alias() -> str:
    import inert_b as bee
    return bee.name() + str(bee.LIMIT)


class K:
    def m(self) -> int:
        import inert_a
        return inert_a.VALUE


def nested() -> int:
    def inner() -> int:
        from inert_b import LIMIT as L
        return L
    return inner()


def unreachable() -> int:
    # never called: a function the program cannot reach is not compiled, so these imports are not looked up
    import module_that_does_not_exist
    import zlib
    return 0


print(use_a(), use_a())
print(use_from())
print(use_alias())
print(K().m())
print(nested())
print("end")
