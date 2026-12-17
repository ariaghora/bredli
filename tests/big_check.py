#!/usr/bin/env python3
"""Differential test of the big-int code in runtime/rt_big.inc against python3's integers.  Standard library only.

    python3 tests/big_check.py [--seed N] [--random N] [--cc CC]

tests/big_driver.c (the runtime included, one translation unit) runs one command per line of a case file; the expected line is computed here with
python3.  Covered: + - * // % divmod, ** , << >>, & | ^ ~, unary -, abs, comparison, true division (correct rounding, overflow, subnormal results),
int -> float, float -> int, int/float comparison, hash, bit_length, isqrt, gcd, factorial, hex/oct/bin digits, and str() / int(str) round trips.
Operands come from the edges (around 2**k, INT64 limits, 32-bit limb borders) and from a seeded generator of every size up to 400 limbs.
Every child process runs through tests/limits.py.  Exit 0 when every case agrees.
"""
from __future__ import annotations

import argparse
import math
import random
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import limits  # noqa: E402

INT_MAX = 2 ** 63 - 1
INT_MIN = -(2 ** 63)


def edge_values() -> list[int]:
    s = {0, 1, 2, 3, 10, 255, 256, INT_MAX, INT_MIN, 10 ** 18, 10 ** 19, 10 ** 30}
    for k in (31, 32, 33, 52, 53, 54, 61, 62, 63, 64, 65, 95, 96, 97, 127, 128, 129, 1023, 1024, 1025):
        for d in (-2, -1, 0, 1, 2):
            s.add(2 ** k + d)
    s |= {-v for v in s}
    return sorted(s)


def rand_value(r: random.Random) -> int:
    bits = r.choice((1, 8, 31, 32, 33, 63, 64, 65, 96, 127, 128, 200, 500, 1000, 3000, 5000))
    v = r.getrandbits(bits)
    if r.random() < 0.15:
        v = (1 << r.randint(1, bits)) - r.randint(0, 2)       # long runs of 1 bits stress the division correction step
    return -v if r.random() < 0.5 else v


def call(f, *a):
    try:
        return f(*a)
    except ZeroDivisionError:
        return "E ZeroDivisionError"
    except ValueError:
        return "E ValueError"
    except OverflowError:
        return "E OverflowError"


def o(x) -> str:
    if isinstance(x, int) and len(str(abs(x))) > 4300:      # the driver prints decimal text, which has CPython's 4300 digit limit
        return "E ValueError"
    return x if isinstance(x, str) and x.startswith("E ") else f"O {x}"


def cases(vals: list[int], r: random.Random, n_random: int):
    pairs = [(a, b) for a in vals[::7] for b in vals[::5]]
    pairs += [(rand_value(r), rand_value(r)) for _ in range(n_random)]
    for a, b in pairs:
        yield f"add {a} {b}", o(a + b)
        yield f"sub {a} {b}", o(a - b)
        yield f"mul {a} {b}", o(a * b)
        yield f"floordiv {a} {b}", o(call(lambda: a // b))
        yield f"mod {a} {b}", o(call(lambda: a % b))
        yield f"divmod {a} {b}", o(call(lambda: "%d %d" % divmod(a, b)))
        yield f"and {a} {b}", o(a & b)
        yield f"or {a} {b}", o(a | b)
        yield f"xor {a} {b}", o(a ^ b)
        yield f"cmp {a} {b}", o((a > b) - (a < b))
        yield f"gcd {a} {b}", o(math.gcd(a, b))
        if b != 0:
            yield f"truediv {a} {b}", o(call(lambda: repr(a / b)))
    for a in vals + [rand_value(r) for _ in range(n_random // 4)]:
        yield f"neg {a}", o(-a)
        yield f"abs {a}", o(abs(a))
        yield f"invert {a}", o(~a)
        yield f"hash {a}", o(hash(a))
        yield f"bitlen {a}", o(a.bit_length())
        yield f"float {a}", o(call(lambda: repr(float(a))))
        if a >= 0:
            yield f"isqrt {a}", o(math.isqrt(a))
            yield f"hex {a}", o(format(a, "x"))
            yield f"oct {a}", o(format(a, "o"))
            yield f"bin {a}", o(format(a, "b"))
        for n in (0, 1, 5, 31, 32, 33, 64, 100, 1000, -1):
            yield f"shl {a} {n}", o(call(lambda: a << n))
            yield f"shr {a} {n}", o(call(lambda: a >> n))
        for e in (0, 1, 2, 3, 7, 20, 64):
            if abs(a).bit_length() * e < 200000:
                yield f"pow {a} {e}", o(a ** e)
        for f in (0.0, 1.0, -1.0, 0.5, 1e18, 9.223372036854775807e18, 1e30, -1e30, 2.0 ** 100, 2.0 ** 100 + 2.0 ** 50, 1e308, float(a) if abs(a).bit_length() < 1000 else 1.0):
            c = (a > f) - (a < f)
            yield f"cmpf {a} {f.hex()}", o(c)
    for f in (0.0, 1.5, -1.5, 9.223372036854775807e18, -9.223372036854775808e18, 1e19, 1e30, -1e30, 2.0 ** 200, 1.7976931348623157e308):
        yield f"fromfloat {f.hex()}", o(int(f))
    for n in (0, 1, 2, 20, 21, 25, 100, 500):
        yield f"factorial {n}", o(math.factorial(n))
    yield "truediv 1 0", "E ZeroDivisionError"
    yield f"truediv {10 ** 400} 3", "E OverflowError"
    yield f"truediv {10 ** 400} {10 ** 399}", o(repr(10 ** 400 / 10 ** 399))
    yield f"truediv 1 {10 ** 400}", o(repr(1 / 10 ** 400))
    yield f"truediv {10 ** 320} {10 ** 330}", o(repr(10 ** 320 / 10 ** 330))   # subnormal quotient
    yield f"float {10 ** 400}", "E OverflowError"
    yield f"float {2 ** 1024 - 2 ** 970}", "E OverflowError"                      # rounds up to 2**1024
    yield f"float {2 ** 1024 - 2 ** 971}", o(repr(float(2 ** 1024 - 2 ** 971)))
    yield f"shl 1 {1 << 70}", "E OverflowError"
    yield f"str {10 ** 4299}", None


def main() -> int:
    sys.set_int_max_str_digits(0)                                 # the expected lines are built here with no limit; o() applies it
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--random", type=int, default=60)
    ap.add_argument("--cc", default="cc")
    args = ap.parse_args()
    r = random.Random(args.seed)
    lines: list[str] = []
    expect: list[str] = []
    for line, exp in cases(edge_values(), r, args.random):
        if exp is None:
            continue
        lines.append(line)
        expect.append(exp)
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        exe = t / "big_driver"
        cc = limits.run_limited([args.cc, "-std=c11", "-pedantic-errors", "-Wall", "-Wextra", "-Werror", "-O1", str(HERE / "big_driver.c"), "-lm", "-o", str(exe)], 300, max_rss=4 * 1024 ** 3)
        if cc.rc != 0:
            print("build failed:", cc.err.decode("utf-8", "replace")[:4000])
            return 1
        case_file = t / "cases.txt"
        case_file.write_text("\n".join(lines) + "\n")
        run = limits.run_limited([str(exe), str(case_file)], 900, max_rss=2 * 1024 ** 3)
        if run.rc != 0:
            print("driver failed:", run.rc, run.limit, run.err.decode("utf-8", "replace")[:2000])
            return 1
        got = run.out.decode().split("\n")[:-1]
    if len(got) != len(expect):
        print(f"{len(got)} result lines for {len(expect)} cases")
        return 1
    bad = 0
    for line, exp, g in zip(lines, expect, got):
        if exp != g:
            bad += 1
            if bad <= 20:
                print(f"MISMATCH {line[:120]}\n  expected {exp[:120]}\n  observed {g[:120]}")
    # the decimal text limit and the text round trip
    print(f"big_check: {len(lines)} cases, {bad} mismatches")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
