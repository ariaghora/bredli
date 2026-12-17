#!/usr/bin/env python3
"""Random differential test of string appends with aliasing: canopy against python3.  Standard library only.

Each program keeps four string variables a, b, c, d (plain `str`, or tagged Values read from a mixed list), a list L and a
dict D of earlier snapshots, and runs 20-45 random statements: `v += piece`, `v = v + piece + piece`, `v += v`, `v = w` (an
alias), `v = add(v, piece)` (typed function), `v = vadd(v, piece)` (unannotated function, a specialised copy),
`L.append(v)`, `D[v] = i`, `v = L[k]`, `v = ""` and loops of appends long enough to cross the runtime's buffer threshold.
After every few statements the lengths and last characters of all variables are printed, and at the end all snapshots and keys
are summarised.  Pieces include non-ASCII characters, so code point lengths and indexing after appends are checked as well.

    python3 tests/fuzz_str_append.py --canopy /path/to/canopy [--count 200] [--seed 1] [-j 4] [--keep DIR]

Exit code 1 when any program differs (the failing programs are kept in --keep, default a temporary folder that is printed).
Every child process runs through tests/limits.py (time, memory and output limits).
"""
from __future__ import annotations

import argparse
import concurrent.futures
import random
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import limits  # noqa: E402

HEADER = '''def add(s: str, x: str) -> str:
    s += x
    return s


def vadd(s, x):
    s += x
    return s


def vadd3(s, x):
    s = s + x + x
    return s


'''
NAMES = ["a", "b", "c", "d"]
LITERALS = ['"x"', '"yz"', '"é"', '"€"', '"😀"', '""', '"ab" * 70', '"q" * 255', '"é€😀" * 30']


def piece(r: random.Random, v: str) -> str:
    w = r.choice(NAMES)
    return r.choice(LITERALS + ["str(i)", w, w + "[-3:]", f"chr(97 + len({v}) % 26)"])


def statement(r: random.Random, depth: int) -> list[str]:
    v, w = r.choice(NAMES), r.choice(NAMES)
    kind = r.choice(["aug"] * 5 + ["plus"] * 3 + ["double", "alias", "alias", "add", "vadd", "vadd3", "push", "push", "key",
                                                  "load", "reset", "loop", "loop"])
    guard = f"if len({v}) < 4000:"
    if kind == "aug":
        return [guard, f"    {v} += {piece(r, v)}"]
    if kind == "plus":
        return [guard, f"    {v} = {v} + {piece(r, v)} + {piece(r, v)}"]
    if kind == "double":
        return [guard, f"    {v} += {v}"]
    if kind == "alias":
        return [f"{v} = {w}"]
    if kind == "add":
        return [guard, f"    {v} = add({v}, {piece(r, v)})"]
    if kind == "vadd":
        return [guard, f"    {v} = vadd({v}, {piece(r, v)})"]
    if kind == "vadd3":
        return [guard, f"    {v} = vadd3({v}, {piece(r, v)})"]
    if kind == "push":
        return [f"L.append({v})"]
    if kind == "key":
        return [f"D[{v}] = i"]
    if kind == "load":
        k = r.randrange(6)
        return [f"if len(L) > {k}:", f"    {v} = L[{k}]"]
    if kind == "reset":
        return [f'{v} = ""']
    body = [f"    {line}" for _ in range(r.randint(1, 3)) for line in statement(r, depth + 1)[:2]] if depth == 0 else ["    pass"]
    return [f"for i in range({r.choice([5, 40, 120, 160])}):"] + body


def program(seed: int) -> str:
    r = random.Random(seed)
    value_mode = r.random() < 0.5
    out = [HEADER]
    if value_mode:
        out.append('vals = [1, "", "seed", "é€", "x" * 40]\n')
        out += [f"{n} = vals[{k}]\n" for n, k in zip(NAMES, (1, 2, 3, 4))]
    else:
        out += ['a = ""\n', 'b = "seed"\n', 'c = "é€"\n', 'd = "x" * 40\n']
    out.append("L = [vals[1]]\nD = {vals[1]: 0}\ni = 0\n" if value_mode else 'L = [""]\nD = {"": 0}\ni = 0\n')
    for n in range(r.randint(20, 45)):
        out += [ln + "\n" for ln in statement(r, 0)]
        if n % 4 == 3:
            out.append("print(len(a), len(b), len(c), len(d), a[-4:], b[-4:], c[-4:], d[-4:])\n")
    out.append("print(len(a), len(b), len(c), len(d), a[-4:], b[-4:], c[-4:], d[-4:], a[:3], d[:3])\n")
    out.append("h = 0\nfor x in L:\n    h = (h * 31 + len(x)) % 1000003\nprint(len(L), h, [x[-2:] for x in L][:8])\n")
    out.append("g = 0\nfor k in D:\n    g = (g * 17 + len(k) + D[k]) % 1000003\nprint(len(D), g)\n")
    return "".join(out)


def check(seed: int, canopy: Path, work: Path) -> tuple[int, str]:
    wd = work / f"s{seed}"
    wd.mkdir(parents=True, exist_ok=True)
    src = wd / "prog.py"
    src.write_text(program(seed), encoding="utf-8")
    exp = limits.run_limited([sys.executable, "-X", "utf8", "-B", str(src)], 30, cwd=wd)
    if exp.rc != 0:
        return seed, f"python3 failed: {exp.err.decode(errors='replace')[-300:]}"
    b = limits.run_limited([str(canopy), str(src), "-o", str(wd / "prog.bin")], 120, cwd=wd)
    if b.rc != 0:
        return seed, f"canopy refused the program: {(b.err + b.out).decode(errors='replace')[-400:]}"
    got = limits.run_limited([str(wd / "prog.bin")], 30, cwd=wd, max_rss=512 << 20)
    if got.limit or got.rc != 0 or got.out != exp.out:
        return seed, f"binary differs (rc={got.rc}, limit={got.limit!r}); compare {src} with python3"
    return seed, ""


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--canopy", required=True)
    ap.add_argument("--count", type=int, default=200)
    ap.add_argument("--seed", type=int, default=1, help="first seed")
    ap.add_argument("-j", "--jobs", type=int, default=4)
    ap.add_argument("--keep", help="folder for the generated programs (default: a temporary folder)")
    args = ap.parse_args()
    work = Path(args.keep) if args.keep else Path(tempfile.mkdtemp(prefix="canopy-fuzz-str-"))
    work.mkdir(parents=True, exist_ok=True)
    canopy = Path(args.canopy).resolve()
    bad: list[tuple[int, str]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.jobs)) as ex:
        for seed, msg in ex.map(lambda s: check(s, canopy, work), range(args.seed, args.seed + args.count)):
            if msg:
                bad.append((seed, msg))
                print(f"MISMATCH seed {seed}: {msg}", flush=True)
    print(f"{args.count - len(bad)} of {args.count} programs agree with python3 (seeds {args.seed}..{args.seed + args.count - 1}); programs in {work}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
