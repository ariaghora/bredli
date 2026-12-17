#!/usr/bin/env python3
"""Lexer test for canopy: compares `canopy FILE --dump-tokens` with CPython's
`tokenize` module.

Interface the compiler must implement (exactly):

    canopy file.py --dump-tokens

prints one line per token to stdout, exit code 0:

    <KIND> <line>:<col> <text>

  KIND   NAME NUMBER STRING OP NEWLINE INDENT DEDENT ENDMARKER (tokenize names)
  line   1-based
  col    0-based BYTE column of the token start (not a character column)
  text   the token's source text as a JSON string, i.e. json.dumps(text) with
         its default ensure_ascii=True (so non-ASCII is written as \\uXXXX, with
         surrogate pairs above U+FFFF).  "" for DEDENT and ENDMARKER; for NEWLINE
         the text tokenize gives ("\\n", "\\r\\n", or "" at EOF without a newline);
         for INDENT the indentation whitespace.

canopy emits no NL and no COMMENT tokens, so they are dropped from tokenize's
output before comparing.  The oracle is the `tokenize` module of the python3
that runs this test: positions of DEDENT tokens and of the NEWLINE at EOF have
changed between CPython releases, so only that interpreter's answer counts.

Inputs: every tests/lexer/*.py, the byte-exact INLINE cases below (no trailing
newline, CRLF, tabs, empty file, ...), and, as free extra coverage, every
program in tests/run and tests/reject that tokenize accepts without producing
token kinds outside the list above (files with f-strings and files with
syntax errors are skipped).

Not covered: triple-quoted strings (multi-line tokens), f-strings, and
lexical errors (those are tests/reject/syntax_*.py).

Run alone:  python3 tests/lexer_test.py [--canopy PATH] [--self-check]
tests/run_tests.py runs it as part of the full suite.
"""
from __future__ import annotations

import argparse
import difflib
import io
import json
import os
import re
import sys
import tempfile
import token
import tokenize
from pathlib import Path
from typing import NamedTuple

import limits

HERE = Path(__file__).resolve().parent
KINDS = {"NAME", "NUMBER", "STRING", "OP", "NEWLINE", "INDENT", "DEDENT", "ENDMARKER"}
DROPPED = {"ENCODING", "NL", "COMMENT"}

# Byte-exact inputs that a document store could not carry faithfully.
INLINE: dict[str, bytes] = {
    "empty": b"",
    "newline_only": b"\n",
    "blank_lines_only": b"\n\n\n",
    "no_trailing_newline": b"x = 1",
    "no_trailing_newline_block": b"if x:\n    y = 1",
    "no_trailing_newline_nested": b"def f():\n    if x:\n        return 1",
    "comment_no_newline": b"x = 1  # c",
    "comment_only_no_newline": b"# only",
    "block_then_comment_no_newline": b"if x:\n    y = 1\n# c",
    "whitespace_only_lines": b"x = 1\n   \n\t\ny = 2\n  \n",
    "whitespace_only_last_line": b"x = 1\n    ",
    "crlf": b"x = 1\r\nif x:\r\n    y = (2 +\r\n         3)\r\n",
    "crlf_no_trailing": b"x = 1\r\ny = 2",
    "tabs": b"if 1:\n\tx = 1\n\tif 2:\n\t\ty = 2\n\tz = 3\nw = 4\n",
    "tab_between_tokens": b"x\t=\t1\t# c\n",
    "indented_first_comment": b"  # indented comment\nx = 1\n",
    "backslash_in_block": b"if x:\n    y = 1 + \\\n        2\nz = 3\n",
    "semicolon_trailing": b"x = 1;\n",
    "deep_eof_dedent": b"if 1:\n if 2:\n  if 3:\n   if 4:\n    x = 1\n",
    "dedent_to_middle": b"if 1:\n        if 2:\n                x = 1\n        y = 2\nz = 3\n",
    "bracket_blank_lines": b"x = [\n\n\n1,\n\n]\n",
    "comment_in_dedent_gap": b"if 1:\n    if 2:\n        x = 1\n# c\n    y = 2\n",
    "utf8_columns": "s = '\u00e9' + '\u00fc'; t = 1  # \u65e5\u672c\nu = 2\n".encode(),
    "blank_and_comment_lines": (
        b"# leading comment\n\n   # indented comment before any code\n"
        b"def f(n: int) -> int:\n    # comment at body indent\n    x = n\n\n"
        b"        # over-indented comment\n    if x:\n  # under-indented comment\n"
        b"        x = 1\n\n    # comment before return\n    return x\n\n\n"
        b"# comment at top level between defs\n\ndef g() -> None:\n    pass\n"
        b"    # comment after the last statement of the body\n"
        b"# comment at column 0 after the body\n\n\nx = f(1)  # trailing comment\n"
    ),
    "continuation_in_block": (
        b"def f() -> int:\n    return (1 +\n2 +\n        3)\n\n\nx = f()\nif x:\n"
        b"    y = [\n  1,\n            2,\n    ]\n    z = 1 + \\\n  2\nw = 0\n"
    ),
    "comment_edge_cases": (
        b"x = 1 # comment after code\nif x: # comment after colon\n"
        b"    y = 2 # comment then dedent\nz = 3\n# comment with a backslash at the end \\\nw = 4\n"
        b"# it's \"quoted\" # nested # hashes\nv = '# not a comment'\nif v:\n    u = 1\n"
        b"    # comment at body indent before dedent\n# comment at column 0 before dedent\n"
        b"t = 2\n#\n#no space\n    # indented, no code follows\n"
    ),
}


class Case(NamedTuple):
    name: str
    path: Path | None  # an existing file, or None when `data` must be written out
    data: bytes
    skippable: bool  # True: tokenize rejecting the input means "not a lexer case"


def physical_lines(text: str) -> list[str]:
    return re.findall(r"[^\r\n]*(?:\r\n|\r|\n)|[^\r\n]+", text)


def expected_dump(data: bytes) -> list[str]:
    """The token lines canopy must print for `data`, per CPython's tokenize.

    Raises ValueError, tokenize.TokenError or SyntaxError when tokenize cannot
    produce a stream in the agreed format.
    """
    lines = physical_lines(data.decode("utf-8"))
    out: list[str] = []
    for tok in tokenize.tokenize(io.BytesIO(data).readline):
        kind = token.tok_name[tok.type]
        if kind in DROPPED:
            continue
        if kind not in KINDS:
            raise ValueError(f"tokenize produced {kind}, outside the agreed token kinds")
        line, col = tok.start
        if col and 0 < line <= len(lines):
            col = len(lines[line - 1][:col].encode("utf-8"))  # char column -> byte column
        out.append(f"{kind} {line}:{col} {json.dumps(tok.string)}")
    return out


def collect_cases(root: Path) -> list[Case]:
    cases: list[Case] = []
    for p in sorted((root / "tests" / "lexer").glob("*.py")):
        cases.append(Case(f"lexer/{p.name}", p, p.read_bytes(), False))
    for name, data in INLINE.items():
        cases.append(Case(f"lexer/inline:{name}", None, data, False))
    for sub in ("run", "reject"):
        for p in sorted((root / "tests" / sub).glob("*.py")):
            cases.append(Case(f"lexer/{sub}:{p.name}", p, p.read_bytes(), True))
    return cases


def check_case(canopy: Path, case: Case, workdir: Path, timeout: float) -> tuple[str, str]:
    """Returns (status, detail); status is 'pass', 'fail' or 'skip'."""
    try:
        expected = expected_dump(case.data)
    except (ValueError, tokenize.TokenError, SyntaxError, UnicodeDecodeError) as exc:
        if case.skippable:
            return "skip", str(exc)
        return "fail", f"the oracle (tokenize) cannot tokenize this input: {exc!r}"
    path = case.path
    if path is None:
        workdir.mkdir(parents=True, exist_ok=True)
        path = workdir / (re.sub(r"[^A-Za-z0-9_]", "_", case.name) + ".py")
        path.write_bytes(case.data)
    proc = limits.run_limited([str(canopy), str(path), "--dump-tokens"], timeout)
    if proc.limit:
        return "fail", f"canopy --dump-tokens: [{proc.limit}] reached, the child process group was killed"
    stderr = proc.err.decode("utf-8", "backslashreplace").strip()
    if proc.rc != 0:
        return "fail", f"canopy --dump-tokens exited {proc.rc} (expected 0)\n{stderr}"
    got_text = proc.out.decode("utf-8", "backslashreplace")
    got = got_text.split("\n")
    if got and got[-1] == "":
        got.pop()
    if got == expected:
        return "pass", ""
    diff = list(difflib.unified_diff(expected, got, "tokenize (expected)", "canopy (got)", lineterm="", n=2))
    shown = diff[:60]
    if len(diff) > len(shown):
        shown.append(f"... {len(diff) - len(shown)} more diff lines")
    return "fail", f"{len(expected)} tokens expected, {len(got)} printed\n" + "\n".join(shown)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--canopy", default=os.environ.get("CANOPY", str(HERE.parent / "canopy")))
    ap.add_argument("--self-check", action="store_true",
                    help="only check that tokenize yields an expected stream for every input")
    ap.add_argument("--timeout", type=float, default=20.0)
    args = ap.parse_args()
    cases = collect_cases(HERE.parent)
    if args.self_check:
        bad = 0
        usable = 0
        for c in cases:
            try:
                expected_dump(c.data)
                usable += 1
            except (ValueError, tokenize.TokenError, SyntaxError, UnicodeDecodeError) as exc:
                if not c.skippable:
                    bad += 1
                    print(f"BAD {c.name}: {exc!r}")
        print(f"lexer self-check: {usable} usable inputs, {bad} bad")
        return 1 if bad else 0
    canopy = Path(args.canopy)
    if not canopy.is_file():
        print(f"error: compiler not found at {canopy} (build it, or pass --canopy / set CANOPY)")
        return 2
    passed = failed = skipped = 0
    with tempfile.TemporaryDirectory(prefix="canopy-lexer-") as tmp:
        for c in cases:
            status, detail = check_case(canopy, c, Path(tmp), args.timeout)
            if status == "pass":
                passed += 1
            elif status == "skip":
                skipped += 1
            else:
                failed += 1
                print(f"FAIL {c.name}\n{detail}\n")
    print(f"lexer: {passed} passed, {failed} failed, {skipped} skipped")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
