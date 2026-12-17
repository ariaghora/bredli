#!/usr/bin/env python3
"""Random differential test of the math module against python3.

    python3 tests/fuzz_math.py --canopy /tmp/x/canopy [--programs 100] [--seed 1] [--keep DIR]

Each generated program imports math and prints the results of random math calls (arguments drawn from domain-safe pools,
including signed zero, infinities and NaN where CPython defines a result). The expected values come from the very same calls
in python3: stdout and exit code must match. Every process runs through tests/limits.py. Exit status 0 when every program agrees.
(This file used to be fuzz_math_random.py; the random half was removed with canopy's random support, see docs/GAPS.md.)
"""
import argparse
import random
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import limits  # noqa: E402

FINITE = [-3.5, -1.0, -0.0, 0.0, 0.5, 1.0, 2.0, 3.5, 10.0, 100.0]
SPECIAL = ["-math.inf", "math.inf", "math.nan"]
SAFE_FLOAT = FINITE + SPECIAL
SMALL_INT = [-10, -5, -3, -1, 0, 1, 2, 3, 5, 10]


def fl(src: float) -> str:
    if src == float("inf"):
        return "math.inf"
    if src == float("-inf"):
        return "-math.inf"
    if src != src:
        return "math.nan"
    return repr(src)


def math_call(r: random.Random) -> str:
    k = r.randrange(30)
    if k == 0:
        return f"math.sqrt({r.choice(['0.0', '0.5', '1.0', '2.0', '4.0', '9.0', '10.0', '1e100', 'math.inf', 'math.nan']) })"
    if k == 1:
        return f"math.floor({r.choice(FINITE + [0.5, 2.0, -2.0, 1e18])})"
    if k == 2:
        return f"math.ceil({r.choice(FINITE + [0.5, 2.0, -2.0, 1e18])})"
    if k == 3:
        return f"math.trunc({r.choice(FINITE + [0.5, 2.0, -2.0, 1e18])})"
    if k == 4:
        return f"math.fabs({r.choice(SAFE_FLOAT)})"
    if k == 5:
        return f"math.exp({r.choice(FINITE + ['math.inf', '-math.inf', 'math.nan', '700.0']) })"
    if k == 6:
        return f"math.log({r.choice(['1e-300', '0.1', '0.5', '1.0', '2.0', '10.0', '1e100', 'math.inf', 'math.nan']) })"
    if k == 7:
        return f"math.log({r.choice(['0.1', '0.5', '1.0', '2.0', '10.0', '1e50']) }, {r.choice(['0.5', '2.0', '10.0', 'math.e']) })"
    if k == 8:
        return f"math.log2({r.choice(['1e-300', '0.5', '1.0', '2.0', '8.0', '1e100', 'math.inf', 'math.nan']) })"
    if k == 9:
        return f"math.log10({r.choice(['1e-300', '0.1', '1.0', '10.0', '1e100', 'math.inf', 'math.nan']) })"
    if k == 10:
        fn = r.choice(["sin", "cos", "tan"])
        return f"math.{fn}({r.choice(FINITE + ['math.nan']) })"
    if k == 11:
        fn = r.choice(["asin", "acos"])
        return f"math.{fn}({r.choice(['-1.0', '-0.5', '0.0', '0.5', '1.0', 'math.nan']) })"
    if k == 12:
        return f"math.atan({r.choice(SAFE_FLOAT)})"
    if k == 13:
        return f"math.atan2({r.choice(SAFE_FLOAT)}, {r.choice(SAFE_FLOAT)})"
    if k == 14:
        return f"math.degrees({r.choice(SAFE_FLOAT)})"
    if k == 15:
        return f"math.radians({r.choice(SAFE_FLOAT)})"
    if k == 16:
        fn = r.choice(["isnan", "isinf", "isfinite"])
        return f"math.{fn}({r.choice(SAFE_FLOAT + SMALL_INT)})"
    if k == 17:
        return f"math.copysign({r.choice(SAFE_FLOAT)}, {r.choice(SAFE_FLOAT)})"
    if k == 18:
        return f"math.fmod({r.choice(['-3.5', '-1.0', '-0.0', '0.0', '0.5', '2.0', '10.0', 'math.nan']) }, {r.choice(['0.5', '2.0', '-3.0', 'math.inf', 'math.nan']) })"
    if k == 19:
        return f"math.modf({r.choice(SAFE_FLOAT)})"
    if k == 20:
        base = r.choice(['0.5', '1.0', '2.0', '3.5', '10.0', 'math.inf', 'math.nan'])
        return f"math.pow({base}, {r.choice(['-3.0', '-1.0', '0.0', '0.5', '1.0', '2.0', '3.0', 'math.inf', 'math.nan']) })"
    if k == 21:
        return f"math.hypot({', '.join(str(r.choice(SAFE_FLOAT)) for _ in range(r.randrange(0, 4)))})"
    if k == 22:
        a, b = r.choice(FINITE), r.choice(FINITE)
        if r.random() < 0.3:
            return f"math.isclose({a}, {b}, rel_tol={r.choice(['0.0', '1e-09', '1e-02', '1.0'])}, abs_tol={r.choice(['0.0', '1e-09', '1e-02']) })"
        return f"math.isclose({a}, {b})"
    if k == 23:
        args = ", ".join(str(r.choice(SMALL_INT)) for _ in range(r.randrange(0, 4)))
        return f"math.{r.choice(['gcd', 'lcm'])}({args})"
    if k == 24:
        return f"math.isqrt({r.randrange(0, 2**40)})"
    if k == 25:
        return f"math.factorial({r.randrange(0, 21)})"
    if k == 26:
        n = r.randrange(0, 63)
        return f"math.comb({n}, {r.randrange(0, 70)})"
    if k == 27:
        n = r.randrange(0, 21)
        return f"math.perm({n}, {r.randrange(0, 22)})"
    if k == 28:
        vals = ", ".join(r.choice([str(r.randrange(-5, 6)), repr(r.choice(FINITE))]) for _ in range(r.randrange(0, 5)))
        start = ", start=" + str(r.randrange(-5, 6)) if r.random() < 0.4 else ""
        return f"math.prod([{vals}]{start})"
    vals = [r.choice([repr(r.choice(FINITE)), str(r.randrange(-5, 6))]) for _ in range(r.randrange(0, 8))]
    if r.random() < 0.3:
        vals.append(r.choice(["math.inf", "math.nan"]))
    return f"math.fsum([{', '.join(vals)}])"


def dist_call(r: random.Random) -> str:
    n = r.randrange(0, 5)
    p = ", ".join(fl(r.choice(FINITE)) for _ in range(n))
    q = ", ".join(fl(r.choice(FINITE)) for _ in range(n))
    return f"math.dist([{p}], [{q}])"


def program(seed: int, stmts: int) -> str:
    r = random.Random(seed)
    lines = ["import math"]
    for _ in range(stmts):
        if r.randrange(10) < 8:
            lines.append(f"print({r.randrange(100000)}, {math_call(r)})")
        else:
            lines.append(f"print({r.randrange(100000)}, {dist_call(r)})")
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--canopy", required=True)
    ap.add_argument("--programs", type=int, default=100)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--stmts", type=int, default=25)
    ap.add_argument("--keep", default=None, help="directory that keeps failing programs")
    args = ap.parse_args()
    agree = bad = rejected = 0
    with tempfile.TemporaryDirectory(prefix="fuzz_math_") as tmp:
        for i in range(args.programs):
            src = Path(tmp) / f"p{i}.py"
            src.write_text(program(args.seed + i, args.stmts), encoding="utf-8")
            py = limits.run_limited([sys.executable, "-I", str(src)], 30)
            if py.rc != 0:
                rejected += 1
                print(f"[{args.seed + i}] python3 rc={py.rc}: {py.err.decode(errors='replace').strip().splitlines()[-1:]}")
                continue
            exe = Path(tmp) / f"p{i}"
            c = limits.run_limited([args.canopy, str(src), "-o", str(exe)], 180, max_rss=6000 << 20)
            if c.rc != 0:
                bad += 1
                print(f"[{args.seed + i}] canopy failed to compile: {c.err.decode(errors='replace').strip().splitlines()[-1:]}")
                result = "compile"
            else:
                got = limits.run_limited([str(exe)], 30)
                if got.rc == py.rc and got.out == py.out:
                    agree += 1
                    continue
                bad += 1
                print(f"[{args.seed + i}] output differs (rc {py.rc} vs {got.rc})")
                result = "differs"
            if args.keep:
                Path(args.keep).mkdir(parents=True, exist_ok=True)
                (Path(args.keep) / f"fail_{args.seed + i}_{result}.py").write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
    print(f"programs {args.programs}: agree {agree}, differ/fail {bad}, python3 rejected the program {rejected}")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
