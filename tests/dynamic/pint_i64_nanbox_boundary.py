# Targeted regression suite for Wave 2C decoupled 64-bit rt_pint <-> 8-byte NaN-boxed rt_val:
# - Full 64-bit inline rt_pint arithmetic across +/-2^47, +/-2^48, +/-2^62, INT64_MIN/MAX, +/-2^63+/-1
# - RT_LIST_INT (list[int]) append/set/insert/pop and specialized `for x in xs: s += x` fast path
# - rt_pint <-> rt_val boxing/unboxing roundtrips, dict keys, equality & hashing
# - range() and enumerate() across 48-bit and 64-bit boundaries
# - Conservative stack/global GC retention of live rt_pint holding rt_big under -O2

import gc
import math


G_BIG_POS: int = (1 << 80) + 1234567890123456789
G_BIG_NEG: int = -((1 << 80) + 9876543210987654321)
G_I64_MID: int = (1 << 55) + 42


def add_typed(a: int, b: int) -> int:
    return a + b


def sub_typed(a: int, b: int) -> int:
    return a - b


def mul_typed(a: int, b: int) -> int:
    return a * b


def fdiv_typed(a: int, b: int) -> int:
    return a // b


def mod_typed(a: int, b: int) -> int:
    return a % b


def pow_typed(a: int, b: int) -> int:
    return a ** b


def shl_typed(a: int, b: int) -> int:
    return a << b


def shr_typed(a: int, b: int) -> int:
    return a >> b


def bit_mix_typed(a: int, b: int) -> tuple[int, int, int, int]:
    return (a & b, a | b, a ^ b, ~a)


def neg_abs_typed(a: int) -> tuple[int, int]:
    return (-a, abs(a))


def lcg_step(x: int) -> int:
    return (x * 1103515245 + 12345) % 2147483648


def unbox_int(v: object) -> int:
    if isinstance(v, int):
        return v
    raise TypeError("expected int")


def box_int(x: int) -> object:
    return x


def test_pint_64bit_boundaries() -> None:
    i47_max: int = (1 << 47) - 1
    i47_min: int = -(1 << 47)
    i48: int = 1 << 48
    i62: int = 1 << 62
    i64_max: int = (1 << 63) - 1
    i64_min: int = -(1 << 63)

    # Crossing 48-bit inline boundary inside 64-bit rt_pint
    assert add_typed(i47_max, 1) == 1 << 47
    assert sub_typed(i47_min, 1) == -(1 << 47) - 1
    assert mul_typed(i48, 1 << 14) == i62
    assert add_typed(i62, i62 - 1) == i64_max
    assert sub_typed(-i62, i62) == i64_min

    # Crossing 64-bit boundary into rt_big and back
    big_over: int = add_typed(i64_max, 1)
    big_under: int = sub_typed(i64_min, 1)
    assert big_over == 1 << 63
    assert big_under == -(1 << 63) - 1
    assert sub_typed(big_over, 1) == i64_max
    assert add_typed(big_under, 1) == i64_min

    # Unary neg / abs / invert / div / mod on INT64_MIN and INT64_MAX
    assert neg_abs_typed(i64_min) == (1 << 63, 1 << 63)
    assert neg_abs_typed(i64_max) == (-(1 << 63) + 1, (1 << 63) - 1)
    assert neg_abs_typed(i47_min) == (1 << 47, 1 << 47)
    assert fdiv_typed(i64_min, -1) == 1 << 63
    assert mod_typed(i64_min, -1) == 0
    assert fdiv_typed(i64_min, 2) == -(1 << 62)
    assert mod_typed(i64_min, 3) == 1
    assert fdiv_typed(i64_max, -3) == -((1 << 63) // 3) - 1
    assert mod_typed(i64_max, -3) == -2
    assert mul_typed(i64_min, -1) == 1 << 63
    assert mul_typed(i64_max, 2) == (1 << 64) - 2
    assert mul_typed(i64_min, 2) == -(1 << 64)

    # Shifts and bitwise ops across 48-bit and 64-bit boundaries
    assert shl_typed(1, 47) == 1 << 47
    assert shl_typed(1, 62) == 1 << 62
    assert shl_typed(1, 63) == 1 << 63
    assert shl_typed(-1, 63) == i64_min
    assert shl_typed(-1, 64) == -(1 << 64)
    assert shr_typed(i64_min, 1) == -(1 << 62)
    assert shr_typed(i64_min, 63) == -1
    assert shr_typed(i64_max, 62) == 1
    assert shr_typed(big_over, 1) == 1 << 62
    assert shr_typed(big_under, 1) == -(1 << 62) - 1
    assert bit_mix_typed(i64_max, i64_min) == (0, -1, -1, i64_min)
    assert bit_mix_typed(i47_max, 1 << 47) == (0, (1 << 48) - 1, (1 << 48) - 1, i47_min)
    assert bit_mix_typed(big_over, i64_max) == (0, (1 << 64) - 1, (1 << 64) - 1, -(1 << 63) - 1)
    assert pow_typed(2, 62) == 1 << 62
    assert pow_typed(2, 63) == 1 << 63
    assert pow_typed(-2, 63) == i64_min
    assert pow_typed(3, 40) == 12157665459056928801

    # Tight 61-62-bit LCG (micro_int_checks pattern)
    x: int = 123456789
    for _ in range(1000):
        x = lcg_step(x)
    assert x == 1236085997

    # Ordered boundary comparisons across inline48 / inline64 / rt_big
    pts: list[int] = [
        -(1 << 90),
        i64_min - 1,
        i64_min,
        i64_min + 1,
        -i62,
        -i48,
        i47_min - 1,
        i47_min,
        i47_min + 1,
        -1,
        0,
        1,
        i47_max - 1,
        i47_max,
        i47_max + 1,
        i48,
        i62,
        i64_max - 1,
        i64_max,
        i64_max + 1,
        1 << 90,
    ]
    for i in range(len(pts)):
        a: int = pts[i]
        for j in range(len(pts)):
            b: int = pts[j]
            assert (a == b) == (i == j)
            assert (a != b) == (i != j)
            assert (a < b) == (i < j)
            assert (a <= b) == (i <= j)
            assert (a > b) == (i > j)
            assert (a >= b) == (i >= j)

    # Float interop & math functions near 64-bit boundaries
    assert (1 << 50) / 2 == float(1 << 49)
    assert (1 << 63) == float(1 << 63)
    assert (-(1 << 63)) == float(-(1 << 63))
    assert math.isqrt(i64_max) == 3037000499
    assert math.isqrt(big_over) == 3037000499
    assert math.gcd(i64_max - 1, 1 << 50) == 2
    print("pint_64bit_boundaries ok")


def test_list_int_and_sum_fastpath() -> None:
    i47_max: int = (1 << 47) - 1
    i64_max: int = (1 << 63) - 1
    i64_min: int = -(1 << 63)

    # 1. Sum crossing 2^47 while staying inside int64_t (list_int_ops pattern)
    xs: list[int] = []
    for k in range(1000):
        xs.append(1000000000000 + k)  # 10^12 + k -> sum ~ 10^15 > 2^47
    s: int = 0
    last_x: int = -1
    for last_x in xs:
        s += last_x
    assert s == 1000 * 1000000000000 + (999 * 1000) // 2
    assert last_x == 1000000000999

    # 2. Sum overflowing INT64_MAX mid-loop into rt_big
    big_pos: list[int] = [1 << 62, 1 << 62, 1 << 62, 7]
    s_over: int = 0
    lx2: int = 0
    for lx2 in big_pos:
        s_over += lx2
    assert s_over == 3 * (1 << 62) + 7
    assert lx2 == 7

    # 3. Sum underflowing INT64_MIN mid-loop into rt_big
    big_neg: list[int] = [-(1 << 62), -(1 << 62), -(1 << 62), -9]
    s_under: int = 0
    for v in big_neg:
        s_under += v
    assert s_under == -3 * (1 << 62) - 9

    # 4. Initial acc = big int, bool, float, and empty list edge cases
    s_big_init: int = 1 << 70
    for v in [1 << 50, 1 << 50, -5]:
        s_big_init += v
    assert s_big_init == (1 << 70) + (1 << 51) - 5

    s_bool: int = True
    for v in [10, 20, 1 << 50]:
        s_bool += v
    assert s_bool == 31 + (1 << 50)
    assert type(s_bool) is int

    empty: list[int] = []
    s_empty_bool: object = True
    loop_marker: int = 777
    for loop_marker in empty:
        s_empty_bool += loop_marker  # type: ignore[operator]
    assert s_empty_bool is True
    assert loop_marker == 777

    s_flt: float = 0.5
    for v in [1 << 50, 2]:
        s_flt += v
    assert s_flt == float(1 << 50) + 2.5

    # 5. RT_LIST_INT set/insert/pop with 50-bit, 64-bit, and >64-bit values
    arr: list[int] = [1, 2, 3]
    arr[0] = i47_max + 5
    arr[1] = i64_min
    arr[2] = i64_max
    arr.insert(1, 1 << 50)
    assert arr == [i47_max + 5, 1 << 50, i64_min, i64_max]
    assert arr.pop() == i64_max
    # Promote to value-mode list by appending >64-bit int
    arr.append(1 << 70)
    arr.insert(0, -(1 << 70))
    assert arr == [-(1 << 70), i47_max + 5, 1 << 50, i64_min, 1 << 70]
    s_mixed: int = 0
    for v in arr:
        s_mixed += v
    assert s_mixed == (i47_max + 5) + (1 << 50) + i64_min
    print("list_int_and_sum_fastpath ok")


def test_boxing_dict_hash_roundtrip() -> None:
    p50: int = 1 << 50
    p50_copy: int = add_typed(1 << 49, 1 << 49)
    assert p50 == p50_copy
    assert hash(p50) == hash(p50_copy)
    assert hash(p50) == hash(float(p50))

    d: dict[object, str] = {p50: "ok"}
    assert d[p50_copy] == "ok"
    assert d[1 << 50] == "ok"
    assert d[box_int(p50)] == "ok"

    # Full roundtrip rt_pint -> rt_val -> rt_pint across all 3 tiers (48-bit, 64-bit, big)
    vals: list[int] = [
        -(1 << 100),
        -(1 << 63) - 1,
        -(1 << 63),
        -(1 << 50),
        -(1 << 47) - 1,
        -(1 << 47),
        0,
        (1 << 47) - 1,
        1 << 47,
        1 << 50,
        (1 << 63) - 1,
        1 << 63,
        1 << 100,
    ]
    boxed: list[object] = []
    dm: dict[int, int] = {}
    for idx, v in enumerate(vals):
        bv: object = box_int(v)
        boxed.append(bv)
        uv: int = unbox_int(bv)
        assert uv == v
        assert add_typed(uv, 1) == v + 1
        assert sub_typed(uv, 1) == v - 1
        dm[v] = idx
    for idx, v in enumerate(vals):
        assert dm[v] == idx
        assert dm[unbox_int(boxed[idx])] == idx
        assert dm[add_typed(v, 0)] == idx
    print("boxing_dict_hash_roundtrip ok")


def test_range_and_enumerate() -> None:
    # Range crossing 2^47 (fits in int64_t)
    r47 = range((1 << 47) - 2, (1 << 47) + 3)
    assert len(r47) == 5
    assert (1 << 47) in r47
    assert r47[2] == 1 << 47
    assert list(r47) == [(1 << 47) - 2, (1 << 47) - 1, 1 << 47, (1 << 47) + 1, (1 << 47) + 2]
    assert list(reversed(r47)) == [(1 << 47) + 2, (1 << 47) + 1, 1 << 47, (1 << 47) - 1, (1 << 47) - 2]

    # Typed for-in-range crossing 2^47 and 2^62
    acc: int = 0
    for i in range((1 << 50) - 2, (1 << 50) + 3):
        acc += i
    assert acc == 5 * (1 << 50)

    # Range crossing INT64_MAX (big range)
    r63 = range((1 << 63) - 2, (1 << 63) + 2)
    assert len(r63) == 4
    assert (1 << 63) in r63
    assert r63[2] == 1 << 63
    assert list(r63) == [(1 << 63) - 2, (1 << 63) - 1, 1 << 63, (1 << 63) + 1]
    assert list(reversed(r63)) == [(1 << 63) + 1, 1 << 63, (1 << 63) - 1, (1 << 63) - 2]

    # Range far beyond int64_t
    r70 = range(1 << 70, (1 << 70) + 6, 2)
    assert len(r70) == 3
    assert list(r70) == [1 << 70, (1 << 70) + 2, (1 << 70) + 4]

    # Enumerate starting above 2^47 and crossing INT64_MAX
    e50 = list(enumerate(["a", "b", "c"], 1 << 50))
    assert e50 == [(1 << 50, "a"), ((1 << 50) + 1, "b"), ((1 << 50) + 2, "c")]
    e63 = list(enumerate(["x", "y", "z", "w"], (1 << 63) - 2))
    assert e63 == [
        ((1 << 63) - 2, "x"),
        ((1 << 63) - 1, "y"),
        (1 << 63, "z"),
        ((1 << 63) + 1, "w"),
    ]
    print("range_and_enumerate ok")


def gc_churn(rounds: int) -> int:
    total: int = 0
    for r in range(rounds):
        tmp_list = [r + j for j in range(32)]
        tmp_dict = {f"k{j}": (1 << 75) + r * 32 + j for j in range(16)}
        total += len(tmp_list) + len(tmp_dict)
    gc.collect()
    return total


def test_gc_stack_and_global_pint_big() -> None:
    # Keep multiple heap-backed rt_pint values live on the C stack across heavy GC churn
    a: int = (1 << 90) + 1111111111111111111
    b: int = -((1 << 95) + 2222222222222222222)
    c: int = mul_typed((1 << 62) + 3, (1 << 62) + 5)
    d: int = add_typed((1 << 63) - 1, 999999)

    churn_res: int = 0
    for _ in range(5):
        churn_res += gc_churn(120)
        # Re-read and combine live stack + global rt_pint values after each GC cycle
        assert a - (1 << 90) == 1111111111111111111
        assert b + (1 << 95) == -2222222222222222222
        assert c == ((1 << 62) + 3) * ((1 << 62) + 5)
        assert d == (1 << 63) + 999998
        assert G_BIG_POS - (1 << 80) == 1234567890123456789
        assert G_BIG_NEG + (1 << 80) == -9876543210987654321
        assert G_I64_MID == (1 << 55) + 42

    assert churn_res == 5 * 120 * 48
    assert add_typed(a, b) == ((1 << 90) + 1111111111111111111) - ((1 << 95) + 2222222222222222222)
    assert add_typed(G_BIG_POS, G_BIG_NEG) == 1234567890123456789 - 9876543210987654321
    print("gc_stack_and_global_pint_big ok")


test_pint_64bit_boundaries()
test_list_int_and_sum_fastpath()
test_boxing_dict_hash_roundtrip()
test_range_and_enumerate()
test_gc_stack_and_global_pint_big()
print("ALL_PINT_I64_NANBOX_OK")
