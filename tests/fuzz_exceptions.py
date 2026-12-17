#!/usr/bin/env python3
"""Random differential test of exception control flow: try / except / else / finally, break / continue / return through finally,
re-raise, `raise ... from ...`, handlers that raise, exceptions across calls and loops, user exception classes with inheritance.

    python3 tests/fuzz_exceptions.py --canopy /tmp/x/canopy [--programs 200] [--seed 1] [--keep DIR] [--cc WRAPPER]

Each program defines a few exception classes and functions f0..fK; the body of fI is a random statement list that may call fJ (J < I,
so every program terminates), raise, divide by something that can be zero, and nest try statements and loops.  The functions print what
they do ("log" lines), so the order in which handlers, else clauses and finally blocks run is part of the output.  The main part calls
every function with several arguments inside a catch-all that prints the class and message of what escaped.  The program is compiled with
canopy and run; stdout and exit code are compared with python3.  The generator never puts break / continue / return in a finally
block (CPython 3.14 warns about it).  Every process goes through tests/limits.py.  Exit status 0 when every program agrees.
"""
import argparse
import random
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import limits  # noqa: E402

HEADER = '''class AppError(Exception):
    pass


class SubError(AppError):
    pass


class CodeError(AppError):
    def __init__(self, msg: str, code: int) -> None:
        super().__init__(msg)
        self.code = code


'''

BUILTINS = ["ValueError", "KeyError", "IndexError", "ZeroDivisionError", "RuntimeError", "TypeError", "LookupError", "ArithmeticError", "Exception"]
CUSTOM = ["AppError", "SubError"]
CATCHABLE = BUILTINS + CUSTOM + ["CodeError"]


class Gen:
    def __init__(self, seed: int) -> None:
        self.r = random.Random(seed)
        self.tag = 0

    def next_tag(self) -> str:
        self.tag += 1
        return f"t{self.tag}"

    def exc_expr(self) -> str:
        r = self.r
        k = r.randrange(10)
        if k < 5:
            return f"{r.choice(BUILTINS)}({self.next_tag()!r})"
        if k < 8:
            return f"{r.choice(CUSTOM)}({self.next_tag()!r})"
        return f"CodeError({self.next_tag()!r}, {r.randrange(5)})"

    def handler_types(self) -> str:
        r = self.r
        if r.random() < 0.25:
            return "(" + ", ".join(r.sample(CATCHABLE, 2)) + ")"
        return r.choice(CATCHABLE)

    def stmts(self, depth: int, fidx: int, in_loop: bool, in_handler: bool, count: int) -> list[str]:
        out: list[str] = []
        for _ in range(count):
            out.extend(self.stmt(depth, fidx, in_loop, in_handler))
        return out

    def block(self, depth: int, fidx: int, in_loop: bool, in_handler: bool, lo: int = 1, hi: int = 3) -> list[str]:
        body = self.stmts(depth + 1, fidx, in_loop, in_handler, self.r.randint(lo, hi))
        return ["    " + line for line in body]

    def stmt(self, depth: int, fidx: int, in_loop: bool, in_handler: bool) -> list[str]:
        r = self.r
        k = r.randrange(16 if depth < 3 else 9)
        if k == 0 or k == 1:
            return [f"print({self.next_tag()!r}, n)"]
        if k == 2:
            return [f"raise {self.exc_expr()}"]
        if k == 3:
            return [f"acc = acc + 10 // (n - {r.randrange(-1, 4)})"]
        if k == 4 and fidx > 0:
            return [f"acc = acc + f{r.randrange(fidx)}(n + {r.randrange(3)})"]
        if k == 5:
            return [f"if n % {r.randint(2, 3)} == {r.randrange(2)}:", f"    return acc + {r.randrange(10)}"]
        if k == 6 and in_loop:
            return [f"if i == {r.randrange(3)}:", f"    {r.choice(['break', 'continue'])}"]
        if k == 7 and in_handler:
            return [r.choice(["raise", f"raise {self.exc_expr()} from e", f"raise {self.exc_expr()} from None"])]
        if k == 8:
            return ["xs = [1, 2, 3]", f"acc = acc + xs[n - {r.randrange(0, 4)}]"]
        if k in (9, 10, 11):
            return self.try_stmt(depth, fidx, in_loop, in_handler)
        if k in (12, 13):
            return ["for i in range(3):"] + self.block(depth, fidx, True, in_handler)
        if k == 14:
            return ["d = {'a': 1}", f"acc = acc + d[{r.choice(['a', 'b'])!r}]"]
        return [f"if n > {r.randrange(0, 4)}:"] + self.block(depth, fidx, in_loop, in_handler)

    def try_stmt(self, depth: int, fidx: int, in_loop: bool, in_handler: bool) -> list[str]:
        r = self.r
        out = ["try:"]
        out += self.block(depth, fidx, in_loop, in_handler)
        nh = r.randint(0, 2)
        has_finally = r.random() < 0.4 or nh == 0
        for _ in range(nh):
            name = " as e" if r.random() < 0.7 else ""
            out.append(f"except {self.handler_types()}{name}:")
            body = self.block(depth, fidx, in_loop, name != "")
            if name:
                body.insert(0, f"    print('h', {self.next_tag()!r}, type(e).__name__)")
            else:
                body.insert(0, f"    print('h', {self.next_tag()!r})")
            out += body
        if nh > 0 and r.random() < 0.4:
            out.append("else:")
            out += self.block(depth, fidx, in_loop, False)
        if has_finally:
            out.append("finally:")
            fin = [f"    print('f', {self.next_tag()!r})"]
            if r.random() < 0.3:
                fin += ["    " + line for line in self.simple_nonexit(depth, fidx)]
            out += fin
        return out

    def simple_nonexit(self, depth: int, fidx: int) -> list[str]:
        r = self.r
        if r.random() < 0.5:
            return [f"acc = acc + {r.randrange(5)}"]
        return ["try:", f"    raise {self.exc_expr()}", f"except {self.handler_types()}:", f"    print('fh', {self.next_tag()!r})"]

    def function(self, fidx: int) -> str:
        lines = [f"def f{fidx}(n: int) -> int:", "    acc = 0"]
        body = self.stmts(0, fidx, False, False, self.r.randint(2, 5))
        lines += ["    " + line for line in body]
        lines.append("    return acc")
        return "\n".join(lines) + "\n\n\n"


def program(seed: int) -> str:
    g = Gen(seed)
    nfun = g.r.randint(2, 4)
    parts = [HEADER]
    for i in range(nfun):
        parts.append(g.function(i))
    parts.append("for k in range(-1, 5):\n")
    for i in range(nfun):
        parts.append("    try:\n")
        parts.append(f"        print('call', {i}, k, f{i}(k))\n")
        parts.append("    except BaseException as ex:\n")
        parts.append(f"        print('top', {i}, k, type(ex).__name__, ex)\n")
    return "".join(parts)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--canopy", required=True)
    ap.add_argument("--programs", type=int, default=100)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--keep", default=None, help="directory that keeps the failing programs")
    ap.add_argument("--cc", default=None, help="C compiler (or a wrapper script) passed to canopy as --cc, e.g. one that rewrites -O2 to -O1")
    args = ap.parse_args()
    agree = bad = skipped = 0
    with tempfile.TemporaryDirectory(prefix="fuzz_exceptions_") as tmp:
        for i in range(args.programs):
            src = Path(tmp) / f"p{i}.py"
            src.write_text(program(args.seed + i), encoding="utf-8")
            py = limits.run_limited([sys.executable, "-I", str(src)], 30)
            if py.rc != 0:
                skipped += 1
                print(f"[{args.seed + i}] python3 rc={py.rc}: {py.err.decode(errors='replace').strip().splitlines()[-1:]}")
                continue
            exe = Path(tmp) / f"p{i}"
            cmd = [args.canopy, "-w", str(src), "-o", str(exe)] + (["--cc", args.cc] if args.cc else [])
            c = limits.run_limited(cmd, 180, max_rss=6000 << 20)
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
    print(f"programs {args.programs}: agree {agree}, differ/fail {bad}, python3 rejected the program {skipped}")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
