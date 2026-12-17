#!/usr/bin/env python3
"""Random differential test of format(value, spec): the runtime's rt_val_format (through tests/fmt_driver.c) against python3.
Standard library only.

Each case is a random value (int, float, bool, None, str, list, tuple, dict) and a random format spec: fill, align, sign, `z`, `#`,
`0`, width, `,` / `_` grouping (also in the fractional part), precision, and a type from the whole alphabet (valid and invalid
combinations, plus junk characters).  The result text, or the exception class and message, must be identical.

    python3 tests/fuzz_format.py [--count 20000] [--seed 1] [--workdir DIR] [--keep]

The driver is built with cc into --workdir (default a temporary folder) and run through tests/limits.py.
Exit code 1 when any case differs.  The f-string path of the compiler is tested by `--canopy PATH --programs N`: programs of
random f-strings (typed and untyped values, nested fields, conversions, `=`) compared with python3 on stdout.
"""
from __future__ import annotations

import argparse
import math
import random
import struct
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import limits  # noqa: E402

TYPES = list("bcdeEfFgGnosxX%") + ["", "", "", "", "r", "S", "z", "é"]
FILLS = [" ", "*", "0", "-", "é", "€", "<", "\x00", "😀", "x"]
ALIGNS = ["<", ">", "^", "="]


def gen_value(r: random.Random) -> tuple[str, object]:
    k = r.random()
    if k < 0.28:
        c = r.random()
        if c < 0.3:
            return "i", r.randint(-20, 20)
        if c < 0.5:
            return "i", r.choice([0, 1, -1, 255, 256, 65, 0x10FFFF, 0x110000, 2**63 - 1, -2**63, 10**18, -10**18, 12345678, -12345678])
        return "i", r.randint(-10**r.randint(1, 18), 10**r.randint(1, 18))
    if k < 0.65:
        c = r.random()
        if c < 0.15:
            return "f", r.choice([0.0, -0.0, 1.0, -1.0, 0.5, 2.5, 0.1, 1e16, 1e15, 1e-5, 1e-4, 123456789.0, 1e22, 1e300, 5e-324, 1.7976931348623157e308, float("inf"), float("-inf"), float("nan")])
        if c < 0.35:
            return "f", float(r.randint(-10**r.randint(1, 17), 10**r.randint(1, 17)))
        if c < 0.55:
            return "f", round(r.uniform(-1000, 1000), r.randint(0, 8))
        if c < 0.75:
            return "f", r.uniform(-1, 1) * 10 ** r.randint(-12, 25)
        if c < 0.9:
            return "f", struct.unpack("<d", struct.pack("<Q", r.getrandbits(64)))[0]
        return "f", r.randint(-9999, 9999) / 10 ** r.randint(0, 6)
    if k < 0.72:
        return "b", r.random() < 0.5
    if k < 0.76:
        return "n", None
    if k < 0.9:
        return "s", r.choice(["", "a", "hello", "héllo", "€uro", "😀 smile", "x" * r.randint(0, 30), "é" * r.randint(0, 9)])
    return r.choice([("l", []), ("t", ()), ("d", {})])


def gen_spec(r: random.Random) -> str:
    s = ""
    if r.random() < 0.35:
        if r.random() < 0.6:
            s += r.choice(FILLS)
        s += r.choice(ALIGNS)
    if r.random() < 0.3:
        s += r.choice("+- ")
    if r.random() < 0.08:
        s += "z"
    if r.random() < 0.15:
        s += "#"
    if r.random() < 0.15:
        s += "0"
    if r.random() < 0.5:
        s += str(r.choice([0, 1, 2, 3, 5, 8, 10, 12, 20, 33, 60, r.randint(0, 120)]))
    if r.random() < 0.25:
        s += r.choice([",", "_", ",", "_", ",_", "_,", ",,"])
    if r.random() < 0.55:
        s += "."
        if r.random() < 0.93:
            s += str(r.choice([0, 1, 2, 3, 4, 6, 9, 15, 17, 20, r.randint(0, 40)]))
        if r.random() < 0.15:
            s += r.choice([",", "_"])
    if r.random() < 0.8:
        s += r.choice(TYPES)
    if r.random() < 0.02:
        s += r.choice(["x", "d", " ", "9", "._"])
    return s


def expect(kind: str, v: object, spec: str) -> str:
    try:
        return "O " + format(v, spec).encode().hex()
    except UnicodeEncodeError:
        return "SKIP"  # a lone surrogate (format(55000, 'c')): the runtime keeps it, writing it fails like CPython's stdout
    except Exception as e:  # noqa: BLE001
        return "E " + f"{type(e).__name__}: {e}".encode().hex()


def case_line(kind: str, v: object, spec: str) -> str:
    if kind == "i":
        val = str(v)
    elif kind == "f":
        assert isinstance(v, float)
        val = "nan" if math.isnan(v) else ("inf" if v == math.inf else "-inf" if v == -math.inf else v.hex())
    elif kind == "b":
        val = "1" if v else "0"
    elif kind == "s":
        assert isinstance(v, str)
        val = v.encode().hex() or "-"
    else:
        val = "-"
    return f"{kind} {val} {spec.encode().hex() or '-'}\n"


def show(h: str) -> str:
    return bytes.fromhex(h[2:]).decode("utf-8", "replace")


# ---------------------------------------------------------------------------------------------------------------------------
# Part 2: programs of random f-strings, compiled by canopy and compared with python3 (stdout and exit code)
# ---------------------------------------------------------------------------------------------------------------------------

VALUE_LIST = ['1', '2.5', '"s"', 'True', 'None', '[1, 2]', '(3, 4)', '{"k": 1}', '-7', '"é"', '255', '-3.75', '1e22', 'False']
PIECES = ["abc ", " ", "é", "{{", "}}", "\\t", "[", "|", "\\\\", "%d", "", "x=", "€", "{{}}", "\\x41"]
PREFIXES = ["f", "f", "f", "F", "rf", "fr", "Rf", "fR"]
NESTED = ["{w}", ">{w}", "{w}.{p}f", ".{p}", "^{w}.{p}", "{w}d", "0{w}", "{w},", "+{w}.{p}e", "*<{w}", "{w}.{p}", "#{w}x", "{'>'}{w}", "{w:d}d"]


def prog_expr(r: random.Random, q: str) -> str:
    other = "'" if q[0] == '"' else '"'
    lit = r.choice([q[0], other])
    k = r.randrange(len(VALUE_LIST))
    return r.choice(["i", "f", "s", "b", "i", "f", "s", f"vals[{k}]", f"vals[{k}]", "i + 1", "f * 2", "s + " + lit + "!" + lit, "i > 3", "-i",
                     "(i, s)", "[i, f]", "None", "len(s)", "abs(i)", "str(i)", lit + "ab" + lit, "i if b else 0", "1, 2",
                     "f'{i}'".replace("'", other), "i == 5", "g(i)", "g(f)", "g(s)", "g(vals[%d])" % k, "s[0:2]", "i % 7", "f / 3"])


def prog_spec(r: random.Random) -> str:
    if r.random() < 0.3:
        return r.choice(NESTED)
    s = gen_spec(r)
    return "".join(ch for ch in s if ch not in "{}\\'\"\x00\n#")


def prog_field(r: random.Random, q: str) -> str:
    ws = r.choice(["", "", "", " ", "  "]) if len(q) == 1 else r.choice(["", " ", "\n", "\n  "])
    expr = prog_expr(r, q)
    debug = r.random() < 0.15
    conv = r.choice(["", "", "", "!r", "!s", "!a"])
    spec = (":" + prog_spec(r)) if r.random() < 0.6 else ""
    return "{" + ws + expr + ws + ("=" if debug else "") + (ws if debug else "") + conv + spec + "}"


def prog_fstring(r: random.Random) -> str:
    q = r.choice(['"', "'", '"""', "'''"])
    body = ""
    for _ in range(r.randint(1, 4)):
        body += r.choice(PIECES) if r.random() < 0.5 else prog_field(r, q)
    s = r.choice(PREFIXES) + q + body + q
    if r.random() < 0.15:
        s += " " + r.choice(['"lit "', "'é'", 'f"{i}"', 'rf"\\d{s}"'])
    return s


PROG_HEADER = '''def g(a):
    return a


def fmtv(a, spec):
    return f"[{a:{spec}}]"


i: int = @i@
f: float = @f@
s: str = @s@
b: bool = @b@
w: int = @w@
p: int = @p@
vals = [@vals@]
'''


def make_program(r: random.Random, lines: int) -> tuple[str, int]:
    header = PROG_HEADER
    for key, value in (("i", r.choice([0, 1, 5, 255, -42, 1234567, 2**40])), ("f", repr(r.choice([0.0, 1.5, -2.25, 3.14159265358979, 1234.5678, 1e-7, 100.0, 6.02e23]))),
                       ("s", repr(r.choice(["", "a", "hello", "héllo wörld", "€5"]))), ("b", r.choice([True, False])), ("w", r.randint(0, 14)),
                       ("p", r.randint(0, 6)), ("vals", ", ".join(VALUE_LIST))):
        header = header.replace(f"@{key}@", str(value))
    env: dict[str, object] = {}
    exec(header, env)
    out = [header]
    good = 0
    tries = 0
    while good < lines and tries < lines * 20:
        tries += 1
        if r.random() < 0.15:
            stmt = f"print(fmtv(vals[{r.randrange(len(VALUE_LIST))}], {prog_spec(r)!r}))"
        else:
            stmt = f"print({prog_fstring(r)})"
        try:
            import contextlib
            import io
            import warnings
            with warnings.catch_warnings(), contextlib.redirect_stdout(io.StringIO()):
                warnings.simplefilter("ignore")
                exec(compile(stmt, "<fuzz>", "exec"), env)
        except Exception:  # noqa: BLE001  (invalid in python3: not a test of canopy)
            continue
        out.append(stmt + "\n")
        good += 1
    return "".join(out), good


def run_programs(canopy: str, count: int, seed: int, work: Path) -> int:
    r = random.Random(seed)
    ok = bad = lines = 0
    for n in range(count):
        src, good = make_program(r, 25)
        path = work / f"p{n}.py"
        path.write_text(src, encoding="utf-8")
        exe = work / f"p{n}.bin"
        cc = limits.run_limited([canopy, str(path), "-o", str(exe)], 120, cwd=work, max_rss=6000 * 1024 ** 2)
        py = limits.run_limited([sys.executable, "-X", "utf8", "-B", "-W", "ignore", str(path)], 30, cwd=work)
        if cc.rc != 0:
            bad += 1
            print(f"PROGRAM {path}: canopy refused it:\n{cc.err.decode('utf-8', 'replace')[:600]}")
            continue
        got = limits.run_limited([str(exe)], 30, cwd=work, max_rss=1024 * 1024 ** 2)
        if got.rc == py.rc and got.out == py.out:
            ok += 1
            lines += good
            path.unlink()
            exe.unlink()
        else:
            bad += 1
            print(f"PROGRAM {path}: differs (python3 rc {py.rc}, canopy rc {got.rc}, stdout equal: {got.out == py.out})")
    print(f"f-string programs: {count} programs (seed {seed}), {ok} agree, {bad} differ; {lines} f-string statements in the agreeing programs")
    return 1 if bad else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--count", type=int, default=20000)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--workdir")
    ap.add_argument("--show", type=int, default=15, help="how many mismatches to print")
    ap.add_argument("--canopy", help="also run the f-string program fuzzer with this canopy binary")
    ap.add_argument("--programs", type=int, default=100, help="number of f-string programs (with --canopy)")
    ap.add_argument("--only-programs", action="store_true", help="skip the format(value, spec) cases (with --canopy)")
    args = ap.parse_args()
    work = Path(args.workdir) if args.workdir else Path(tempfile.mkdtemp(prefix="fuzz_format_"))
    work.mkdir(parents=True, exist_ok=True)
    if args.canopy and args.only_programs:
        return run_programs(args.canopy, args.programs, args.seed, work)
    exe = work / "fmt_driver"
    cc = limits.run_limited(["cc", "-std=c11", "-O1", "-Wall", "-Wextra", "-Werror", str(HERE / "fmt_driver.c"), "-lm", "-o", str(exe)],
                            180, max_rss=6000 * 1024 ** 2)
    if cc.rc != 0:
        print("driver build failed:\n" + cc.out.decode("utf-8", "replace") + cc.err.decode("utf-8", "replace"))
        return 1
    r = random.Random(args.seed)
    cases: list[tuple[str, object, str]] = []
    while len(cases) < args.count:
        kind, v = gen_value(r)
        cases.append((kind, v, gen_spec(r)))
    path = work / "cases.txt"
    path.write_text("".join(case_line(*c) for c in cases), encoding="utf-8")
    got = limits.run_limited([str(exe), str(path)], 300, max_rss=1024 * 1024 ** 2, max_out=256 * 1024 ** 2)
    if got.rc != 0:
        print(f"driver failed: rc={got.rc} limit={got.limit}\n{got.err.decode('utf-8', 'replace')[-2000:]}")
        return 1
    lines = got.out.decode().splitlines()
    if len(lines) != len(cases):
        print(f"driver printed {len(lines)} lines for {len(cases)} cases")
        return 1
    bad = ok = errs = nul_gap = 0
    for (kind, v, spec), line in zip(cases, lines):
        want = expect(kind, v, spec)
        if want == "SKIP":
            ok += 1
            continue
        if want.startswith("E"):
            errs += 1
        if want == line:
            ok += 1
            continue
        if want.startswith("E") and line.startswith("E") and "\x00" in show(want) and show(want).split("\x00")[0] == show(line):
            nul_gap += 1  # known gap: an error message is a C string, so it stops at a NUL character of the spec
            continue
        bad += 1
        if bad <= args.show:
            print(f"MISMATCH {kind} {v!r} {spec!r}\n   python3: {show(want)!r}\n   runtime: {show(line)!r}")
    print(f"format(value, spec): {len(cases)} cases (seed {args.seed}), {ok + nul_gap} agree, {bad} differ; {errs} of them are exceptions in python3"
          f" ({nul_gap} agree except for the text after a NUL character of the spec in the message: known gap)")
    status = 1 if bad else 0
    if args.canopy:
        status |= run_programs(args.canopy, args.programs, args.seed, work)
    return status


if __name__ == "__main__":
    sys.exit(main())
