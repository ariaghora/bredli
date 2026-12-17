#!/usr/bin/env python3
"""Random differential test of sets and frozensets: canopy against python3 (run with PYTHONHASHSEED=0).  Standard library only.

Canopy replicates CPython's setobject.c (table layout, probing, resizing, dummies, the pop finger, the merge/intersection/difference
strategies) and its hashes, so the *iteration order* of a set is the same as python3's.  Each program keeps three sets a, b, c and
two frozensets f, g, and runs 40-90 random statements over int / float / bool / None / tuple / frozenset (and, in the places where
CPython does not intern constants, str) elements: add, discard, remove of an existing element, pop, update with lists / sets /
ranges, the four `*_update` methods, the operators `| & - ^` and their in-place forms, union / intersection / difference /
symmetric_difference with several arguments, copy, clear, set(...) / frozenset(...) of lists and sets, set displays and
comprehensions, loops that grow a set past several resizes or leave many dummies, and comparisons.  After most statements the
printed order of one set is checked (print(list(v)) and print(v)); at the end all five are printed.

str elements: canopy's str hash is CPython's siphash13 with a zero key, which is what python3 uses under PYTHONHASHSEED=0, so the
oracle always runs with that variable (and never with -I, which ignores it).  A set display of three or more *identifier-like str
constants* is the one place where CPython's order depends on its interning state (the constant frozenset is rebuilt when a
member was already interned), so such displays are not generated; str elements come from lists, str() and concatenation.

    python3 tests/fuzz_sets.py --canopy /path/to/canopy [--count 300] [--seed 1] [-j 4] [--keep DIR]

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

SETS = ["a", "b", "c"]
FROZENS = ["f", "g"]
FLOATS = ["0.5", "1.5", "-2.5", "3.0", "0.0", "-0.0", "1e10", "9007199254740992.0", "1e300", "0.1", "100.0", "-1.0", "2.0", "1e-5", "123456.789"]
STRS = ["'a'", "'bb'", "'hello'", "'\\u00e9'", "'\\u65e5\\u672c'", "''", "'x y'", "'A'", "'k1'", "'k2'", "'\\U0001f600'"]


def rand_int(r: random.Random) -> int:
    k = r.random()
    if k < 0.3:
        return r.randrange(-12, 40)
    if k < 0.45:
        return r.randrange(0, 200) * 8
    if k < 0.55:
        return r.randrange(0, 40) * 64
    if k < 0.7:
        return r.randrange(-10 ** 6, 10 ** 6)
    if k < 0.8:
        return r.randrange(2 ** 61 - 5, 2 ** 61 + 5)
    if k < 0.85:
        return -r.randrange(2 ** 61 - 5, 2 ** 61 + 5)
    if k < 0.9:
        return r.randrange(2 ** 62 - 200, 2 ** 62)
    if k < 0.95:
        return r.choice([-1, -2, 0, 1, 2, 255, 256, 257, 65535, 65536])
    return -(2 ** 62) + r.randrange(0, 50)


def elem(r: random.Random, strs: bool = False, depth: int = 0) -> str:
    """A constant element expression."""
    k = r.random()
    if k < 0.5:
        return str(rand_int(r))
    if k < 0.65:
        return r.choice(FLOATS)
    if k < 0.72:
        return r.choice(["True", "False", "None"])
    if k < 0.84 and depth < 2:
        n = r.randrange(0, 4)
        items = [elem(r, strs, depth + 1) for _ in range(n)]
        if n == 1:
            return f"({items[0]},)"
        return "(" + ", ".join(items) + ")"
    if k < 0.9 and strs:
        return r.choice(STRS)
    if k < 0.94:
        return f"frozenset({{{rand_int(r)}, {rand_int(r)}}})"
    return str(rand_int(r))


def lst(r: random.Random, strs: bool = True, high: int = 12) -> str:
    n = r.randrange(0, high)
    return "[" + ", ".join(elem(r, strs) for _ in range(n)) + "]"


def plain_display(r: random.Random) -> str:
    """A set display: three or more elements are numbers/bools/None/tuples of those; one or two may be str."""
    n = r.randrange(1, 9)
    strs = n <= 2
    return "{" + ", ".join(elem(r, strs) for _ in range(n)) + "}"


def setexpr(r: random.Random) -> str:
    k = r.random()
    if k < 0.3:
        return r.choice(SETS)
    if k < 0.45:
        return r.choice(FROZENS)
    if k < 0.6:
        return f"set({lst(r)})"
    if k < 0.75:
        return plain_display(r)
    if k < 0.85:
        return f"set(range({r.randrange(0, 40)}))"
    if k < 0.92:
        return f"frozenset({lst(r)})"
    return f"{{len({r.choice(SETS)}), {rand_int(r)}}}"


def iterarg(r: random.Random) -> str:
    k = r.random()
    if k < 0.4:
        return lst(r)
    if k < 0.7:
        return setexpr(r)
    if k < 0.8:
        return f"tuple({lst(r, True, 6)})"
    return r.choice(SETS + FROZENS)


def grow_loop(r: random.Random) -> list[str]:
    v = r.choice(SETS)
    n = r.choice([5, 8, 12, 30, 60, 150, 400, 1500]) if r.random() < 0.97 else 60000
    mul = r.choice([1, 2, 3, 5, 7, 8, 13, 16, 64, 1000, 1024, 100003])
    kind = r.random()
    if kind < 0.45:
        return [f"for i in range({n}):", f"    {v}.add(i * {mul})"]
    if kind < 0.6:
        return [f"for i in range({n}):", f"    {v}.add(i * {mul} - {n // 2 * mul})"]
    if kind < 0.72:
        return [f"for i in range({n}):", f"    {v}.add(i * 0.5)"]
    if kind < 0.82:
        return [f"for i in range({n}):", f"    {v}.add((i % 7, i * {mul}))"]
    if kind < 0.9:
        return [f"for i in range({n}):", f"    {v}.add(str(i * {mul}))"]
    # many dummies: add then discard most of them
    return [
        f"for i in range({n}):",
        f"    {v}.add(i * {mul})",
        f"    if i % {r.choice([2, 3, 5])} != 0:",
        f"        {v}.discard((i - 1) * {mul})",
    ]


def statement(r: random.Random) -> list[str]:
    v = r.choice(SETS)
    w = r.choice(SETS)
    k = r.random()
    if k < 0.10:
        return [f"{v}.add({elem(r, True)})"]
    if k < 0.16:
        return [f"{v}.discard({elem(r, True)})"]
    if k < 0.22:
        return [f"for x in list({w})[{(j := r.randrange(0, 6))}:{j + 1}]:", f"    {v}.discard(x)", f"    {w}.discard(x)"]
    if k < 0.26:
        return [f"for x in list({v})[{(j := r.randrange(0, 6))}:{j + 1}]:", f"    {v}.remove(x)"]
    if k < 0.32:
        return [f"if {v}:", f"    print({v}.pop())"]
    if k < 0.36:
        return [f"while len({v}) > {r.randrange(0, 5)}:", f"    {v}.pop()"]
    if k < 0.42:
        return [f"{v}.update({iterarg(r)})"] if r.random() < 0.7 else [f"{v}.update({iterarg(r)}, {iterarg(r)})"]
    if k < 0.46:
        return [f"{v}.{r.choice(['intersection_update', 'difference_update', 'symmetric_difference_update'])}({iterarg(r)})"]
    if k < 0.54:
        op = r.choice(["|", "&", "-", "^"])
        return [f"{v} = {w} {op} {setexpr(r)}"] if r.random() < 0.6 else [f"{v} = set({setexpr(r)}) {op} {w}"]
    if k < 0.60:
        op = r.choice(["|=", "&=", "-=", "^="])
        return [f"{v} {op} {setexpr(r)}"]
    if k < 0.65:
        m = r.choice(["union", "intersection", "difference", "symmetric_difference"])
        args = ", ".join(iterarg(r) for _ in range(r.choice([1, 1, 2, 3]) if m != "symmetric_difference" else 1))
        return [f"{v} = {w}.{m}({args})"]
    if k < 0.68:
        return [f"{v} = {w}.copy()"] if r.random() < 0.5 else [f"{v} = set({w})"]
    if k < 0.70:
        return [f"{v} = {w}"]  # an alias: in-place updates are visible through both names
    if k < 0.72:
        return [f"{v} = set()"] if r.random() < 0.5 else [f"{v}.clear()"]
    if k < 0.76:
        return [f"{v} = {plain_display(r)}"]
    if k < 0.79:
        return [f"{v} = set({lst(r)})"]
    if k < 0.82:
        cond = r.choice(["True", f"x != {elem(r)}", "x == x", f"x in {w}"])
        return [f"{v} = {{x for x in {iterarg(r)} if {cond}}}"]
    if k < 0.84:
        j = r.random()
        if j < 0.35:
            return [f"{v} = {{(x, 1) for x in {w}}}"]
        if j < 0.6:
            return [f"{v} = {{x for x in {w} for _ in range(2)}}"]
        # a constant display iterated by a for statement is CPython's frozenset constant, by a comprehension an ordinary display
        if j < 0.8:
            return [f"for x in {plain_display(r)}:", f"    {v}.add(x)"]
        return [f"{v} = {{x for x in {plain_display(r)}}}"]
    if k < 0.90:
        return grow_loop(r)
    if k < 0.93:
        fv = r.choice(FROZENS)
        return [f"{fv} = frozenset({iterarg(r)})"]
    if k < 0.95:
        fv = r.choice(FROZENS)
        op = r.choice(["|", "&", "-", "^"])
        return [f"{fv} = {r.choice(FROZENS)} {op} {setexpr(r)}"]
    if k < 0.97:
        return [f"{v}.add({r.choice(FROZENS)})"] if r.random() < 0.5 else [f"{v}.add(frozenset({w}))"]
    return [
        f"print({v} <= {w}, {v} < {w}, {v} == {w}, {v} >= {w}, {v} > {w}, {v} != {w}, {v}.issubset({w}), {v}.issuperset({w}), {v}.isdisjoint({w}))",
        f"print(len({v}), {elem(r, True)} in {v}, {elem(r)} not in {w}, bool({v}))",
    ]


def program(seed: int) -> str:
    r = random.Random(seed)
    lines = [f"{name} = set()" for name in SETS] + [f"{name} = frozenset()" for name in FROZENS]
    lines.append(f"a = {plain_display(r)}")
    lines.append(f"b = set({lst(r)})")
    for i in range(r.randrange(40, 90)):
        lines.extend(statement(r))
        if r.random() < 0.35:
            name = r.choice(SETS + FROZENS)
            lines.append(f"print({name})" if r.random() < 0.5 else f"print(list({name}), len({name}))")
        elif r.random() < 0.1:
            lines.append("print(a, b, c, f, g)")
    lines.append("print(a)")
    lines.append("print(b)")
    lines.append("print(c)")
    lines.append("print(f)")
    lines.append("print(g)")
    return "\n".join(lines) + "\n"


def check(seed: int, canopy: Path, work: Path) -> tuple[int, str]:
    wd = work / f"s{seed}"
    wd.mkdir(parents=True, exist_ok=True)
    src = wd / "prog.py"
    src.write_text(program(seed), encoding="utf-8")
    exp = limits.run_limited(["env", "PYTHONHASHSEED=0", sys.executable, "-X", "utf8", "-B", str(src)], 60, cwd=wd)
    if exp.rc not in (0, 1):
        return seed, f"python3 failed: {exp.err.decode(errors='replace')[-300:]}"
    b = limits.run_limited([str(canopy), str(src), "-o", str(wd / "prog.bin")], 120, cwd=wd, max_rss=6000 << 20)
    if b.rc != 0:
        return seed, f"canopy refused the program: {(b.err + b.out).decode(errors='replace')[-400:]}"
    got = limits.run_limited([str(wd / "prog.bin")], 60, cwd=wd, max_rss=1024 << 20)
    if got.limit or got.rc != exp.rc or got.out != exp.out:
        return seed, f"binary differs (rc={got.rc} vs {exp.rc}, limit={got.limit!r}); compare {src} with python3 under PYTHONHASHSEED=0"
    return seed, ""


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--canopy", required=True)
    ap.add_argument("--count", type=int, default=300)
    ap.add_argument("--seed", type=int, default=1, help="first seed")
    ap.add_argument("-j", "--jobs", type=int, default=4)
    ap.add_argument("--keep", help="folder for the generated programs (default: a temporary folder)")
    args = ap.parse_args()
    work = Path(args.keep) if args.keep else Path(tempfile.mkdtemp(prefix="canopy-fuzz-sets-"))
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
