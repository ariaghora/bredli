# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
import math

MAX: int = 9223372036854775807
MIN: int = -9223372036854775807 - 1


def edges(mx: int, mn: int, one: int, two: int) -> None:
    try:
        print(mx + one)
    except OverflowError:
        print("add")
    try:
        print(mn - one)
    except OverflowError:
        print("sub")
    try:
        print(mn * -one)
    except OverflowError:
        print("mul min*-1")
    try:
        print(mx * two)
    except OverflowError:
        print("mul max*2")
    try:
        print((one << 32) * (one << 31))
    except OverflowError:
        print("mul 2**32*2**31")
    try:
        print(3037000500 * 3037000500)
    except OverflowError:
        print("mul 3037000500**2")
    try:
        print((-(one << 31)) * (-(one << 32)))
    except OverflowError:
        print("mul -2**31*-2**32")
    try:
        print(-mn)
    except OverflowError:
        print("neg")
    try:
        print(abs(mn))
    except OverflowError:
        print("abs")
    try:
        print(mn // -one)
    except OverflowError:
        print("floordiv")
    try:
        print(one << 63)
    except OverflowError:
        print("shl 1<<63")
    try:
        print(3 << 62)
    except OverflowError:
        print("shl 3<<62")
    try:
        print(mx << one)
    except OverflowError:
        print("shl max<<1")
    try:
        print(-two << 63)
    except OverflowError:
        print("shl -2<<63")
    try:
        print(one << 64)
    except OverflowError:
        print("shl 1<<64")
    for e in range(62, 65):
        try:
            print(two ** e)
        except OverflowError:
            print("pow", e)
    try:
        print(math.factorial(21))
    except OverflowError:
        print("factorial")
    try:
        print(math.comb(67, 33))
    except OverflowError:
        print("comb")
    try:
        print(math.comb(mx, 2))
    except OverflowError:
        print("comb max,2")
    try:
        print(math.perm(21, 21))
    except OverflowError:
        print("perm")
    try:
        print(math.lcm(mx, mx - one))
    except OverflowError:
        print("lcm")
    try:
        print(math.lcm(mn))
    except OverflowError:
        print("lcm min")
    try:
        print(sum([mx, one]))
    except OverflowError:
        print("sum")
    s = mx - one
    try:
        s += two
        print(s)
    except OverflowError:
        print("augmented")
    try:
        for i, x in enumerate([one, two, 3], mx):
            print(i)
    except OverflowError:
        print("enumerate")


edges(MAX, MIN, 1, 2)
