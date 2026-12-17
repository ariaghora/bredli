# A name that a nested function declares `nonlocal` and that a function nested inside it captures again must stay the cell of its real
# owner (an earlier build made the middle function a second owner: NameError: cannot access free variable).
def deep():
    a = 1
    def l1():
        b = 2
        def l2():
            nonlocal a
            a += 1
            c = 3
            def l3():
                nonlocal b, c
                b += a
                c += b
                return a, b, c
            return l3()
        return l2()
    return l1()


print(deep())


def two_levels():
    a = 1
    def l2():
        nonlocal a
        a += 1
        def l3():
            return a
        return l3()
    return l2()


print(two_levels())


def rebind_after_capture():
    a = 1
    def l1():
        def l2():
            nonlocal a
            def l3():
                return a
            r1 = l3()
            a = 5
            return r1, l3(), a
        return l2()
    return l1(), a


print(rebind_after_capture())


def both_nonlocal():
    a = 1
    def l1():
        def l2():
            nonlocal a
            a += 1
            def l3():
                nonlocal a
                a += 5
                return a
            return l3()
        return l2()
    return l1(), a


print(both_nonlocal())


g = 10


def via_global():
    global g
    def inner():
        return g
    g += 1
    return inner()


print(via_global(), g)


def outer():
    x = 0
    def mid():
        nonlocal x
        x += 1
        def low():
            nonlocal x
            x += 10
            return x
        y = low()
        x += 100
        return y, x
    r = mid()
    return r, x


print(outer())
