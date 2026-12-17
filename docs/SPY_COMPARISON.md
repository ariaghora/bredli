# SPy vs CPython on `tests/codon_gap/`

This file records what was run and what was seen. It draws no conclusion about canopy or SPy.

## Setup

- SPy: `github.com/spylang/spy`, cloned with `git clone --depth 1`, commit `a97b3d0` (2026-12-10), `version = "0.1.0"` in its `pyproject.toml`.
  It requires Python `~=3.12.0`.
- Python used for SPy: `/opt/homebrew/bin/python3.12` (a venv in `/tmp/spy_env/src/.venv`). CPython reference: `python3` 3.15.3.
- Machine: macOS, Apple Silicon.

### Install attempts (3 allowed, 2 used)

1. `pip install spylang` into a Python 3.15 venv: succeeded, but PyPI's `spylang` is version `0.0.0` and installs no `spy` command (no usable package).
2. `git clone` of the repository, then `python3.12 -m venv .venv && pip install -e .`, then `make -C spy/libspy`: succeeded.
   `python -m spy execute hello.spy` printed `3` (exit 0), so SPy works. SPy's C backend (`python -m spy build`) failed on the
   default GC setting because bdw-gc (`gc.h`) is not installed (the README lists bdw-gc as a prerequisite). `--gc none` builds, and was used for the second mode below.
   No third attempt was needed.

## Method

- Each of the 20 programs of `tests/codon_gap/` was copied unchanged to `/tmp/spy_env/gap/<name>/<name>.spy` (only the extension differs).
- Two SPy modes were run on each: `python -m spy execute FILE.spy` (the interpreter, SPy's default command) and
  `python -m spy build --gc none -x FILE.spy` (generate C, compile, execute).
- Every child ran through `/tmp/canopy_limits/safe_run.py`: 120 s time limit, 2 GiB resident-memory cap, 1 MiB output cap, process-group kill.
  No limit was hit. The reference is `python3 -I FILE.py` (exit 0 for all 20).
- *matched* = stdout byte-identical to `python3` and equal exit code.
- The run script was a throwaway file in the run's scratch copy (not kept in the repository); results are in `/tmp/spy_env/results.json` (outside the repository).

## Result

**SPy matched `python3` on 0 of 20 programs, in both modes. All 20 were rejected before any program code ran.**
The step-1 stop condition (15 or more matches) did not fire.

SPy's own message is the same in both modes. The column "first error" is SPy's first error line; the position is the statement it points at.

| Program | accepted | stdout + exit match | first error (SPy) |
|---|---|---|---|
| attr_class_outside | rejected | no | `AssertionError` (Python traceback from `spy/parser.py` line 581, `from_py_global_Assign`: a module-level statement that is not an assignment) |
| attr_delete | rejected | no | `ParseError: only function and variable definitions are allowed at global scope` (line 9, `print(hasattr(it, 'b'))`) |
| attr_instance_outside | rejected | no | `AssertionError` (same place as `attr_class_outside`) |
| dict_mixed | rejected | no | `ParseError: only function and variable definitions are allowed at global scope` |
| dict_order | rejected | no | `ParseError: only function and variable definitions are allowed at global scope` (line 3, a module-level `for`) |
| func_replace_globals | rejected | no | `ParseError: only function and variable definitions are allowed at global scope` |
| func_replace_module | rejected | no | `ParseError: only function and variable definitions are allowed at global scope` |
| list_mixed | rejected | no | `ParseError: only function and variable definitions are allowed at global scope` |
| method_assign_class | rejected | no | `ParseError: only function and variable definitions are allowed at global scope` |
| method_assign_instance | rejected | no | `ParseError: not implemented yet: Lambda` (line 9, `a.show = lambda: ...`) |
| method_replace | rejected | no | `ParseError: only function and variable definitions are allowed at global scope` |
| nested_json_like | rejected | no | `ParseError: not implemented yet: GeneratorExp` (line 30, `sum(total(v) for v in x.values())`) |
| setattr_computed | rejected | no | `ParseError: only function and variable definitions are allowed at global scope` |
| unicode_strings | rejected | no | `ParseError: only function and variable definitions are allowed at global scope` |
| union_return | rejected | no | `ParseError: only function and variable definitions are allowed at global scope` |
| union_typing | rejected | no | `ParseError: only function and variable definitions are allowed at global scope` |
| untyped_params | rejected | no | `ParseError: only function and variable definitions are allowed at global scope` |
| var_two_types | rejected | no | `ParseError: only function and variable definitions are allowed at global scope` |
| var_two_types_in_function | rejected | no | `ParseError: only function and variable definitions are allowed at global scope` (line 12, `print(f(4))`) |
| var_types_branch | rejected | no | `ParseError: only function and variable definitions are allowed at global scope` |

Counts (both modes identical): accepted 0, rejected 20, matched 0, mismatched 0 (nothing was accepted).

### What the errors say about the comparison

- The 20 errors split as: 16 are `ParseError: only function and variable definitions are allowed at global scope` (the programs are scripts with
  module-level `print(...)`, `for` and `if` statements, which SPy does not allow); 2 are an `AssertionError` inside `spy/parser.py`
  (`attr_class_outside`, `attr_instance_outside`: a module-level statement that is not an assignment, reached without a user-facing message);
  2 are `not implemented yet` for a construct (`Lambda` in `method_assign_instance`, `GeneratorExp` in `nested_json_like`).
- Because every program stopped at the parser, nothing here says how SPy would treat the dynamic features themselves (class or instance changes,
  mixed-type containers) had the programs been written with a `main()` function. The program text was not changed, as the task requires.
