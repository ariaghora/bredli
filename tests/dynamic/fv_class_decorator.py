registry = []


def register(c):
    registry.append(c.__name__)
    return c


@register
class A:
    pass


def tag(label):
    def deco(c):
        c.label = label
        return c

    return deco


@tag("b")
@register
class B:
    pass


print(A, registry, B.label)
