#!/usr/bin/env python3
"""Time `setjmp` against `_setjmp` on a try-heavy program (bench/micro_try_heavy.py by default).

    python3 -I bench/setjmp_compare.py --canopy /path/to/canopy [--runs 15] [PROGRAM.py]

The C is emitted once.  The runtime is copied twice into a temporary folder, and the RT_SETJMP / RT_LONGJMP block of rt.h is rewritten in one copy to
`_setjmp` / `_longjmp` and in the other to `setjmp` / `longjmp` (on Linux, glibc and musl save no signal mask in either).  Both binaries are built the
way canopy builds them (`cc -std=c11 -O2 prog.c rt.c -lm`) and run interleaved; the table shows min and median.  Every process goes through tests/limits.py.
"""
from __future__ import annotations

import argparse
import re
import shutil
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
BLOCK = re.compile(r"#if defined\(__APPLE__\)\n#define RT_SETJMP\(b\) _setjmp\(b\)\n#define RT_LONGJMP\(b, v\) _longjmp\(b, v\)\n#else\n#define RT_SETJMP\(b\) setjmp\(b\)\n#define RT_LONGJMP\(b, v\) longjmp\(b, v\)\n#endif\n")
PLAIN = "#define RT_SETJMP(b) setjmp(b)\n#define RT_LONGJMP(b, v) longjmp(b, v)\n"
UNDERSCORE = "#define RT_SETJMP(b) _setjmp(b)\n#define RT_LONGJMP(b, v) _longjmp(b, v)\n"


def run(argv: list[str], cwd: Path | None = None) -> limits.Limited:
    r = limits.run_limited(argv, 600, cwd=cwd)
    if r.rc != 0:
        raise SystemExit(f"{argv[:3]} failed: rc={r.rc} {r.err.decode('utf-8', 'replace')[:300]}")
    return r


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("program", nargs="?", type=Path, default=ROOT / "bench" / "micro_try_heavy.py")
    ap.add_argument("--canopy", required=True, type=Path)
    ap.add_argument("--runs", type=int, default=15)
    args = ap.parse_args()
    work = Path(tempfile.mkdtemp(prefix="setjmp_cmp_"))
    c_file = work / "prog.c"
    run([str(args.canopy), str(args.program), "--emit-c", str(c_file)])
    exes: dict[str, Path] = {}
    for tag, text in (("_setjmp", UNDERSCORE), ("setjmp", PLAIN)):
        rt = work / ("rt" + tag)
        shutil.copytree(ROOT / "runtime", rt)
        header = (rt / "rt.h").read_text(encoding="utf-8")
        if not BLOCK.search(header):
            raise SystemExit("the RT_SETJMP block of runtime/rt.h is not in the form this script rewrites")
        (rt / "rt.h").write_text(BLOCK.sub(lambda _m: text, header, count=1), encoding="utf-8")
        exe = work / ("bin" + tag)
        run(["cc", "-std=c11", "-O2", "-o", str(exe), str(c_file), str(rt / "rt.c"), "-I", str(rt), "-lm"])
        exes[tag] = exe
    outs = {tag: run([str(e)]).out for tag, e in exes.items()}
    if len(set(outs.values())) != 1:
        raise SystemExit("the two builds print different output")
    times: dict[str, list[float]] = {t: [] for t in exes}
    order = list(exes)
    for k in range(args.runs):
        for tag in (order if k % 2 == 0 else order[::-1]):
            r = run([sys.executable, "-I", "-c", TIMER, str(exes[tag])])
            times[tag].append(float(r.out.decode().split()[0]))
    for tag, ts in times.items():
        print(f"{tag:8} min {min(ts):.4f}s  median {statistics.median(ts):.4f}s  ({len(ts)} runs)")
    a, b = times["_setjmp"], times["setjmp"]
    print(f"setjmp vs _setjmp: min {((min(b) / min(a)) - 1) * 100:+.1f}%, median {((statistics.median(b) / statistics.median(a)) - 1) * 100:+.1f}%")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
