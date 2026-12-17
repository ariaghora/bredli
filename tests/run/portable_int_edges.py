# int64 edge values through the checked integer operations (+ - * // % abs, negation, shifts): every result here fits in 64 bits,
# so python3 and the binary print the same numbers; the overflowing neighbours are in tests/runtime_errors/portable_overflow_edges.py
MAX: int = 9223372036854775807
MIN: int = -9223372036854775807 - 1


def add_sub(mx: int, mn: int, one: int) -> None:
    print(mx + 0, mx + mn, mn + mx, mn + one, (mx - one) + one, mx + (-one), mn - (-one), mx - mx, mn - mn)
    print(mx - one, mn - 0, 0 - mx, (0 - one) - mx, (-one) - mx, mx - (mx - one), mn - (mn + one), mx - (-one + one))


def mul(mx: int, mn: int, one: int) -> None:
    print(mx * one, mx * (-one), mn * one, one * mn, mn * 0, 0 * mn, (mx // 3) * 3, mx * 0)
    print(3037000499 * 3037000499, (one << 31) * (one << 31), (-(one << 32)) * (one << 31), (one << 32) * (-(one << 31)))
    print(4294967296 * 2147483647, -4294967296 * 2147483648, (-(one << 31)) * (one << 31), 2147483647 * 4294967298 // 2)
    print(3037000500 * 3037000499, -3037000500 * 3037000499, 3037000499 * -3037000500, 1000000007 * 9223371, 99999999999 * 92233720)
    print(-9223372036854775807 * one, 9223372036854775807 * -one, 4611686018427387903 * 2, -4611686018427387904 * 2, 2 * -4611686018427387904)


def floordiv_mod(mx: int, mn: int, one: int) -> None:
    print(mx // one, mx // -one, mn // one, mn // 2, mn // -2, mn // mx, mx // mn, mn // mn, mx // mx, mn // 7, mn // -7, mx // -7)
    print(mx % 7, mn % 7, mn % -7, mx % -7, mx % mn, mn % mx, mn % -one, mn % one, mx % mx, mn % mn, mx % -mx, mn % (mx - 1))


def abs_neg(mx: int, mn: int, one: int) -> None:
    print(abs(mx), abs(mn + one), abs(-mx), abs(mx - mx), -mx, -(mn + one), -(-mx), -(mx - mx), -(-(mn + one)), abs(mn + 2))


def shifts(mx: int, mn: int, one: int) -> None:
    print(one << 62, 3 << 61, 7 << 60, (-one) << 63, (-one) << 62, (-3) << 61, 0 << 100, mx << 0, mn << 0, 1073741824 << 32, -2 << 62)
    print(mx >> 62, mx >> 63, mx >> 64, mx >> 100, mn >> 63, mn >> 64, mn >> 100, mn >> 1, mn >> 62, (mn + one) >> 1, mx >> 0, mn >> 0, (-one) >> 5)
    s = mx
    for i in range(70):
        s = s >> one
        print(i, s, mn >> i, (-3) >> i, (one << 61) >> i)
        if s == 0:
            break


def accumulate(mx: int, mn: int, one: int) -> None:
    s = mn
    step = mx // 10
    for i in range(10):
        s += step
        print(s, end=' ')
    print()
    p = one
    for i in range(62):
        p *= 2
    print(p, -p, p - 1 + p, -p - p, p // 3, -p // 3, p % 1000003)
    q = mx
    for i in range(5):
        q -= mx // 5
        print(q, end=' ')
    print()


add_sub(MAX, MIN, 1)
mul(MAX, MIN, 1)
floordiv_mod(MAX, MIN, 1)
abs_neg(MAX, MIN, 1)
shifts(MAX, MIN, 1)
accumulate(MAX, MIN, 1)
