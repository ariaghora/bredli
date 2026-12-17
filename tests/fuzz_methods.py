#!/usr/bin/env python3
"""Random differential test of the method calls on typed str / list / dict / tuple receivers (and on receivers of unknown type).

    python3 tests/fuzz_methods.py --canopy /tmp/x/canopy [--programs 200] [--seed 1] [--keep DIR]

Each program makes N random statements that print the result of one method call with random arguments drawn from small pools
(ASCII and non-ASCII strings, negative and out-of-range indices, empty strings, keyword forms). Calls that CPython rejects with an
exception are not generated (the compared program must exit 0 on both sides), so the pools are built to keep every call valid.
The program is compiled with canopy and run; stdout and exit code are compared with python3.  Every process goes through
tests/limits.py.  Exit status 0 when every program agrees.
"""
import argparse
import random
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import limits  # noqa: E402

TEXTS = ["", "a", "abc", "a b  c", " x y ", "hello world", "héllo wörld", "世界 世", "aaaa", "ab,cd,,ef", "A1b2C3",
         "line1\nline2\r\nline3\r", "\t tab\tbed ", "ǆemo ß", "ΣΑΣ", "x" * 40 + " " + "y" * 3]
SUBS = ["", "a", "b", "l", "o", " ", ",", "ab", "aa", "é", "ör", "世", "zz", "\n", "x" * 5]
IDX = [-50, -3, -1, 0, 1, 2, 5, 40, 99]
CHARS = ["*", ".", "-", "é", "世"]


def lit(s: str) -> str:
    return repr(s)


def str_call(r: random.Random, recv: str) -> str:
    k = r.randrange(40)
    sub, sub2 = lit(r.choice(SUBS)), lit(r.choice(SUBS))
    a, b = r.choice(IDX), r.choice(IDX)
    if k == 0:
        return f"{recv}.split()"
    if k == 1:
        return f"{recv}.split({sub})" if sub != "''" else f"{recv}.split()"
    if k == 2:
        return f"{recv}.split(maxsplit={r.choice([-1, 0, 1, 2, 7])})"
    if k == 3:
        return f"{recv}.rsplit({sub if sub != chr(39) * 2 else 'None'}, {r.choice([-1, 0, 1, 2, 7])})"
    if k == 4:
        return f"{recv}.splitlines({r.choice(['', 'True', 'keepends=True', 'False'])})"
    if k == 5:
        return f"{sub}.join({recv}.split())"
    if k == 6:
        return f"{recv}.strip({sub if r.random() < 0.5 else ''})"
    if k == 7:
        return f"{recv}.lstrip({sub if r.random() < 0.5 else ''})"
    if k == 8:
        return f"{recv}.rstrip({sub if r.random() < 0.5 else ''})"
    if k == 9:
        return f"{recv}.replace({sub}, {sub2}{', ' + str(r.choice([-1, 0, 1, 2])) if r.random() < 0.5 else ''})"
    if k == 10:
        return f"{recv}.startswith({sub}{', ' + str(a) if r.random() < 0.5 else ''})"
    if k == 11:
        return f"{recv}.endswith(({sub}, {sub2}){', ' + str(a) + ', ' + str(b) if r.random() < 0.5 else ''})"
    if k == 12:
        return f"{recv}.find({sub}{', ' + str(a) if r.random() < 0.6 else ''}{', ' + str(b) if r.random() < 0.3 else ''})"
    if k == 13:
        return f"{recv}.rfind({sub}{', ' + str(a) if r.random() < 0.6 else ''}{', ' + str(b) if r.random() < 0.3 else ''})"
    if k == 14:
        return f"{recv}.count({sub}{', ' + str(a) if r.random() < 0.6 else ''}{', ' + str(b) if r.random() < 0.3 else ''})"
    if k == 15:
        return f"{recv}.partition({sub if sub != chr(39) * 2 else repr('a')})"
    if k == 16:
        return f"{recv}.rpartition({sub if sub != chr(39) * 2 else repr('a')})"
    if k == 17:
        return f"{recv}.ljust({r.choice(IDX)}, {lit(r.choice(CHARS))})"
    if k == 18:
        return f"{recv}.rjust({r.choice(IDX)})"
    if k == 19:
        return f"{recv}.center({r.choice(IDX)}, {lit(r.choice(CHARS))})"
    if k == 20:
        return f"{recv}.zfill({r.choice(IDX)})"
    if k == 21:
        return f"{recv}.expandtabs({r.choice(['', '0', '1', '4', 'tabsize=3'])})"
    if k == 22:
        return f"{recv}.removeprefix({sub})"
    if k == 23:
        return f"{recv}.removesuffix({sub})"
    names = ["isalpha", "isalnum", "isdigit", "isdecimal", "isnumeric", "isidentifier", "isupper", "islower", "istitle", "isprintable",
             "isspace", "isascii", "title", "capitalize", "swapcase", "casefold", "upper", "lower"]
    return f"{recv}.{r.choice(names)}()"


def list_calls(r: random.Random, name: str) -> list[str]:
    out = []
    for _ in range(r.randrange(2, 6)):
        k = r.randrange(12)
        v = r.randrange(-3, 6)
        if k == 0:
            out.append(f"{name}.append({v})")
        elif k == 1:
            out.append(f"{name}.insert({r.choice(IDX)}, {v})")
        elif k == 2:
            out.append(f"{name}.extend([{v}, {v + 1}])")
        elif k == 3:
            out.append(f"print({name}.pop())" if True else "")
            out.append(f"{name}.append({v})")
        elif k == 4:
            out.append(f"{name}.reverse()")
        elif k == 5:
            out.append(f"{name}.sort({r.choice(['', 'reverse=True', 'key=lambda q: q % 3', 'key=lambda q: -q, reverse=True', 'key=lambda q: q * q'])})")
        elif k == 6:
            out.append(f"print({name}.count({v}), {name}.index({name}[0]), {name}.copy())")
        elif k == 7:
            out.append(f"{name}.append({name}.count({v}))")
        elif k == 8:
            out.append(f"print({name}.pop(0))")
            out.append(f"{name}.append({v})")
        elif k == 9:
            out.append(f"{name}.remove({name}[-1])")
            out.append(f"{name}.append({v})")
        elif k == 10:
            out.append(f"{name}.clear()")
            out.append(f"{name}.extend([{v}, 1, 2])")
        else:
            out.append(f"print({name})")
    out.append(f"print({name}, len({name}))")
    return out


def program(seed: int, stmts: int) -> str:
    r = random.Random(seed)
    lines = ["xs: list[int] = [3, 1, 2]", "d: dict[str, int] = {'a': 1, 'b': 2}", "t = (1, 2, 2, 3)", "ys = ['b', 'a', 'c']"]
    for k in range(stmts):
        kind = r.randrange(10)
        if kind < 6:
            text = r.choice(TEXTS)
            if r.random() < 0.5:
                lines.append(f"s{k}: str = {lit(text)}")
                lines.append(f"print({str_call(r, f's{k}')})")
            else:
                lines.append(f"print({str_call(r, lit(text))})")
        elif kind == 6:
            lines.extend(list_calls(r, "xs"))
        elif kind == 7:
            key = lit(r.choice(["a", "b", "c", "zz"]))
            lines.append(r.choice([f"print(d.get({key}), d.get({key}, 7))", f"print(d.setdefault({key}, 5), d)", f"d.pop({key}, None)",
                                   f"d.update({{{key}: {r.randrange(9)}}})", "print(d.copy(), list(d.keys()), len(d))",
                                   f"print(d.popitem(), len(d))" if False else "print(len(d))"]))
        elif kind == 8:
            lines.append(f"print(t.count({r.randrange(1, 4)}), t.index({r.randrange(1, 4)}), t.index(2, 1))")
        else:
            text = r.choice(TEXTS)
            lines.append(f"for w in {lit(text)}.split():")
            lines.append(f"    print({str_call(r, 'w')}, w.strip().upper())")
            lines.append(f"ys.sort({r.choice(['', 'reverse=True', 'key=lambda q: q[::-1]'])})")
            lines.append("print(ys)")
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--canopy", required=True)
    ap.add_argument("--programs", type=int, default=100)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--stmts", type=int, default=30)
    ap.add_argument("--keep", default=None, help="directory that keeps the failing programs")
    args = ap.parse_args()
    agree = bad = skipped = 0
    with tempfile.TemporaryDirectory(prefix="fuzz_methods_") as tmp:
        for i in range(args.programs):
            src = Path(tmp) / f"p{i}.py"
            src.write_text(program(args.seed + i, args.stmts), encoding="utf-8")
            py = limits.run_limited([sys.executable, "-I", str(src)], 30)
            if py.rc != 0:                      # a call that CPython rejects: the generator should not produce it; skip and report
                skipped += 1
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
    print(f"programs {args.programs}: agree {agree}, differ/fail {bad}, python3 rejected the program {skipped}")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
