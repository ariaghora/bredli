#!/usr/bin/env python3
"""Random differential test of tuple unpacking: canopy against python3.  Standard library only.

Each program is a list of statements that bind random nested tuple/list targets (with starred slots) to random nested values
and print what was bound:  `T = V` (display on the right: the compile-time fast path), `T = x` (a variable: the run-time
rt_unpack path), `n = T = V` (chained), `for T in [V, V]`, and comprehensions `[... for T in [V, V]]`.  Targets are plain
names, subscripts of a list and fields of an object.  With probability 0.2 the last statement has a target with one name too
many, so the ValueError text and the exit code are compared as well (stdout and exit code only, like the other tests).

    python3 tests/fuzz_unpack.py --canopy /path/to/canopy [--count 200] [--seed 1] [-j 4] [--keep DIR]

Exit code 1 when any program differs.  Every child process runs through tests/limits.py (time, memory and output limits).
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


class Gen:
    def __init__(self, r: random.Random) -> None:
        self.r = r
        self.names = 0
        self.bound: list[str] = []

    def shape(self, depth: int) -> object:
        """None is a leaf; a list is a sequence of shapes."""
        if depth >= 2 or self.r.random() < 0.45:
            return None
        return [self.shape(depth + 1) for _ in range(self.r.randint(1, 3))]

    def leaf(self) -> str:
        return self.r.choice(["1", "2", "-7", "3.5", '"s"', '"é"', "None", "True", "[1, 2]", "(3, 4)", "{1: 2}"])

    def new_name(self) -> str:
        self.names += 1
        n = f"v{self.names}"
        self.bound.append(n)
        return n

    def target(self, shape: object) -> tuple[str, str]:
        """Returns (target text, value text) for a value that the target matches."""
        if shape is None:
            if self.r.random() < 0.15:
                return f"lst[{self.r.randrange(3)}]", self.leaf()
            if self.r.random() < 0.1:
                return "obj.f", self.leaf()
            return self.new_name(), self.leaf()
        assert isinstance(shape, list)
        star_at = self.r.randrange(len(shape)) if self.r.random() < 0.3 else -1
        targets: list[str] = []
        values: list[str] = []
        for i, s in enumerate(shape):
            if i == star_at:
                targets.append("*" + self.new_name())
                values += [self.leaf() for _ in range(self.r.randint(0, 3))]
                continue
            tt, vv = self.target(s)
            targets.append(tt)
            values.append(vv)
        if self.r.random() < 0.5:
            t = "(" + ", ".join(targets) + ("," if len(targets) == 1 else "") + ")"
        else:
            t = "[" + ", ".join(targets) + "]"
        if self.r.random() < 0.5:
            v = "(" + ", ".join(values) + ("," if len(values) == 1 else "") + ")"
        else:
            v = "[" + ", ".join(values) + "]"
        return t, v

    def show(self, start: int) -> str:
        names = self.bound[start:]
        return f"print({', '.join(names)})" if names else "pass"


def program(seed: int) -> str:
    r = random.Random(seed)
    g = Gen(r)
    out = ["class O:\n    def __init__(self) -> None:\n        self.f = 0\n\n\nobj = O()\nlst = [0, 0, 0]\n"]
    for k in range(r.randint(4, 12)):
        shape = [g.shape(1) for _ in range(r.randint(1, 4))]
        start = len(g.bound)
        kind = r.choice(["assign", "assign", "var", "chain", "for", "comp"])
        t, v = g.target(shape)
        if kind == "assign":
            out.append(f"{t} = {v}\n")
        elif kind == "var":
            out.append(f"x{k} = {v}\n{t} = x{k}\n")
        elif kind == "chain":
            n = g.new_name()
            out.append(f"{n} = {t} = {v}\n")
        elif kind == "for":
            out.append(f"for {t} in [{v}, {v}]:\n    {g.show(start)}\n")
            out.append(f"{g.show(start)}\n")
            continue
        else:
            names = g.bound[start:]
            if "lst[" in t or "obj." in t or not names:
                out.append(f"{t} = {v}\n")
            else:
                out.append(f"print([({', '.join(names)},) for {t} in [{v}, {v}]])\n")
                continue
        out.append(f"{g.show(start)}\nprint(lst, obj.f)\n")
    if r.random() < 0.2:
        t, v = g.target([g.shape(1) for _ in range(r.randint(1, 3))])
        inner = t[1:-1].rstrip(",")
        out.append(f"{t[0]}{inner}, wrong{t[-1]} = {v}\n")
    return "".join(out)


def check(seed: int, canopy: Path, work: Path) -> tuple[int, str]:
    wd = work / f"s{seed}"
    wd.mkdir(parents=True, exist_ok=True)
    src = wd / "prog.py"
    src.write_text(program(seed), encoding="utf-8")
    exp = limits.run_limited([sys.executable, "-X", "utf8", "-B", str(src)], 30, cwd=wd)
    if exp.rc not in (0, 1):
        return seed, f"python3 failed: {exp.err.decode(errors='replace')[-300:]}"
    b = limits.run_limited([str(canopy), str(src), "-o", str(wd / "prog.bin")], 120, cwd=wd)
    if b.rc != 0:
        return seed, f"canopy refused the program: {(b.err + b.out).decode(errors='replace')[-400:]}"
    got = limits.run_limited([str(wd / "prog.bin")], 30, cwd=wd, max_rss=512 << 20)
    if got.limit or got.rc != exp.rc or got.out != exp.out:
        return seed, f"binary differs (rc={got.rc} vs {exp.rc}, limit={got.limit!r}); compare {src} with python3"
    return seed, ""


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--canopy", required=True)
    ap.add_argument("--count", type=int, default=200)
    ap.add_argument("--seed", type=int, default=1, help="first seed")
    ap.add_argument("-j", "--jobs", type=int, default=4)
    ap.add_argument("--keep", help="folder for the generated programs (default: a temporary folder)")
    args = ap.parse_args()
    work = Path(args.keep) if args.keep else Path(tempfile.mkdtemp(prefix="canopy-fuzz-unpack-"))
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
