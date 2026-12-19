# Targeted regression suite for 8-byte NaN-boxed rt_val:
# - 48-bit inline signed int <-> RT_T_BIG boundaries & arithmetic/bitwise/dict/index/struct
# - bool vs int distinctness & hash/eq equivalence
# - float edge cases: +0.0, -0.0, inf, -inf, nan, -nan, subnormals, arbitrary NaN payloads
# - singletons: None, Ellipsis, NotImplemented
# - conservative C-stack GC retention of live NaN-boxed pointers under -O2

import gc
import math
import struct


def test_int_boundaries() -> None:
    i47_max = (1 << 47) - 1
    i47_min = -(1 << 47)
    edges = [
        -(1 << 100),
        -(1 << 63) - 1,
        -(1 << 63),
        -(1 << 63) + 1,
        -(1 << 48),
        i47_min - 1,
        i47_min,
        i47_min + 1,
        -(1 << 46),
        -1,
        0,
        1,
        (1 << 46),
        i47_max - 1,
        i47_max,
        i47_max + 1,
        (1 << 48),
        (1 << 63) - 1,
        (1 << 63),
        (1 << 100),
    ]

    # Arithmetic crossing the 48-bit inline boundary in both directions
    assert i47_max + 1 == 140737488355328
    assert (i47_max + 1) - 1 == i47_max
    assert i47_min - 1 == -140737488355329
    assert (i47_min - 1) + 1 == i47_min
    assert -i47_min == 140737488355328
    assert abs(i47_min) == 140737488355328
    assert ~i47_max == i47_min
    assert ~i47_min == i47_max
    assert (1 << 46) * 2 == 1 << 47
    assert ((1 << 47) // 2) == 1 << 46
    assert (i47_max * 2) >> 1 == i47_max
    assert divmod(i47_max + 5, 3) == ((i47_max + 5) // 3, (i47_max + 5) % 3)
    assert divmod(i47_min - 5, 3) == ((i47_min - 5) // 3, (i47_min - 5) % 3)

    # Ordering, equality, hashing, dict/set lookup, formatting, float comparisons
    for i, a in enumerate(edges):
        assert type(a) is int
        assert isinstance(a, int)
        assert not isinstance(a, bool)
        assert str(a) == repr(a)
        s_obj: object = str(a)
        assert int(s_obj) == a  # type: ignore[call-overload]
        h_obj: object = hex(a)
        o_obj: object = oct(a)
        b_obj: object = bin(a)
        assert int(h_obj, 16) == a  # type: ignore[call-overload]
        assert int(o_obj, 8) == a  # type: ignore[call-overload]
        assert int(b_obj, 2) == a  # type: ignore[call-overload]
        for j, b in enumerate(edges):
            assert (a == b) == (i == j)
            assert (a != b) == (i != j)
            assert (a < b) == (i < j)
            assert (a <= b) == (i <= j)
            assert (a > b) == (i > j)
            assert (a >= b) == (i >= j)

    # Equal floats and ints across the 48-bit boundary must compare and hash identically
    for p in (0, 1, 46, 47, 48, 52, 53, 60, 63, 64):
        iv = 1 << p
        fv = float(iv)
        assert iv == fv and fv == iv
        assert hash(iv) == hash(fv)
        assert -iv == -fv and -fv == -iv
        assert hash(-iv) == hash(-fv)
        assert (iv + 1) > fv
        assert (iv - 1) < fv

    # Dict and set keys across inline and big ints
    d: dict[object, int] = {}
    for idx, x in enumerate(edges):
        d[x] = idx
    assert len(d) == len(edges)
    for idx, x in enumerate(edges):
        assert d[x] == idx
        assert d[x + 0] == idx
    assert len(set(edges)) == len(edges)

    # Bitwise across inline/big boundary
    assert (i47_max | (1 << 47)) == (1 << 48) - 1
    assert ((1 << 48) - 1) & i47_max == i47_max
    assert ((1 << 48) - 1) ^ (1 << 47) == i47_max
    assert (i47_min & (1 << 47)) == (1 << 47)

    # Indexing / slicing / range with values computed through big-int round trips
    big_zero = (1 << 60) - (1 << 60)
    big_two = (1 << 60) + 2 - (1 << 60)
    seq = [10, 20, 30, 40]
    assert seq[big_zero] == 10
    assert seq[big_two] == 30
    assert list(range(i47_max - 1, i47_max + 2)) == [i47_max - 1, i47_max, i47_max + 1]
    assert list(range(i47_min + 1, i47_min - 2, -1)) == [i47_min + 1, i47_min, i47_min - 1]
    assert (i47_max + 1) in range(i47_max - 2, i47_max + 5)

    # struct pack/unpack 64-bit signed & unsigned across 48-bit boundary
    for sv in (-(1 << 63), -(1 << 48), i47_min - 1, i47_min, 0, i47_max, i47_max + 1, (1 << 48), (1 << 63) - 1):
        packed = struct.pack("<q", sv)
        assert struct.unpack("<q", packed)[0] == sv
    for uv in (0, i47_max, i47_max + 1, (1 << 48), (1 << 63) - 1, (1 << 63), (1 << 64) - 1):
        packed = struct.pack("<Q", uv)
        assert struct.unpack("<Q", packed)[0] == uv
    print("int_boundaries ok")


def test_bool_vs_int() -> None:
    assert type(True) is bool
    assert type(False) is bool
    assert type(1) is int
    assert type(0) is int
    assert isinstance(True, int)
    assert isinstance(False, int)
    assert not isinstance(1, bool)
    assert not isinstance(0, bool)
    assert True == 1 and 1 == True
    assert False == 0 and 0 == False
    one: object = 1
    zero: object = 0
    assert True is not one
    assert False is not zero
    assert hash(True) == hash(1) == hash(1.0)
    assert hash(False) == hash(0) == hash(0.0) == hash(-0.0)
    d1: dict[object, str] = {1: "one", True: "true"}
    assert len(d1) == 1 and d1[1] == "true" and d1[True] == "true"
    assert type(next(iter(d1.keys()))) is int
    d2: dict[object, str] = {True: "true", 1: "one"}
    assert len(d2) == 1 and d2[True] == "one"
    assert type(next(iter(d2.keys()))) is bool
    assert len({0, False, 0.0, -0.0}) == 1
    assert len({1, True, 1.0}) == 1
    assert (True + True) == 2 and type(True + True) is int
    assert (True & False) is False and type(True & False) is bool
    assert (True | False) is True and type(True | False) is bool
    assert (True ^ True) is False and type(True ^ True) is bool
    print("bool_vs_int ok")


def test_float_edges() -> None:
    pz = 0.0
    nz = -0.0
    assert pz == nz
    assert math.copysign(1.0, pz) == 1.0
    assert math.copysign(1.0, nz) == -1.0
    assert str(pz) == "0.0"
    assert str(nz) == "-0.0"
    assert repr(nz) == "-0.0"
    assert struct.pack("<d", nz) == b"\x00\x00\x00\x00\x00\x00\x00\x80"
    assert struct.pack("<d", pz) == b"\x00\x00\x00\x00\x00\x00\x00\x00"

    inf = float("inf")
    ninf = float("-inf")
    nan = float("nan")
    nnan = float("-nan")
    assert math.isinf(inf) and inf > 0
    assert math.isinf(ninf) and ninf < 0
    assert math.isnan(nan) and nan != nan and not (nan == nan)
    assert math.isnan(nnan) and nnan != nnan
    assert math.copysign(1.0, nnan) == -1.0
    assert math.copysign(1.0, nan) == 1.0

    sub_pos = 5e-324
    sub_neg = -5e-324
    assert sub_pos > 0.0 and sub_neg < 0.0 and sub_pos == -sub_neg
    big_f = 1.7976931348623157e308
    assert big_f == -(-big_f) and math.isfinite(big_f)

    # Arbitrary NaN bit patterns (quiet, signaling, high/low payload bits) must
    # remain plain Python floats and never spoof tagged values or pointers.
    nan_patterns = [
        0x7FF8000000000000,
        0x7FF8000000000001,
        0x7FF8000000000007,
        0x7FF8123456789ABC,
        0x7FFFFFFFFFFFFFFF,
        0xFFF8000000000000,
        0xFFF8000000000001,
        0xFFF8000000000007,
        0xFFF8DEADBEEFCAFE,
        0xFFFFFFFFFFFFFFFF,
        0x7FF0000000000001,  # signaling NaN
        0xFFF0000000000001,  # negative signaling NaN
        0xFFFC000000000000,
        0xFFFD000000000000,
        0xFFFE000000000000,
        0xFFFF000000000000,
    ]
    for pat in nan_patterns:
        val = struct.unpack("<d", struct.pack("<Q", pat))[0]
        assert type(val) is float
        assert isinstance(val, float)
        assert not isinstance(val, (int, bool, str, list, dict, tuple, set))
        assert math.isnan(val)
        assert val != val
        assert not (val == 0)
        assert not (val is None)
        expected_sign = -1.0 if (pat >> 63) else 1.0
        assert math.copysign(1.0, val) == expected_sign
    print("float_edges ok")


def test_singletons() -> None:
    assert None is None
    assert Ellipsis is ...
    assert NotImplemented is NotImplemented
    assert bool(None) is False
    assert bool(Ellipsis) is True
    assert bool(NotImplemented) is True
    assert repr(None) == "None"
    assert repr(Ellipsis) == "Ellipsis"
    assert repr(NotImplemented) == "NotImplemented"
    d: dict[object, int] = {None: 1, Ellipsis: 2, NotImplemented: 3}
    assert d[None] == 1 and d[...] == 2 and d[NotImplemented] == 3
    print("singletons ok")


class Box:
    def __init__(self, tag: str, num: int) -> None:
        self.tag = tag
        self.num = num


def _make_churn(rounds: int) -> int:
    total = 0
    for r in range(rounds):
        tmp_list = [f"junk_{r}_{i}" for i in range(60)]
        tmp_dict = {f"k{i}": i * r for i in range(40)}
        tmp_big = (1 << 90) + r
        tmp_obj = Box("tmp", r)
        total += len(tmp_list) + len(tmp_dict) + (tmp_big & 7) + tmp_obj.num
        if (r & 7) == 7:
            gc.collect()
    return total


def test_c_stack_gc_retention() -> None:
    # Hold every NaN-boxed pointer tag live across C stack locals + forced GC churn
    v_obj: object = Box("alive_box", 42)
    v_str: object = "hello_" + "nanbox_" + str(123456)
    v_list: object = [1, "two", 3.5, (1 << 55) + 9]
    v_dict: object = {"alpha": (1 << 60) + 1, "beta": "kept"}
    v_tuple: object = ("tup", 99, (1 << 50) + 3)
    v_set: object = {"s1", "s2", (1 << 52) + 5}
    v_big1: object = (1 << 50) + 7
    v_big2: object = -((1 << 100) + 3)
    v_bytes: object = bytes([65, 66, 67, 68, 69])
    v_ba: object = bytearray(b"xyz123")
    v_cplx: object = complex(3.25, -7.5)
    v_rng: object = range(10, 100, 3)

    captured = "closure_token_" + str(777)

    def make_fn() -> object:
        def inner(x: int) -> str:
            return f"{captured}:{x}"
        return inner

    v_fn: object = make_fn()

    # Force multiple major collections & heavy heap reuse in every size class
    acc = 0
    for _ in range(4):
        acc += _make_churn(32)
        gc.collect()

    assert acc > 0
    assert isinstance(v_obj, Box) and v_obj.tag == "alive_box" and v_obj.num == 42
    assert v_str == "hello_nanbox_123456"
    assert v_list == [1, "two", 3.5, (1 << 55) + 9]
    assert v_dict == {"alpha": (1 << 60) + 1, "beta": "kept"}
    assert v_tuple == ("tup", 99, (1 << 50) + 3)
    assert v_set == {"s1", "s2", (1 << 52) + 5}
    assert v_big1 == (1 << 50) + 7
    assert v_big2 == -((1 << 100) + 3)
    assert v_bytes == b"ABCDE"
    assert v_ba == bytearray(b"xyz123")
    assert v_cplx == complex(3.25, -7.5)
    assert v_rng == range(10, 100, 3)
    assert callable(v_fn) and v_fn(5) == "closure_token_777:5"
    print("c_stack_gc_retention ok")


test_int_boundaries()
test_bool_vs_int()
test_float_edges()
test_singletons()
test_c_stack_gc_retention()
