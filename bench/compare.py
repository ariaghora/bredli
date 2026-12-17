#!/usr/bin/env python3
"""Compare two canopy compilers on bench/*.py: build each program with both, check the outputs agree, then time them interleaved.

    python3 -I bench/compare.py --base /path/to/old/canopy --new /path/to/new/canopy [--runs 7] [--rerun 31] [--threshold 5] [--only SUBSTR ...]

Pass 1 runs every program `--runs` times with each compiler's binary, alternating base and new inside each round and flipping which goes first from
one round to the next.  A program whose best times differ by more than `--threshold` percent is run again `--rerun` times, interleaved the same way,
and the table shows the min and the median of that second pass.  The time is the wall time of the child alone: a small timer process starts the
program and prints the elapsed seconds, so the poll interval of tests/limits.py is not part of the number.  Every process runs through
tests/limits.py run_limited.  Standard library only.
"""
from __future__ import annotations

import argparse
import statistics
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
import limits  # noqa: E402

TIMER = ("import subprocess,sys,time\n"
         "t=time.perf_counter()\n"
         "r=subprocess.run([sys.argv[1]],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)\n"
         "print(repr(time.perf_counter()-t), r.returncode)\n")
MEM = 3 * 1024 ** 3


def build(canopy: Path, src: Path, work: Path) -> Path | None:
    work.mkdir(parents=True, exist_ok=True)
    exe = work / src.stem
    r = limits.run_limited([str(canopy), str(src), "-o", str(exe)], 300, cwd=work, max_rss=MEM)
    if r.rc != 0:
        print(f"build failed: {canopy} {src.name}: {r.err.decode('utf-8', 'replace').strip()[:300]}")
        return None
    return exe


def output(exe: Path) -> tuple[int | None, bytes]:
    r = limits.run_limited([str(exe)], 600, max_rss=MEM)
    return r.rc, r.out


def timed(exe: Path) -> float:
    r = limits.run_limited([sys.executable, "-I", "-c", TIMER, str(exe)], 600, max_rss=MEM)
    parts = r.out.decode().split()
    if r.rc != 0 or len(parts) != 2:
        raise SystemExit(f"timer failed for {exe}: rc={r.rc} limit={r.limit} {r.err.decode('utf-8', 'replace')[:200]}")
    return float(parts[0])


def rounds(base: Path, new: Path, n: int) -> tuple[list[float], list[float]]:
    b: list[float] = []
    w: list[float] = []
    for k in range(n):
        if k % 2 == 0:
            b.append(timed(base))
            w.append(timed(new))
        else:
            w.append(timed(new))
            b.append(timed(base))
    return b, w


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True, type=Path)
    ap.add_argument("--new", required=True, type=Path)
    ap.add_argument("--runs", type=int, default=7)
    ap.add_argument("--rerun", type=int, default=31)
    ap.add_argument("--threshold", type=float, default=5.0)
    ap.add_argument("--only", nargs="*", default=[])
    ap.add_argument("--dir", type=Path, default=ROOT / "bench")
    args = ap.parse_args()
    work = Path(tempfile.mkdtemp(prefix="canopy_bench_"))
    progs = sorted(p for p in args.dir.glob("*.py") if not p.name.endswith("compare.py") and (not args.only or any(s in p.name for s in args.only)))
    built: list[tuple[Path, Path, Path]] = []
    bad = 0
    for p in progs:
        eb, en = build(args.base, p, work / "base"), build(args.new, p, work / "new")
        if eb is None or en is None:
            bad += 1
            continue
        ob, on = output(eb), output(en)
        if ob[0] != 0 or ob != on:
            print(f"OUTPUT DIFFERS {p.name}: base rc={ob[0]} {len(ob[1])} bytes, new rc={on[0]} {len(on[1])} bytes")
            bad += 1
            continue
        built.append((p, eb, en))
    print(f"{len(built)} programs built with both compilers, outputs identical ({bad} problems)")
    print(f"{'program':22} {'base best':>10} {'new best':>10} {'change':>8}   rerun ({args.rerun}): {'base min/med':>16} {'new min/med':>16} {'change(min)':>12} {'change(med)':>12}")
    for p, eb, en in built:
        b, w = rounds(eb, en, args.runs)
        ch = (min(w) / min(b) - 1) * 100
        line = f"{p.stem:22} {min(b):10.4f} {min(w):10.4f} {ch:+7.1f}%"
        if abs(ch) > args.threshold:
            b2, w2 = rounds(eb, en, args.rerun)
            c1 = (min(w2) / min(b2) - 1) * 100
            c2 = (statistics.median(w2) / statistics.median(b2) - 1) * 100
            line += f"   {min(b2):7.4f}/{statistics.median(b2):7.4f} {min(w2):7.4f}/{statistics.median(w2):7.4f} {c1:+11.1f}% {c2:+11.1f}%"
        print(line, flush=True)
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
