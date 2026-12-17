# canopy status after milestone 3 (milestone 2 follows the milestone-3 section)

This file records what was run and what was seen. Where a number comes from a worker's own report and I did not run it again, it says so.
The milestone-1 status is kept below, after section M2.15. Round 4 (the person's decisions on `import sys` and `str % args`), round 5 (the audit of runtime fallbacks, M2.14) and round 6 (the person's answers to the round-5 questions and the new nesting limit, M2.10 and M2.15) are included throughout.

Head when the last full test run below was made: `revision-000000000000014c` (round 7, string appends, M2.16). The commits after it change only `docs/NUITKA_COMPARISON.md` and `docs/STATUS.md`.
Machine: macOS, Apple Silicon. CPython: `python3` 3.15.3 (no 3.12 installed). Odin `dev-2026-12:709b1cf51`.

## Known gaps and next steps

## Milestone 5: exceptions (F1) and the class core (F5), final checks

Checks below ran on the build of repository head `revision-000000000000026b` (`odin build src -out:/tmp/cw/v3/canopy -vet -strict-style`, exit 0, no warnings), CPython `python3` 3.15.3, Linux checks with `gcc:14` in Docker (`--rm --memory=2g --pids-limit=256`, `-std=c11 -Wall -Wextra -Werror -O2 -lm`).
Every process ran under `/tmp/canopy_limits/capped.py` or `tests/limits.py`. Other tasks committed after `revision-000000000000026b` (for example a change to `ck_annotation` at `revision-000000000000026e`); the results here do not cover those commits (not checked).

* Full run, `python3 tests/run_tests.py --require-mypy --canopy /tmp/cw/v3/canopy`: run 508, multi 9, warnings 48, dynamic 345, gap 20, reject 379, runtime 61, smoke 4, lexer 890 (8 skipped), mypy 568, limits 8: **TOTAL 2840 passed, 0 failed**; limit failures: TIMEOUT 0, MEMORY LIMIT 0, OUTPUT LIMIT 0.
* Linux GCC 14 with `-Werror`: tests/run, dynamic, codon_gap, warnings and multi, 910 programs emitted, **910 match python3 (stdout and exit code), 0 rejected, 0 compile failures**; the 120 fuzz programs `fz_7000`..`fz_7119`: **120 match**.
  Before the volatile-temporaries change GCC 14 refused 2 test programs and 30 of the 120 fuzz programs with `-Wclobbered` (see DESIGN M5, "Emitted code").
* Exception fuzzer `tests/fuzz_exceptions.py`: `--programs 300 --seed 100` at the default `-O2`: **agree 300, differ 0**; `--programs 60 --seed 1`: **agree 60, differ 0**. Earlier in this task (before the last emitter change, not re-run): 200 programs at `-O1` (seed 5000): agree 200.
* `bench/` (best of 7 runs, interleaved, previous milestone's compiler `/tmp/canopy-m4/canopy` vs this build): class_particles 0.234 s → 0.238 s, float_mandel 0.025 → 0.026, genexp_reduce 0.110 → 0.110, int_collatz 0.135 → 0.145, list_dict_sieve 0.073 → 0.073, recursion_fib 0.110 → 0.111, string_append 0.013 → 0.012, string_index 0.073 → 0.074, value_tree 0.123 → 0.127, value_untyped 0.051 → 0.061 (`genexp_any_all` does not compile with the old compiler, so it has no baseline).
  The three largest moves were repeated with 31 interleaved runs (min / median): value_untyped 0.0488 / 0.0624 → 0.0552 / 0.0626, int_collatz 0.1363 / 0.1464 → 0.1363 / 0.1489, float_mandel 0.0242 / 0.0257 → 0.0242 / 0.0268. The emitted C for int_collatz, float_mandel, list_dict_sieve, recursion_fib, string_append, string_index and value_untyped is byte-identical between the two compilers, so those differences are timer noise of one binary.
* `docs/STDLIB_SURVEY.md` files, `canopy <file> --emit-c`: **0 of 35 compile**; first error per file (these are the file's first rejected construct, not a count): random `150:43` integer literal does not fit in 64 bits; bisect `112:5` import inside a function; operator `118:14` `@`; os `79:9` `del` of a plain name; abc `92:5` nested class; _py_abc `35:47` positional-only `/`; _weakrefset `15:9` nested function; _collections_abc `39:21` `...`; types `15:5` nested function; stat `168:9` `for ... else`; posixpath `45:16` bytes literal; genericpath `85:23` `/`; ntpath `36:16` bytes literal; heapq `330:11` `*iterables`; functools `208:5` nested class; string `82:5` decorator; textwrap `78:21` `compile`; fractions `23:1` decorator; statistics `243:5` nested function; copy `100:34` star argument; dataclasses `8:6` `lazy import`; enum `106:5` nested function; collections `35:6` `lazy from`; json `121:40` `**kw`; json.decoder/encoder/scanner `compile`; numbers `37:13` `metaclass=`; reprlib `12:5` nested function; keyword `64:13` dunder attribute; copyreg `63:5` `for ... else`; re `141:1` decorator; re._parser `83:5` decorator; re._compiler `296:32` bytes literal; re._constants `46:27` bytes literal.
  `random.py` no longer stops at `class Random(_random.Random)` (inheritance), `raise`/`try` or a big integer literal (F13); its first error is now `274:5` class-body assignment cannot use the class-body name `_randbelow_with_getrandbits` (checked at the F13 final build this turn).

**Follow-up to M5: run-time `NotImplementedError` fallbacks (decision: prove unreachable, reject at compile time, or match CPython, with a test for each).** Closed: `OSError(errno, strerror, ...)` (subclass, `errno`/`strerror`/`filename`, `[Errno N] msg`), `a is b` for any `Value` operands (no abort; a compile error when a static operand is an int, float, str or tuple), builtin types called through class values (`f = int; f("10", 2)`: `int(str, base)`, `float`, `str`, `bool`, `list`, `tuple`, `set`, `frozenset`, `dict`, `range`, `function`, `method`, CPython's argument errors), `int()` / `float()` of a str with Unicode digits or white space, and the dict-view operators `| & - ^ < <= > >=` on views held in a `Value`. Sweeps that found nothing reachable: the method-name aborts (the checker rejects the names a program's classes also use; computed names are the person's decided gap) and the complex `**` abort. Still aborting, listed in `docs/GAPS.md`: `type(name, bases, dict)` through the metaclass held in a `Value`, and the `globals()` module-attribute and class-replacement forms. New tests: `tests/run/exc_oserror_errno`, `is_identity_static`, `is_bool_singletons`; `tests/dynamic/exc_oserror_args`, `is_value_identity`, `is_static_types`, `type_construct_values`, `int_float_nonascii`, `dict_view_value_ops`; `tests/runtime_errors/exc_uncaught_oserror`; `tests/reject/is_int_names`, `is_str_names`. Existing tests changed: `reject/is_chain_two_ints`, `is_not_two_ints`, `is_two_floats`, `is_two_ints`, `is_two_strs` now expect the new text (`depends on CPython's object caching`); `reject/is_true` and `reject/is_two_bools` became `run/is_bool_singletons` (bools are singletons, so CPython's answer does not depend on caching). GCC 14 `-Wclobbered` flagged the counter of a list loop inside a function with `try` (`dynamic/int_float_nonascii`): it is volatile now, like the range counter. Checks at the head after these commits (built `-vet -strict-style`): `python3 tests/run_tests.py --require-mypy`: **2903 passed, 0 failed** (run 522, multi 9, warnings 48, dynamic 354, gap 20, reject 385, runtime 62, smoke 4, lexer 908 with 10 skipped, mypy 583, limits 8); Linux GCC 14 `-Werror` over run, dynamic, codon_gap, warnings and multi: **933 emitted, 933 match, 0 compile failures**; exception fuzzer seed 100 with 300 programs and seed 1 with 60: **all agree**. Bench (min of 9, interleaved, M5 build `revision-000000000000026b` against this head): class_particles 0.2334 → 0.2360 s, float_mandel 0.0247 → 0.0241, genexp_reduce 0.1065 → 0.0412 (the lazy-generator task, not this change), int_collatz 0.1345 → 0.1321, list_dict_sieve 0.0664 → 0.0662, recursion_fib 0.1071 → 0.1073, string_append 0.0035 → 0.0036, string_index 0.0704 → 0.0677, value_tree 0.1244 → 0.1240, value_untyped 0.0513 → 0.0512; `genexp_any_all` has no baseline build.

**Second follow-up to M5 (silent `is` difference, `globals()` module attributes, `type(name, bases, dict)` through a `Value`).** `a is b` is a compile error whenever an operand may hold an int, float, str or tuple (a static int/float/str/tuple/`Num`, or any `Value`), unless both sides are the same variable or one side is a literal CPython always caches (an int from -5 to 1024 in CPython 3.15.3, `''`, `()`; a 1-character str is not one); `is` against objects, classes, functions, `type(x)`, `x.__class__`, constructor calls, lambdas, None and bools is unchanged. `globals()[<constant>]`: `__doc__` is the module docstring (CPython 3.13 indentation rule, checked against python3 on random docstrings) or None, `__cached__` is a `KeyError`, `__file__`/`__loader__`/`__builtins__` and stores to module attributes are compile errors. A call of a `Value` with three arguments is a compile error in a program where `type` can reach a value. Tests: `dynamic/is_value_literals`, `is_static_literals`, `globals_doc_multiline`, `globals_doc_forms`, `globals_doc_none`, `globals_doc_fstring`, `value_call_three_args`, `type_value_no_three_args`, `type_construct_meta` (split from `type_construct_values`); `reject/is_value_*`, `globals_file`, `globals_loader`, `globals_builtins`, `globals_name_store`, `globals_doc_store`, `type_value_*`. Four older tests changed because they compared two `Value` variables holding objects with `is` (`run/cls_special_methods`, `run/cls_type_is`, `dynamic/cls_dyn_mro_attrs`, `dynamic/dict_view_value_ops`). Head checks: `python3 tests/run_tests.py --require-mypy`: **2939 passed, 0 failed**; Linux GCC 14 `-Werror` in Docker over run, dynamic, codon_gap, warnings and multi: **941 emitted, 941 match, 0 compile failures**.

The single, always-current list of what canopy is missing is `docs/GAPS.md`. Every agent updates it in the same
change as the work: add a line when a gap is found, rejected or named by the person, and remove it when the gap
closes. Do not leave gaps only in this file or in a milestone section.

Known gaps collected there include the milestone-1/2/3 gaps (64-bit ints, complex numbers, non-ASCII `int()` /
`float()`, escapes, unicode data, recursion/stack limits, never-freed memory, quadratic string/list patterns,
error-text-only stderr, computed-name aborts, tuple unpacking/typed-method/set/format limitations) and the
milestone-4 additions (`random` not supported until CPython's `Lib/random.py` compiles, math functions as values,
unsupported math names, packages/dotted, relative, circular and missing-module imports, imported-module
`globals()`/metadata, across-module function rebinding).

**Stdlib rule (decided).** The stdlib comes from compiling CPython's own `.py` files; only native (C in CPython)
parts are written in C (`docs/DESIGN.md` M4, "The stdlib rule"). Milestone 4 first shipped `random` as a C rewrite of
`Lib/random.py`; it was removed (`runtime/rt_random.inc` and every compiler path). `import random` now compiles CPython's
own `Lib/random.py` unmodified, with its import closure, on native cores (`_random`, `_sha2`, `_abc`, `_bisect`, `_operator`,
`posix`, ...); its programs are in `tests/run` and `tests/dynamic`. `math` stays (C in CPython).
Survey of what else reimplements stdlib Python (a grep of `runtime/` and `src/` plus their header comments, not a
line-by-line audit): `typing` (`from typing import Union, Optional` and the annotation mapping in
`src/checker.odin`, `ck_collect_imports`/`ck_typing`) is handled natively instead of compiling `Lib/typing.py`.
Decided by the person: this stays, because the compiler may read annotations at compile time as mypy does; run-time use of typing objects is a compile error until `Lib/typing.py` compiles (`docs/DESIGN.md` M4, "The stdlib rule").
Nothing else was found; `runtime/rt_set.inc` (`setobject.c`), `runtime/rt_format.inc` (`formatter_unicode.c`) and
`runtime/unicode_tables.h` (from `unicodedata`, C in CPython) mirror native C, not `Lib/*.py`.

Candidate next milestones (not yet picked):

- **Exceptions and classes**: `try`/`except`/`finally`/`raise`, user exceptions, inheritance, special methods,
  `@staticmethod`/`@classmethod`/`@property`.
- **A real memory collector** behind the existing runtime memory API (`rt_alloc`), adapting the string-append
  registry to drop dead entries and keep start pointers.
- **Function features**: `*args`/`**kwargs` and `*xs`/`**d` in calls, closures and nested `def`,
  `global`/`nonlocal`, generators, `with`.

## Compile-time warnings

canopy has compile-time warnings and the widening plans that keep annotations as hints. `warnings_prepare` in
`src/warnings.odin` runs at the start of `check()` before the checker rounds and computes the diagnostics plus
`w_plan_var_width`, `w_plan_arg_width` and `w_plan_ret_width`; the checker applies those plans, and `warnings_run`
in the driver prints the stored diagnostics after `check()` accepted the program and before `emit_c()`. The default-on rule is the short
list in `docs/DESIGN.md` "Warnings": annotated variables, class-level field annotations (`class C: x: T` is now
accepted as an annotation-only declaration), fields mypy infers from `self.f = <annotated param>` in `__init__`,
annotated parameters receiving arguments, and returns against `-> T`. `int`/`bool` into `float` and `bool` into
`int` are accepted; `Optional`/`Union` target members are accepted. Diagnostics are
`file:line:col: warning: message` plus the source line and caret, sorted and deduplicated by site (one warning
per site, not per specialized copy), and name the declaration:

```
$ canopy ex.py --emit-c ex.c
ex.py:7:4: warning: Person.age is int (from parameter 'age: int' at line 2), but str is assigned here [-Wannotation]
p1.age = "22"
   ^
```

Diagnostics point the caret at the thing assigned, passed or returned (`p1.age = "22"` reports column 4,
under the `age` attribute). Flags: `-w` turns all warnings off; `-Werror` prints the same text with `error:`
in place of `warning:` and exits 1 before writing C or a binary; `-Wmixed` enables the opt-in performance
hints for untyped variables, fields and returns that hold mixed concrete types (`field Box.v holds int and
str, so it is stored as a tagged value and access is slower [-Wmixed]`).
Usage text lists all three. Deliberate gaps from `mypy --strict` are listed in `docs/DESIGN.md` (flow narrowing
of source `Union`/`Optional`, unannotated variable/field/return retyping which is opt-in only, generic variance,
container method/subscript stores, and others).

**Round 7: annotations are hints (the new rule, replacing "canopy trusts annotations"; cases 4-7).** A value that
contradicts an annotation now prints the default `[-Wannotation]` warning and the compiled program ignores the
annotation like `python3 file.py`: an annotated variable/field widens to a tagged `Value`, an annotated parameter
gets a specialised copy with a `Value` parameter (matching calls keep the fast typed copy; methods and constructors
widen that parameter for all calls), and a declared return widens to `Value`; a contradicting parameter default
widens the parameter. No compile error and no checked-unbox `TypeError` remains for an annotation contradiction.
Verified with the newly built compiler against python3 (stdout, exit code and warning):

| case | program | python3 | canopy now |
|---|---|---|---|
| 4 | `take(b.label)` (`b.label` str, `n: int`) | `hi`, exit 0 | `hi`, exit 0; A3 warning at the argument |
| 5 | `def get() -> int: return b.label` | `hi`, exit 0 | `hi`, exit 0; A4 warning at the return |
| 6 | `x: int = "bad"` | `bad`, exit 0 | `bad`, exit 0; A1 warning at `x` |
| 7 | `take("a")` (`n: int`) | `a`, exit 0 | `a`, exit 0; A3 warning at `"a"` |

Also covered: augmented assignment (`x: int = 1; x += 1.5`), float into `int`, `None` into `str`, list into
`int` and int into `list`, constructor/method/keyword arguments, class-level field annotations, and a function
called with both a matching and a mismatching argument (typed and `Value` copies both run). `tests/run` and
`tests/dynamic` stayed green. **Container element types remain out of scope:** `xs: list[int] = [1];
xs.append("a"); print(xs)` is silently accepted (no warning) and prints `[1, 'a']`, exit 0, like python3; reading
such an element into an annotated scalar slot still uses the old checked unbox and can raise `TypeError` if the
container's contents contradict its annotation. (Container element types are implemented in the round 8
follow-up below.)

*(Superseded by round 8: container element types now warn and widen; current list: `docs/GAPS.md`.)*

**Moved reject tests (12, all only because a value contradicted an annotation; moved verbatim in meaning to
`tests/warnings` with exact `# warning:` headers, output now compared with python3):**
`type_annotated_mismatch.py`, `type_float_to_int_var.py`, `cont_declared_int_gets_list.py`,
`cont_declared_list_gets_int.py`, `cont_declared_list_init_int.py`, `cont_declared_dict_init_list.py`,
`cont_declared_str_gets_none.py`, `cont_annotation_set.py`, `cont_return_list_for_int.py`,
`fn_mixed_annotated_mismatch.py`, `type_call_argument.py`, `type_return_mismatch.py`. No other reject test changed
(a scan of all remaining rejects found no annotation-mismatch error). New tests in `tests/warnings`:
`case4_take_field.py`, `case5_return_field.py`, `case6_annotated_var.py`, `case7_call_literal.py`,
`param_two_copies.py`, `widen_aug.py`, `widen_calls.py`.

**Benchmarks (before = compiler at the previous code head `revision-00000000000001c8`, after = this code head
`revision-00000000000001db`; medians of 15 runs each, alternating before/after, every process through
`tests/limits.py`; all outputs identical and all nine generated C files byte-identical before vs after):**

| bench | before | after | ratio |
|---|---|---|---|
| class_particles | 227.22 ms | 226.23 ms | 1.00 |
| float_mandel | 22.77 ms | 22.74 ms | 1.00 |
| int_collatz | 134.75 ms | 135.48 ms | 1.01 |
| list_dict_sieve | 76.04 ms | 75.66 ms | 0.99 |
| recursion_fib | 108.04 ms | 108.19 ms | 1.00 |
| string_append | 4.12 ms | 4.14 ms | 1.01 |
| string_index | 71.01 ms | 70.02 ms | 0.99 |
| value_tree | 125.57 ms | 124.65 ms | 0.99 |
| value_untyped | 50.74 ms | 50.83 ms | 1.00 |

**Harness and tests.** `tests/run_tests.py` reads leading `# warning: <line>: <substring>` headers
(repeatable; exact set must match, missing or unexpected fails), `# warning-col: <line>: <col>` headers
(warning must be at that column), `# flag: <arg>` headers for extra canopy flags, and `# expect-error: <substring>`
in the new `tests/warnings` group. Every program in `tests/run` must emit zero
default warnings; the harness fails on any warning line there (and rejects warning headers in that group).
`tests/dynamic` and `tests/codon_gap` may warn; without `# warning:` headers their warnings are ignored, with
headers they are checked exactly. New tests: `tests/warnings/example_person.py` (the person's example),
`class_annotation.py`, `annotated_variable.py`, `argument.py`, `return_value.py`, `flags_off.py`,
`flags_error.py`, `mixed_variable.py`, `mixed_field.py`, `mixed_return.py`, `no_warning_untyped.py`, plus the
driver `-Werror` no-binary check; non-warning cases in `tests/run`: `warn_ok_numeric.py`,
`warn_ok_optional_union.py`, `warn_ok_untyped.py` (all `mypy --strict` clean). No `tests/run` program warned
(453 passed, `mypy` 506 clean). `tests/codon_gap` was not edited.

**Final build and full test run (code head `revision-00000000000001db`; later commits change docs only):**

```
odin build src -out:/tmp/canopy-work/final3/canopy -vet -strict-style   -> exit 0, no output
python3 tests/run_tests.py --canopy /tmp/canopy-work/final3/canopy --mypy mypy --require-mypy -j 4   -> exit 0, 82 s
============================================================
run      453 passed, 0 failed
warnings 31 passed, 0 failed
dynamic  334 passed, 0 failed
gap      20 passed, 0 failed
reject   379 passed, 0 failed
runtime  54 passed, 0 failed
smoke    4 passed, 0 failed
lexer    836 passed, 0 failed, 7 skipped
mypy     506 passed, 0 failed
limits   8 passed, 0 failed
limit failures: TIMEOUT 0, MEMORY LIMIT 0, OUTPUT LIMIT 0
TOTAL    2625 passed, 0 failed
```

No runtime changes were needed (the Linux GCC 14 check was therefore not repeated). After pulling these changes,
run `./install.sh` again so the installed `canopy` has the warnings and flags.

**Round 8: container element types (follow-up).** Contradicting elements in annotated containers (`list[T]`,
`dict[K, V]`, `set[T]`, `tuple[...]`, nested) now warn at the visible store site (`xs is declared list[int] at
line N, but str is appended here [-Wannotation]`, caret under the stored value) and widen the container's
declaration shape and every alias (variables, fields, parameters, returns, other containers, nested shapes). Loose
element reads propagate `wn_loose` through expressions, so annotated slots that receive them get the widening
plans and the checker uses `TY_VALUE` with no checked unbox. Routes handled: `append`/`insert`/`extend`/`+=`,
subscript stores, dict value/key stores, `setdefault`, `update`, set `add`/`update`/`|=`, literal/comprehension
assignment, tuple displays, nested containers, aliasing through variables/fields/containers, passing to typed
functions/methods/constructors and untyped functions, returning containers, and reads via subscript, `for`
targets, unpacking, comprehensions, `pop`/`get`/`values`/`items`, `sorted`/`sum`/`min`/`max`, copies, method
results, arguments and returns. Where canopy cannot attribute a store to an annotation (an untyped function or
untyped parameter), it widens conservatively and matches python3 with no warning. **Forms not matched because the
existing compiler rejects it (unrelated to this rule):** `tuple[T, ...]` annotations are compile errors
(`dict.update(**kwargs)` was one too; it now works, `tests/dynamic/f5_dict_update_kw.py`).

Generated C was checked byte-for-byte before (compiler at code head `revision-00000000000001db`) and after (this
round's compiler): all 9 `bench/` programs and all 453 pre-existing `tests/run` programs (mypy --strict clean)
are identical; the five PEP 604 tests later added to `tests/run` by the concurrent task did not exist in the
baseline (the old compiler rejects them). Only two dynamic tests differ (`dyn_bare_annotations.py`,
`dyn_widen_function_param.py`), where a widened value removes a checked unbox. Verified with the newly built
compiler against python3 (stdout, exit code and warning), all processes through `tests/limits.py`:

| case | python3 | canopy now |
|---|---|---|
| person's list case: `xs: list[int] = [1]; xs.append("a"); print(xs); y: int = xs[1]; print(y)` | `[1, 'a']` then `a`, exit 0 | same, exit 0; warning `xs is declared list[int] at line 1, but str is appended here [-Wannotation]` at column 11 |
| dict value/key store, `setdefault`, `update`, set `add`/`update`/`|=` | values match | same; A5 warning at each contradicting store |
| list `insert`/`extend`/`+=`/subscript store, literals/comprehensions, tuples, nested list/dict, field and parameter aliases | values match | same; A5 warning at each contradicting store |
| reads: `for`, unpacking, comprehension, `sorted`, `pop`, copy, dict `for`/`get`/`pop`, typed function returning an element | values match | same; no TypeError (checked unbox removed) |
| container through an untyped function or untyped field alias | values match | same; widened conservatively, no warning |

New tests in `tests/warnings` (16, exact `# warning:` headers, output compared with python3):
`cont_list_append_read.py`, `cont_list_store_routes.py`, `cont_dict_routes.py`, `cont_set_routes.py`,
`cont_literal_comp.py`, `cont_nested.py`, `cont_typed_param_store.py`, `cont_typed_param_read.py`,
`cont_untyped_function.py` (zero warnings), `cont_untyped_to_typed.py`, `cont_method_ctor_params.py`,
`cont_field_routes.py`, `cont_read_list.py`, `cont_read_dict.py`, `cont_returned_container.py`,
`cont_matching_and_mismatching.py`. No existing test was moved, weakened or deleted; `tests/codon_gap` was not
edited.

**Benchmarks (round 8; before = compiler at code head `revision-00000000000001db`, after = this round's
compiler; medians of 15 runs each, alternating before/after, every process through `tests/limits.py`; all
outputs identical and generated C byte-identical for all 9):**

| bench | before | after | ratio |
|---|---|---|---|
| class_particles | 231.91 ms | 238.76 ms | 1.03 |
| float_mandel | 24.15 ms | 24.98 ms | 1.03 |
| int_collatz | 135.91 ms | 135.54 ms | 1.00 |
| list_dict_sieve | 70.98 ms | 70.33 ms | 0.99 |
| recursion_fib | 107.63 ms | 107.69 ms | 1.00 |
| string_append | 3.79 ms | 3.82 ms | 1.01 |
| string_index | 71.39 ms | 71.73 ms | 1.00 |
| value_tree | 124.15 ms | 123.81 ms | 1.00 |
| value_untyped | 50.24 ms | 50.58 ms | 1.01 |

The generated C is byte-identical, so the 1-3% differences on two rows are measurement noise rather than code
changes.

**Final build and full test run (round 8; code head `revision-0000000000000202`, which also includes the
concurrent PEP 604 union-annotation work; later commits change docs only):**

```
odin build src -out:/tmp/canopy-work/final5/canopy -vet -strict-style   -> exit 0, no output
python3 tests/run_tests.py --canopy /tmp/canopy-work/final5/canopy --mypy mypy --require-mypy -j 4   -> exit 0, 85 s
============================================================
run      458 passed, 0 failed
warnings 48 passed, 0 failed
dynamic  334 passed, 0 failed
gap      20 passed, 0 failed
reject   382 passed, 0 failed
runtime  54 passed, 0 failed
smoke    4 passed, 0 failed
lexer    844 passed, 0 failed, 7 skipped
mypy     511 passed, 0 failed
limits   8 passed, 0 failed
limit failures: TIMEOUT 0, MEMORY LIMIT 0, OUTPUT LIMIT 0
TOTAL    2663 passed, 0 failed
```

No runtime files changed in round 8, so the Linux GCC 14 Docker check did not apply. After pulling these
changes, run `./install.sh` again so the installed `canopy` has the container-element widening and warnings.

<!-- dowel:claim key=pep604-status kind=derived_fact supports=entity-0dfa0627f0a2b958,entity-1c63874209a68bd6,entity-1312ff059d1928c1,entity-309c30d2a692ad35,entity-e1e0917ad41c6622 -->
**PEP 604 union annotations (separate task alongside round 8).** `X | Y` and `X | None` in annotations are
accepted as another spelling of `Union`/`Optional` in the annotation positions where `Union` works today:
variables, parameters, returns, class-level field annotations and fields inferred from annotated parameters
(`self.x = x`). Any number of members, any order and duplicates are allowed; `X | None` and `None | X` mean
`Optional[X]`; no `typing` import is needed. `ck_annotation` normalises a `Binary` `|` annotation to
`TY_VALUE`, the same internal type as `Union[...]`/`Optional[...]`, and `w_annotation_build` builds the same
warning union shape, so specialisation, widening, `is None` narrowing and warnings behave identically: the same
program in both spellings produced byte-identical C with `--emit-c` (5405 bytes each). `isinstance(x, int | str)`
is supported like `isinstance(x, (int, str))`, including user-class unions (`isinstance(p, Cat | Dog)`);
`isinstance(x, int | None)` tests for None like CPython (a None value is an instance of the union). Outside
annotations `int | str` stays a compile error with `PEP 604 union types ('X | Y') are only supported in
annotations; canopy has no types.UnionType at run time`. String annotations, forward annotations and
`from __future__ import annotations` are unchanged (rejected as before). Annotated attribute assignment
`self.x: T` is not an annotation position where `Union[...]` works today: the parser rejects both
`self.x: Union[int, str]` and `self.x: int | str` with `annotated assignment to an attribute or a subscript is
not supported`, unchanged. Warnings print the declared union in the existing normalised form
(`Union[int, str]`/`Optional[int]`) for both spellings.

Verified with the newly built compiler against python3 (stdout and exit code), all processes through
`safe_run.py`:

| case | python3 | canopy |
|---|---|---|
| `def foo(self) -> int \| str: return 0` then `print(...foo())` | `0`, exit 0 | `0`, exit 0 |
| same with `from typing import Union` and `-> Union[int, str]` | `0`, exit 0 | `0`, exit 0 |
| `def show(x: int \| str) -> str`, `print(show(1), show("a"))` | `1 a`, exit 0 | `1 a`, exit 0 |
| `x: int \| str = 1; x = "s"` | `1` then `s`, exit 0 | `1` then `s`, exit 0 |
| `int \| None` / `None \| str` narrowing with `is None` / `is not None` | values match | values match, exit 0 |
| mixed `Union` and `\|` spellings (`Union[int \| str, None]`, `Optional[int \| str]`) | `None 3 3 1 a`, exit 0 | `None 3 3 1 a`, exit 0 |
| `list[int \| str]`, `dict[str, int \| None]`, `tuple[int \| None, str]` | values match | values match, exit 0 |
| class-level field `x: int \| str`; `self.x` from `x: int \| str` parameter | `1` then `s`, exit 0 | `1` then `s`, exit 0 |
| `isinstance(x, int \| str)` and `isinstance(p, Cat \| Dog)` | `True True False True True` / `pet pet`, exit 0 | same, exit 0 |
| `x: int \| str = 1; x = 2.5` | `2.5`, exit 0 | `2.5`, exit 0; warning `x is declared Union[int, str] at line 3, but float is assigned here [-Wannotation]` |
| `t = int \| str`, `print(int \| str)` | `int \| str`, exit 0 | compile error exit 1 (`PEP 604 union types ... canopy has no types.UnionType at run time`) |
| `isinstance(None, int \| None)` | `True`, exit 0 | `True`, exit 0 (`tests/dynamic/f4_isinstance_none_union.py`) |
| string annotation `"int \| str"`; `from __future__ import annotations` | `1`, exit 0 | compile error exit 1 (unchanged) |
| `self.x: int \| str = x`; `self.x: Union[int, str] = x` | `3`, exit 0 | compile error exit 1 (both spellings, parser restriction unchanged) |

Moved reject test: `tests/reject/val_union_pep604.py` -> `tests/run/val_union_pep604.py` (now a run test,
`mypy --strict` clean). New run tests: `tests/run/typ_pep604_union.py`, `typ_pep604_optional.py`,
`typ_pep604_nested.py`, `typ_pep604_isinstance.py`. New warning test: `tests/warnings/pep604_mismatch.py`.
New reject tests: `val_pep604_runtime_assign.py`, `val_pep604_runtime_print.py`,
`val_pep604_string_annotation.py`, `val_pep604_isinstance_none.py`. `tests/codon_gap` was not edited.

The full test run at code head `revision-0000000000000202` in the round 8 section above includes these
tests (`run 458`, `warnings 48`, `reject 382`, `mypy 511`, `TOTAL 2663 passed, 0 failed`; later commits
change docs only). No runtime files changed, so the Linux GCC 14 Docker check did not apply. After pulling
these changes, run `./install.sh` again so the installed `canopy` accepts PEP 604 annotations.

## Milestone 3 (Tier 1): final audit

Scope: f-strings, tuple unpacking, `enumerate`/`zip`/`sorted`/`reversed`/`key=`, typed `str`/`list`/`dict`/`tuple` methods, triple-quoted strings, sets and dict/set comprehensions, keyword arguments
with keyword-only parameters and non-constant defaults. Design and known gaps: `docs/DESIGN.md` M3. Five workers built the features; this section is the audit that followed (every process through
`tools/run_limited.py` or `/tmp/canopy_limits/safe_run.py`, both capped by physical footprint). Machine: macOS, Apple Silicon, `python3` 3.15.3, Odin `dev-2026-12:709b1cf51`, Docker server 28.3.3, image `gcc:14`.

**Last full test run, code head `revision-00000000000001b4`** (the commits after it change only docs):

```
odin build src -out:/tmp/m3final/canopy -vet -strict-style           -> exit 0, no output
python3 tests/run_tests.py --canopy /tmp/m3final/canopy --mypy /tmp/canopy-mypy-venv/bin/mypy --require-mypy -j 4   -> exit 0, 104 s
============================================================
run      450 passed, 0 failed
dynamic  334 passed, 0 failed
gap      20 passed, 0 failed
reject   391 passed, 0 failed
runtime  54 passed, 0 failed
smoke    4 passed, 0 failed
lexer    845 passed, 0 failed, 7 skipped
mypy     503 passed, 0 failed
limits   8 passed, 0 failed
limit failures: TIMEOUT 0, MEMORY LIMIT 0, OUTPUT LIMIT 0
TOTAL    2609 passed, 0 failed
```

**1. Failures.** The first full run at `revision-00000000000001ad` had one failure, `mypy/run/iter_zip.py` (the loop variable `p` was a 3-tuple in one loop and a 2-tuple in another; the second loop now uses `q`). The 13 failures
the workers listed (sets, f-strings, typed methods, a Union annotation) did not occur at the head: they were tests of features that had not landed when those runs were made. `dyn_set_*` flakiness: not reproduced.
The `dynamic` group ran 8 times at the head with 334/334 each time (6 at `-j 6`), and the set tests (`-k set`, `run` and `dynamic`) ran 20 times at `-j 8` with identical results each time. No set test contains an
instance, function or NaN element (the address-hashed kinds, whose order cannot be stable); the sets worker reported that its `dyn_set_*` tests were being rewritten while the others ran. I could not prove that
this was the whole cause; if a `dyn_set_*` test fails again, the first thing to read is its set elements.

**2. Lambda default divergence (fixed by rejecting).** A lambda with a non-constant default (`lambda k=[]: k`) inside a comprehension, a `while` header or another lambda's body used to share one default object; CPython
makes one per evaluation. Now each of those is a compile error ("a lambda that is created inside a function, a loop, a comprehension or another lambda cannot have a default value that is not a constant ...",
`p_hoist_default`, `p_parse_comp_clauses`); the `while` condition counts as loop code. A lambda in the first iterable of a comprehension is rejected too (more than necessary, simpler than separating it). New reject tests:
`fv_lambda_default_in_comprehension.py`, `fv_lambda_default_in_condition.py`, `fv_lambda_default_in_while_header.py`, `fv_lambda_default_in_lambda_body.py` (reject group 387 -> 391).

**3. Memory of `enumerate`/`zip` loops (done for `for` statements).** `for i, x in enumerate(xs)` and `for a, b in zip(p, q)` now fill one reused list from the iterator (`rt_iter_next_n`, `emi_for_unpacked`),
with no tuple and no unpack list per item. Peak resident size, 1,000,000-element list, `/usr/bin/time -l` (typed programs, `enumerate` and `zip`):

| Program | canopy | python3 |
|---|---|---|
| `for i, x in enumerate(xs)` | 51.7 MB | 53.6 MB |
| `for p in enumerate(xs)` (tuple per item, unchanged) | 99.9 MB | 53.6 MB |
| `for a, b in zip(xs, ys)` | 101.4 MB | 93.7 MB |
| `for p in zip(xs, ys)` (tuple per item, unchanged) | 149.7 MB | 93.8 MB |

Not done: comprehensions and `sorted(enumerate(...))`-style consumers still allocate a tuple per item, because a comprehension target is desugared into single-name clauses over one-element lists (`__canopy_unpack` plus a
list per clause), which would need its own lowering. New test `tests/run/iter_unpack_loop.py` (aliasing between steps, subscript targets, `break`/`continue`, live list, early `return`, str/dict/range iterables, 3-way `zip`,
nested `i, (a, b)`), compared with `python3` and `mypy --strict` clean. The str-argument boxing of typed method calls stays a known gap.

**4. Tuple unpacking audit.** Present and tested: swap and chained assignment (`tuple_unpack_assign.py`), nested and starred targets (`a, *rest`, `*init, last`, `(a, b), c`, `((n1, n2), (n3, *n4)), n5`), field targets (`pr.a, pr.b = ...`,
`for cell.lo, cell.hi in ...`), subscript targets (`lst[0], lst[2] = ...`), `for` targets (`tuple_unpack_for.py`, `iter_unpack.py`, `iter_unpack_loop.py`) and comprehension targets (`tuple_unpack_comprehension.py`), plus
`err_dyn_unpack_*` programs for wrong counts. The harness compares only stdout and exit code, so I also compared the last stderr line with `python3` for 20 failing programs (too many, not enough, str, starred, non-iterable, `None`,
`for`, comprehension, nested, through `enumerate`/`zip`, dict items, sets) with a scratch script: 20 of 20 identical, for example `ValueError: not enough values to unpack (expected at least 2, got 1)`. Nothing is missing from the list.

**5. GCC 14 and sanitizers** (Docker `gcc:14`, GCC 14.4.0, linux/aarch64, `docker run --rm --memory=2g --pids-limit=256`; drivers `/tmp/m3gcc/run.py` and `run_san.py`, outside the repository, with the oracle run as
`PYTHONHASHSEED=0 python3`). The first run found a real error: `runtime/rt_format.inc` `fs_double` compared an `int` with a 2**31 constant (`-Werror=type-limits`), fixed at `revision-00000000000001b4`.
* `-std=c11 -Wall -Wextra -Werror -O2` on `rt.c` and the generated C of `tests/run`, `tests/dynamic`, `tests/codon_gap`: emitted 794, rejected 0; 14 batches of 60, every batch passed on the first attempt;
  `Counter({'match': 794})` = compiled 794, matched 794 (stdout and exit code), GCC failures 0.
* `-O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all` (`ASAN_OPTIONS=detect_leaks=0:exitcode=87:allocator_may_return_null=1`, `UBSAN_OPTIONS=exitcode=88`), the same 794 programs, 20 batches of 40:
  794 matched, 0 sanitizer reports. Leak detection is off because the arena is never freed by design. A first attempt failed only because the script's `ulimit -f 8192` stopped GCC writing the instrumented `rt.o`; the limit was raised for that script.
* Not tested: x86-64 Linux, other GCC versions, macOS sanitizers.

**Differential fuzzers rerun at the final head:** `tests/fuzz_sets.py` 400 programs (seeds 9001..9400) 400 agree; `tests/fuzz_format.py` 60,000 `format(value, spec)` cases (seed 9002) 60,000 agree, 0 differ (42 agree except
for the text after a NUL in the spec, the known gap), 60 f-string programs (seed 9003) 60 agree; `tests/fuzz_methods.py` 80 programs (seed 9004) 80 agree. The workers' own larger runs (2500 set programs, 1.5 million
format cases, 300 f-string programs, 200 method programs, 150 `sorted` programs) are their reports and were not repeated.

**Tests moved or edited by the workers** (programs moved verbatim unless noted; none weakened or deleted; `tests/codon_gap` untouched). `tests/reject` to `tests/run`: `cont_builtin_enumerate`, `cont_builtin_sorted`, `cont_builtin_zip`,
`val_sorted_mixed`, `cls_keyword_ctor`, `fstring` (now `fstring_basic`), the 15 `cont_str/list/dict_method_*` and `val_list_sort` programs (into `meth_*_basic.py`), `set_literal`, `cont_set_display`, `cont_set_comprehension`,
`cont_dict_comprehension` (these four with a `print` added). To `tests/dynamic`: `fn_keyword_call`, `fn_keyword_only`, `err_call_too_many_args`, `err_fn_call_too_few`, `err_fn_call_too_many`, `fn_default_*`,
`fv_lambda_default_nonconstant`, five method tests (`dyn_bm_*`, `dyn_val_method_count_call`; `dyn_bm_getattr_const_isdigit` now calls `isdigit` instead of printing an address), `cont_set_builtin`, `val_set_mixed`,
`typ_union_bad_member` (now `dyn_typ_union_set_member`). `tests/reject/cont_annotation_set.py` now expects "cannot assign list to variable of type set". `run_cpython` in `tests/run_tests.py` sets `PYTHONHASHSEED=0`.

**Known gaps** are listed in `docs/DESIGN.md` M3.9. After pulling these changes, run `./install.sh` again so the installed `canopy` has the new compiler and runtime.

## M2.16 Round 7: repeated string appends are cheap

**Result.** `bench/string_append.py` (200,000 `s += str(...)`): **median 4.1 ms, peak resident 2.98 MiB** (hyperfine, 15 runs, and `/usr/bin/time -l`), against 65.25 s and 11,917 MiB resident / 48,672 MiB footprint before. `python3` beside it in the same session: median 699.6 ms, 14.4 to 15.0 MiB. Output byte-identical to `python3`. Date 2026-12-14, 00:21 local time, machine not quiet (load average 7.6 before, 6.5 after, 20 users logged in); details in `docs/NUITKA_COMPARISON.md`.

**Confirmed cause.** `s += x` was `rt_str_concat`: a new arena block of the full length per append, never freed, the whole string copied each time. Measured with the old compiler on the same program: 5,000 / 10,000 / 20,000 appends gave peak resident 0 / 115 / 440 MB (doubling the appends quadruples the memory, as `n * L / 2` bytes predicts).

**What changed.** Design, layout and the append contract are in `docs/DESIGN.md`, "String appends". In short: `x += v` (any target) and the `+` chain that starts at the plain name x in `x = x + a + b` call `rt_str_append` / `rt_val_append`. A string stays an immutable `{p, len}`; results of 256 bytes or more are built in an `rt_alloc` buffer with spare room (2x), registered by its start pointer with `{used, cap, code point count}`. A string extends its buffer in place only when it starts at the buffer start and ends exactly at `used` (the Go-slice rule); anything else copies into a new buffer, so an alias, a snapshot, a list entry, a dict key or an argument never changes. Every other `+` is still an exact copy. `len(s)` of the growing string is O(1) through the stored code point count. Files: `runtime/rt.c`, `runtime/rt_val.inc`, `runtime/rt.h`, `src/emitter.odin` (`em_appending`, `em_append_pattern`).

**Commands run, at head `revision-000000000000014c`** (the compiler is always built outside the repository folder):

```
odin build src -out:/tmp/canopy-sa/new/canopy -vet -strict-style       -> exit 0, no output (no warnings)
python3 tests/run_tests.py --canopy /tmp/canopy-sa/new/canopy -j 4     -> exit 0
```

Real summary of that run (the previous full run, M2.3 before this round, had 2377 passed: the 8 new passes are 2 in `run`, 2 in `dynamic`, 2 `lexer` entries and 2 `mypy` entries for the two new `tests/run` programs and the two new `tests/dynamic` programs):

```
============================================================
run      391 passed, 0 failed
dynamic  260 passed, 0 failed
gap      20 passed, 0 failed
reject   403 passed, 0 failed
runtime  54 passed, 0 failed
smoke    4 passed, 0 failed
lexer    804 passed, 0 failed, 1 skipped
mypy     444 passed, 0 failed
limits   5 passed, 0 failed
limit failures: TIMEOUT 0, MEMORY LIMIT 0, OUTPUT LIMIT 0
TOTAL    2385 passed, 0 failed
```

**Linux GCC check** (runtime C changed): Docker, image `gcc:14`, `gcc (GCC) 14.4.0`, linux/arm64, the same script and limits as M2.6 (`docker run --rm --memory=2g --pids-limit=256`, 60 programs per container, `timeout 20` per program, output cap, `-std=c11 -Wall -Wextra -Werror -O2`), over `tests/run`, `tests/dynamic` and `tests/codon_gap`, 12 batches, every batch passed on the first attempt:

```
emitted 661, rejected 0
Counter({'match': 661})   -> compiled 661, matched 661, mismatched 0, GCC compile failures 0
```

The 661 are the program files only (391 + 250 + 20); the 10 chain programs the harness writes at run time were not part of this run. No container was left behind. Not tested: x86-64 Linux, other GCC versions.

**Sanitizers, once.** `-O1 -g -fsanitize=address,undefined -fno-sanitize-recover=undefined` plus `-Wall -Wextra -Werror` on the runtime and the generated C, for the 4 new test programs, `bench/string_append.py` and the first 60 random programs of the 600-program fuzz run below, each compared with `python3` (stdout and exit code): 65 programs, 0 mismatches, no sanitizer report.

**Random differential test (new, `tests/fuzz_str_append.py`).** Programs of 20 to 45 random statements over four string variables (plain `str`, or tagged Values), a list and a dict of snapshots: `+=`, `x = x + a + b`, `s += s`, aliasing, typed and untyped (specialised) functions, snapshots as list entries and dict keys, loops long enough to cross the 256-byte buffer threshold, non-ASCII pieces. 30 programs (seeds 1 to 30) and then 600 programs (seeds 100 to 699): 630 of 630 agree with `python3`. Checked that it can fail: with the "string ends at `used`" test removed from a scratch copy of the runtime, 5 of 40 programs differed, and the two aliasing test programs failed; the large test, which has no aliasing, did not.

**Tests added** (nothing existing was weakened, skipped or deleted):

| File | What it checks |
|---|---|
| `tests/run/str_append_aliasing.py` | typed `str`: alias then append, append to both, prefix snapshots, 1,500 kept snapshots, dict keys (also looked up with an equal string built another way), functions, unicode (code point `len`, indexing, slices), empty strings, `s += s`, `s = s + s + s`, `s %= ()` after appends, module-level strings. Compared with `python3`; also `mypy --strict` clean. |
| `tests/dynamic/dyn_str_append_value.py` | the same on tagged Values: a string read from a mixed list, unannotated parameters (specialised copies, list `+=` still in place), instance fields, dict values, a variable that changed type, keys and snapshots. |
| `tests/dynamic/err_dyn_str_append_int.py` | a long Value string, then `s += 5`: stdout before the `TypeError` and exit 1 as `python3`. |
| `tests/run/str_append_large.py` | 300,000 appends four ways (`+=` with `str()`, `s = s + a + b`, a field `self.text += x`, `while len(s) < n: s += ...` with non-ASCII pieces). The binary runs under `# max-mem-mb: 256` and `# max-seconds: 5`. With the old compiler it fails with `[MEMORY LIMIT]`; with the new one it passes. |
| `tests/fuzz_str_append.py` | the random tester above (not run by `run_tests.py`; `python3 tests/fuzz_str_append.py --canopy PATH`). |

Edited: `tests/run_tests.py` only. New header lines `# max-mem-mb: N` and `# max-seconds: S` in the leading comment block of a `run`/`dynamic`/`gap` program set tighter caps for that program's binary (`read_run_limits`, used by `test_run`); python3 keeps the default limits; programs without the lines are unchanged. Reason: the harness had only global limits (2 GiB, 30 s), too loose to prove that a loop is linear.

**Other places that could be quadratic** (measured with `tests/limits.py` caps; old and new compiler only at sizes that stay small, see the caveat below):

| Pattern | Result |
|---|---|
| `while len(s) < 300000: s += "ab"` | old 5.18 s (peak resident 1.96 GB); with appends in place but without the code point counter 3.56 s (every `len` rescanned the string); now 0.25 s, 1.9 MB; python3 0.37 s. Fixed here (counter in the buffer registry). |
| `t += x` over 200,000 pieces built by a comprehension | old 58.9 s (footprint about 34 GB, see the caveat); now 0.30 s; python3 0.68 s. Fixed. |
| `l += [i]` (300,000), `l.append(i)`, `m += l[:100]` | already linear (`rt_list_extend` and `list_reserve` grow by 1.5): 0.2 s each, before and after. |
| `l = l + [i]` (10,000) | time quadratic like CPython (0.27 s vs 0.12 s), but memory quadratic because nothing is freed: 617 MB resident (old 676 MB). **Not fixed**: a list is mutable, so the buffer-sharing rule does not apply; it would need freeing or a different representation. |
| `s = "ab" + s` (prepend, 20,000) | quadratic in CPython too; canopy keeps every intermediate: 173 MB resident (old 369 MB, the difference is only the allocation slack). **Not fixed**, same reason. |
| `d[k] = d[k] + x`, `self.s = self.s + x` | not recognised as appends (CPython's own in-place trick does not apply there either); quadratic time and, with no freeing, quadratic memory. **Not fixed.** Only `x += v` for any target and `x = x + ...` for a plain name are appends. |
| `str.join` and a comprehension that builds the pieces | `join` is not accepted by the checker on a `str` or a Value at this head (`unsupported method 'join'`), so no program reaches it; by reading, `str_join` copies once into a geometric scratch buffer (linear). Not measured. The comprehension case is the `t += x` row above. |
| `s[i]` and `s[a:b]` on a long non-ASCII string | by reading `rt_str_index`/`rt_str_slice`: `cp_to_off` walks from the start, so each index is O(i) (CPython is O(1)); ASCII strings are O(1) once the code point count is known, which it is for a growing buffer. Existing behaviour, **not changed** and not measured. |

**Measurement caveat (my mistake, recorded).** The memory cap of `tests/limits.py` polled resident memory. For the old compiler's quadratic programs macOS compresses and swaps the pages, so resident stayed at 1.4 GB while the footprint reached about 34 GB and the machine swapped. After that I ran no old-compiler binary above 20,000 appends or 30,000-character loops, and all other numbers above come from the new compiler or from sizes that stay under about 200 MB. The guard was fixed afterwards: see M2.17 below (the cap now follows the physical footprint).

**Known limits of this change.** The registry never forgets a buffer (right while the arena is the only backend; a collecting backend has to drop dead entries and keep start pointers, see `docs/DESIGN.md`). Strings under 256 bytes are exact copies; a result between 256 bytes and a few MB can waste up to half of its buffer as spare room. Memory in a program that appends to many different long strings is about 2x to 4.5x their final size (spare room plus the abandoned smaller buffers, which are never freed). Single-threaded only, like the rest of the runtime.

## M2.1 SPy check (step 1)
## M2.17 Round 8: the memory cap follows the physical footprint (follow-up to the string-append incident)

**Incident.** While comparing the old compiler with the new one I ran a binary of the old compiler on a 200,000-append probe (pieces built by a comprehension, then `t += x`). The old runtime copies the whole string into a new never-freed arena block on every append, so the program grew without bound: Activity Monitor showed a footprint of about 34 GB on a 24 GB machine, which swapped. My cap in `tests/limits.py` polled the resident size of the process group (`proc_pidinfo`, `PROC_PIDTASKINFO`, `resident_size`) and read 1.4 GB, below the cap I had set (3,000 MB), so it never fired. Reason: when memory is short macOS compresses and swaps out the pages of a growing program; a compressed or swapped page is no longer resident, but it is still in the program's physical footprint. A runaway program therefore looks small to a resident-size poll exactly when it is hurting the machine most. Nothing from that run is alive (checked at the time and again now).

<!-- dowel:claim key=limits-footprint-reader kind=derived_fact supports=entity-06ef9d40ee329289 -->
**What changed (only `tests/limits.py`, and wording in `tests/run_tests.py`; no runtime or compiler code).**
* macOS: the cap is compared with the sum, over every process of the group (`proc_listpids(PROC_PGRP_ONLY)`), of `ri_phys_footprint` from `proc_pid_rusage(pid, RUSAGE_INFO_V2)`, read through ctypes on libproc. If `proc_pid_rusage` fails for one process, that process counts with its resident size. Struct layout of `rusage_info_v2` (160 bytes) is checked when the module loads.
* Linux: resident set plus `VmSwap` over the group (`/proc`). `python3 -I tests/limits.py` run in the `gcc:14` container (`--rm --memory=2g --pids-limit=256`, linux/aarch64, Python 3.13.5): all 8 checks ok (the macOS-only footprint check is a no-op there). Not tested: x86-64 Linux, and a Linux program that actually swaps. No `setrlimit` was added: there was none before, and `RLIMIT_AS` limits virtual size, which is wrong for sanitizer builds and for large reservations.
* Last fallback (no libproc, no `/proc`): resident set from `ps`, as before. It cannot see swapped or compressed pages; `limits.MEM_SOURCE` says which reader is in use.
* Poll interval 25 ms to 10 ms. With 25 ms a program filling memory at several GB/s overshot a 256 MiB cap by 260 to 295 MiB; with 10 ms the overshoot is 5 to 22 MiB (below). The poll costs a few system calls.
* `run_limited(..., measure=None)`: new optional argument, a function from group id to bytes; the default is the footprint reader `limits.group_mem`. `limits.group_rss` is still the resident-size reader. `max_rss` and the result's `peak_rss` keep their names (they now hold the footprint on macOS). The process group is also killed when anything raises inside the poll loop, not only on a limit.
* `tests/limits.py` self-check: 5 checks became 8 (the group `limits` in `run_tests.py` now shows 8). New: a runaway that fills pages of a repeated byte, page by page, is stopped near a 256 MiB cap and leaves no process behind; the cap follows the footprint and not the resident size (macOS); memory held by a grandchild counts towards the cap.
* `tools/run_limited.py` (used by Dowel's generator command) and `tests/lexer_test.py`, `tests/fuzz_str_append.py`, `tests/run_tests.py` all call `limits.run_limited`, so they all have the new cap.

**Proof, run on this Mac with the cap in place** (script in a scratch folder, not in the repository; the child program stops itself at 1 GiB, so a broken limit costs at most 1 GiB):

```
memory cap measures: physical footprint (proc_pid_rusage ri_phys_footprint, counts compressed and swapped pages)
poll interval: 10 ms
== 1. runaway fill (repeated byte, page by page, self-bounded at 1 GiB), cap 256 MiB, 5 runs
run 0: limit='MEMORY LIMIT' rc=None killed after 0.07 s, peak footprint seen 261 MiB (cap 256, overshoot 5 MiB), no process left in the group, group footprint now 0
run 1: limit='MEMORY LIMIT' rc=None killed after 0.04 s, peak footprint seen 277 MiB (cap 256, overshoot 21 MiB), no process left in the group, group footprint now 0
run 2: limit='MEMORY LIMIT' rc=None killed after 0.04 s, peak footprint seen 278 MiB (cap 256, overshoot 22 MiB), no process left in the group, group footprint now 0
run 3: limit='MEMORY LIMIT' rc=None killed after 0.04 s, peak footprint seen 268 MiB (cap 256, overshoot 12 MiB), no process left in the group, group footprint now 0
run 4: limit='MEMORY LIMIT' rc=None killed after 0.04 s, peak footprint seen 278 MiB (cap 256, overshoot 22 MiB), no process left in the group, group footprint now 0
== 3. program whose pages are resident but not in the footprint (MADV_FREE_REUSABLE, 256 MiB), cap 64 MiB
footprint reader (default)             limit=''               rc=0 peak read 13 MiB
resident-size reader (the old check)   limit='MEMORY LIMIT'   rc=None peak read 88 MiB
```

The fill program writes 1 GiB in about 0.2 s, so it is dead 0.04 to 0.07 s after it starts. The same program with no cap (section 2 of that run) showed resident and footprint within 7 MiB of each other all the way to 1 GiB (for example 927 MiB resident, 920 MiB footprint).

**What I could not show.** The brief asked for a demonstration in which resident size stays low while the footprint climbs, so that the old resident-only check does not fire. On this Mac that gap only opens under real memory pressure (the compressor and swap), and I will not create that on purpose. I tried two ways to force it with a bounded probe and both are refused: `madvise(MADV_PAGEOUT)` fails with errno 45 (`ENOTSUP`, "internal only") and `mach_vm_behavior_set(VM_BEHAVIOR_PAGEOUT)` returns `KERN_INVALID_ARGUMENT`. So the old check is **not** shown to miss a runaway on an unpressured machine; with no pressure the old poll would also have stopped the fill program (section 2 above: both readers agree). What the checks do show: (1) the new cap kills a compressible-page runaway within 0.1 s, near the cap, with nothing left alive; (2) the cap's reader is the footprint, not resident size: on the program of section 3 the two readers disagree in the other direction (pages that are resident but not in the footprint, made with `MADV_FREE_REUSABLE`), the default cap lets it run and the resident-size reader kills it. That check fails if someone changes the default back to resident size. The incident's own numbers (1.4 GB resident, 34 GB footprint) come from the earlier run, not from a new one.

**Scripts used for ad-hoc runs.** Through `tests/limits.py` (so with the new cap): `tests/run_tests.py`, `tests/lexer_test.py`, `tests/fuzz_str_append.py`, `tools/run_limited.py`, and my scratch scripts of the string-append task (`scratch_lim.py`, `scratch_san.py`, the probe scripts; they import `tests/limits.py` at run time). **Not through it:**
* `/tmp/canopy_limits/safe_run.py`: a separate runner (not part of the repository). **Corrected in milestone 3:** it caps by physical footprint like `tests/limits.py` (macOS `ri_phys_footprint`; Linux resident set plus `VmSwap`; 10 ms poll; `MEM_SOURCE` names the reader; its selftest passes, read and run at the milestone-3 audit). So the 30 scratch scripts that import it are capped. When this section was first written it was a resident-size-only runner (20 ms poll), and a listing of `/tmp` (made then, read-only) found 30 scratch scripts that import it: `b_audit/cmp.py`, `canopy_lex/compare.py`, `canopy_lex/msgs.py`, `canopy_limits/patch_scripts.py`, `canopy_limits/selftest.py`, `canopy_status/status_cmp.py`, `emdiff/cmp.py`, `emdiff/gen.py`, `emit_w/run.py`, `emscratch/e2e.py`, `emscratch/san.py`, `gA/probe.py`, `gcc_check/run.py` (the Docker GCC check; its containers also have `--memory=2g`), `ge_fuzz/casesrun.py`, `ge_fuzz/cmp.py`, `ge_fuzz/minimize.py`, `ge_fuzz/run.py`, `ge_p/bound.py`, `ge_p/cmax.py`, `ge_p/deep2.py`, `ge_p/deepshapes.py`, `ge_p/rep.py`, `grpc/cmp.py`, `m2_fuzz/minimize.py`, `m2_fuzz/run.py`, `m3/drv.py`, `m4/fdiff.py`, `m4/lim.py`, `rtv/diff.py`, `rtw/check.py`; all of them had the old blind spot until the footprint reader was added.
* Scripts that use `subprocess` directly with neither runner (modified since 2026-12-13): `ck56/write_questions.py`, `em_classes/em_diff.py`, `emf_diff/diff.py`, `ge_p/pymax.py`, `ge_p/pymax2.py`, `ge_p/pymax3.py`, `nestprobe_tool/gcc_nest.py`, `p3/count.py`, `p3/diffc.py`. I did not read what they run.
* Scripts that import a copy of `limits.py` instead of `tests/limits.py`: `/tmp/nuitka_cmp/scripts/` (`bench_build.py`, `bench_time.py`, `correctness.py`, with the old copy), `p3/*.py`, `t2_tools/check.py`, `canopy-sa/lim.py` and `canopy-sa/probe.py` (these two import `tests/limits.py` through `LIMDIR` and so have the new cap), and the repository copies `/tmp/canopy_repo` and `/tmp/nestprobe_repo` (old snapshots). I did not check which `limits.py` the `p3` and `t2_tools` scripts find.
* `hyperfine` and `/usr/bin/time -l` in the benchmark runs of M2.16: no cap (the programs measured were the fixed compiler's, 3 MiB, and python3).
In milestone 2 I did not change any file outside the repository and left patching `safe_run.py` to the person; it has since been patched (`/tmp/canopy_limits/safe_run.py.rss-only.bak` keeps the old version).

**State of the machine now.** No process of mine is alive (`pgrep` for my scratch folders, probes and compiled benchmarks finds nothing). `sysctl vm.swapusage` shows 12,691 MB of 14,336 MB swap in use; I cannot tell how much of that is left over from the incident, because macOS does not give swap back until it is needed.

**Last full run, head `revision-0000000000000153`** (`odin build src -out:/tmp/canopy-sa/new/canopy -vet -strict-style` exit 0 with no output, then `python3 tests/run_tests.py --canopy /tmp/canopy-sa/new/canopy -j 4`, exit 0, 91 s; later commits change only docs):

```
============================================================
run      391 passed, 0 failed
dynamic  260 passed, 0 failed
gap      20 passed, 0 failed
reject   403 passed, 0 failed
runtime  54 passed, 0 failed
smoke    4 passed, 0 failed
lexer    804 passed, 0 failed, 1 skipped
mypy     444 passed, 0 failed
limits   8 passed, 0 failed
limit failures: TIMEOUT 0, MEMORY LIMIT 0, OUTPUT LIMIT 0
TOTAL    2388 passed, 0 failed
```

The 3 extra passes against the M2.16 run (2385) are the 3 new `limits` checks.


`docs/SPY_COMPARISON.md`. Two of three install attempts were used: `pip install spylang` gives an empty 0.0.0 package; `git clone` of
`github.com/spylang/spy` (commit `a97b3d0`) plus `python3.12 -m venv`, `pip install -e .` and `make -C spy/libspy` worked. Each of the 20 programs was copied unchanged
to a `.spy` file and run with `spy execute` and with `spy build --gc none -x`, under time, memory and output limits.
Result: **SPy matched `python3` on 0 of 20 programs in both modes; all 20 were rejected before any program code ran.** The stop condition (15 or more) did not fire.

## M2.2 Harness limits (step 2)

`tests/run_tests.py` now runs every child through `tests/limits.py`: a time limit (`--timeout`), a resident-memory cap polled over the whole process group
(`--max-mem-mb`), an output cap per stream (`--max-out-mb`), and a kill of the whole process group when any limit is hit. A hit limit is a failure with its own label
(`TIMEOUT`, `MEMORY LIMIT`, `OUTPUT LIMIT`); the summary prints `limit failures: TIMEOUT 0, MEMORY LIMIT 0, OUTPUT LIMIT 0`. `tests/lexer_test.py` uses the same runner. The group `limits`
(5 checks) proves each limit fires. New groups `dynamic` (compared with `python3`, no mypy) and `gap` (`tests/codon_gap`, same comparison) were added.

## M2.3 Commands run and the last full test run

```
odin version                                    -> dev-2026-12:709b1cf51
odin build src -out:canopy -vet -strict-style   -> exit 0, no output (no warnings)
python3 tests/run_tests.py                      -> exit 0
```

Real summary of that last full run (head `revision-000000000000014c`, `odin build src -out:<tmp>/canopy -vet -strict-style` exit 0 just before it, `python3 tests/run_tests.py --canopy <tmp>/canopy -j 4` exit 0; the same numbers as in M2.16):

```
============================================================
run      391 passed, 0 failed
dynamic  260 passed, 0 failed
gap      20 passed, 0 failed
reject   403 passed, 0 failed
runtime  54 passed, 0 failed
smoke    4 passed, 0 failed
lexer    804 passed, 0 failed, 1 skipped
mypy     444 passed, 0 failed
limits   5 passed, 0 failed
limit failures: TIMEOUT 0, MEMORY LIMIT 0, OUTPUT LIMIT 0
TOTAL    2385 passed, 0 failed
```

## M2.4 The 20 gap programs (`tests/codon_gap/`, not edited)

`python3 tests/run_tests.py --only gap` compiles each with canopy, builds with `cc -std=c11 -Wall -Wextra -Werror`, runs it, and compares stdout and exit code with `python3`.

| program | canopy |
|---|---|
| attr_class_outside | pass |
| attr_delete | pass |
| attr_instance_outside | pass |
| dict_mixed | pass |
| dict_order | pass |
| func_replace_globals | pass |
| func_replace_module | pass |
| list_mixed | pass |
| method_assign_class | pass |
| method_assign_instance | pass |
| method_replace | pass |
| nested_json_like | pass |
| setattr_computed | pass |
| unicode_strings | pass |
| union_return | pass |
| union_typing | pass |
| untyped_params | pass |
| var_two_types | pass |
| var_two_types_in_function | pass |
| var_types_branch | pass |

**20 of 20 pass.** `var_types_branch.py` passed only after the person decided (round 4) to allow `import sys` with only `sys.argv`. Before that decision it failed at compile time
(`import of 'sys' is not supported`) because two spec requirements conflicted ("reject every other import" and "all 20 programs compile"). The program is unchanged.

## M2.5 What was built (items of step 3)

| item | state |
|---|---|
| 1 containers (`list`, `dict`, `tuple`, slices, views, comprehensions, `repr`, str by code point) | built; run/dynamic/reject tests present; all pass |
| 2 classes (`__init__`, fields, methods, `isinstance`, `type(x).__name__`) | built; all pass |
| 3 imports (`from typing import Union, Optional`, plus plain `import sys` with only `sys.argv` by the round-4 decision) | built; every other import rejected |
| 4 unannotated parameters, one copy per argument-type combination | built (cap 32 copies, rest share the all-`Value` copy) |
| 5 functions as values, second `def`, lambdas, slots | built |
| 6 tagged value (`rt_val`, extends `rt_num`) | built; used for joins, container elements, fields, `Union`/`Optional`, mixed returns |
| 7 run-time changes (method slots, per-instance slots, outside attributes, `del o.a`, computed `setattr`/`getattr`/`hasattr`/`delattr`, `globals()[name]`) | built |

Round 4 added `sys.argv` (forms accepted and rejected, and how `argv[0]` is handled: `docs/DESIGN.md` M2.13) and printf-style `str % args` in the runtime (`rt_str_format`, M2.13).
Layouts and rules are in `docs/DESIGN.md` M2.1 to M2.13. Test counts written per item are in `tests/CHANGES_M2.md` (round 1: items 1 and 3; round 2: items 2, 4, 5; round 3: items 6, 7; round 4: `sys.argv` and `%`).

## M2.6 Linux GCC check

Docker (OrbStack, server 28.3.3, linux/aarch64), image `gcc:14`, `gcc (GCC) 14.4.0`. Script `/tmp/gcc_check/run.py` (outside the repo). For each program of `tests/run`, `tests/dynamic` and `tests/codon_gap`:
`canopy prog.py --emit-c`, then in a container `gcc -std=c11 -Wall -Wextra -Werror -O2 -Irt` on `rt.c` and on the generated C, link with `-lm`, run with `timeout 20`, and compare stdout and exit code
with host `python3`. Containers: 60 programs each, `docker run --rm --memory=2g --pids-limit=256`, wall-clock limit 1500 s and output cap by `safe_run`, `ulimit -f` inside.
Final run at head `revision-00000000000000ff` (round 4 included), through `/tmp/gcc_check/run.py`, command
`python3 -I /tmp/gcc_check/run.py <repo copy> /tmp/gcc_check/canopy run,dynamic,codon_gap` (canopy built with `odin build src -out:/tmp/gcc_check/canopy -vet -strict-style`). Result:

```
emitted 604, rejected 0
Counter({'match': 604})   -> compiled 604, matched 604, mismatched 0, GCC compile failures 0
```

What it found: an earlier run (at `revision-00000000000000df`, 552 programs) reported one GCC-only warning, `-Wtautological-compare` on a bool `|` in generated C (clang did not warn). It was fixed in the emitter.
Intermittent harness problem, not a compiler problem: in two earlier runs, some container batches saw a truncated `rt.h` (`unterminated #ifndef RT_H`) or printed `RT_FAIL`, so their 60 programs got no result.
The same files compile in the next run, so I treat it as a bind-mount sync race after the host copy (OrbStack). I did not prove the cause. The script now waits for `sync`, checks `rt.h` inside the container, and re-runs a batch that produced no result (up to 3 attempts); in the final run every batch passed on the first attempt.
Not tested: x86-64 Linux, other GCC versions.

Round 5 rerun (runtime C changed in the audit round), head `revision-0000000000000134`, same command and limits (`gcc (GCC) 14.4.0`, `docker run --rm --memory=2g --pids-limit=256`, 11 batches, every batch passed on the first attempt):

```
emitted 657, rejected 0
Counter({'match': 657})   -> compiled 657, matched 657, mismatched 0, GCC compile failures 0
```

`docker ps -a` shows no container left behind. Still not tested: x86-64 Linux, other GCC versions.

Round 6 rerun (the emitter changed: comparison chains, conditional-expression chains and `and`/`or` chains), head `revision-000000000000013a`, same script and limits (`gcc (GCC) 14.4.0`, `docker run --rm --memory=2g --pids-limit=256`, 12 batches, every batch passed on the first attempt), over `run`, `dynamic`, `codon_gap` and the ten chain programs the harness generates (M2.15):

```
emitted 668, rejected 0
Counter({'match': 667, 'MISMATCH': 1})   -> compiled 668, GCC compile failures 0
```

The one `MISMATCH` is `chain_unary_ternary`, whose expected output cannot come from `python3` (CPython cannot parse it), so the script compared it with a CPython error. I compared it by hand against its expected lines in a second container run: match. Net: 668 of 668 compile with `-std=c11 -Wall -Wextra -Werror -O2` and agree with their expected output. Not tested: x86-64 Linux, other GCC versions.

## M2.7 Random differential testing (worker report, not re-run by me)

A combined generator (`/tmp/m2_fuzz/gen*.py`, driver `run.py`) over all milestone-2 features was run: about 22,000 programs generated, well over 5,000 accepted and compared against `python3`
on stdout and exit code (every program under time, memory and output limits), about 12% also under `-O2 -fsanitize=address,undefined`, with no sanitizer finding. Rejection rate 5 to 7% (14% in one batch, mostly
`abs()/int()/float()` of a value of unknown type). Final 2,500-seed run: 0 mismatches, 0 C compile failures. Bugs found and fixed: `globals()[name]` reads of module variables,
`==`/`!=` between unrelated types, `str * bool`, an uncalled unannotated function, a declared `Optional` read through `globals()`, and an absent field that must show the class attribute (revisions `ce` to `df`).
Earlier workers' own differential runs (about 8,400 container programs, 1,500 class programs, 1,060 function-instance programs, about 1.8 million runtime cases) are in their reports.

After that, I probed four more cases by hand against `python3` and found silent differences that the fuzz did not generate: `v[0].real`, `hasattr(5, "real")`, `getattr(v[0], "real", 9)` and `v[0].bit_length()` with `v` a mixed list.
Fixed at `revision-00000000000000e4`: builtin attribute names that no code of the program assigns are now rejected on a value of unknown type (`ck_py_only_name`), with four reject tests.

## M2.8 Known gaps

Constructs accepted whose output can differ from CPython, then constructs rejected because an exact match is not feasible now. The rejected-constructs list with reasons is in `docs/DESIGN.md` M2.11.

Current list: `docs/GAPS.md`.

- **`%` formatting** (implemented in round 4, `rt_str_format`, `x = 5; x = "a%d"; print(x % 3)` now prints `a3`): `%d`/`%x` etc. of a float outside the 64-bit range raise the 64-bit `OverflowError` where CPython prints a big int.
  Error texts are CPython 3.12/3.13 wording; the installed 3.15 words many differently and raises `ValueError` rather than `TypeError` in a few `%(key)` mix-ups (stderr and exception class only; stdout and exit code are the same).
- **`sys.argv`**: only `len(sys.argv)`, `sys.argv[k]` and `sys.argv[k:u:s]` with a literal `k >= 1` (and `s` absent or a literal >= 1) are accepted, because `argv[0]` is the script path in CPython and the executable path in the binary. `sys.argv` cannot be modified, and every other `sys` attribute is rejected.
  `int(sys.argv[1])` is rejected, because `int()` of a value of unknown type is rejected (milestone-2 rule). The tests were written around this.
- **Builtin attributes through a computed name** (round 5, M2.14): the common builtin methods and attributes now work on values of unknown type. A computed-name `getattr(v, name)` on a value holding a builtin, where `name` is a CPython attribute with no implementation (`isalpha`, `title`, `hex`, a dunder), still aborts with `NotImplementedError`. `hasattr` is exact. Constant names are rejected at compile time when a class of the program also uses the name.
- **`__class__` / `__name__` assignment** (round 5): every constant form is rejected; `setattr(p, <computed '__class__'>, getattr(o, <computed '__class__'>))` still aborts with `NotImplementedError` where CPython changes the class.
- **Dict views through a computed name** (round 5): `m = getattr(d, 'keys'); a = m(); b = m(); print(a | b)` still reaches the dict-view `NotImplementedError` abort (static forms are rejected).
- **Annotations are hints (round 7/8, superseding the round-5 P3 note):** a value that contradicts an annotation prints `[-Wannotation]` and widens the affected slot/parameter/return/container to a tagged `Value`, so the program behaves like `python3` and never raises `TypeError` merely because an annotation is wrong. See `docs/DESIGN.md` "Warnings" and `docs/GAPS.md`.
- **P5**: generator expressions are evaluated eagerly. *(Superseded: they are now fused into their consumer and lazy; see `docs/DESIGN.md` "Generator expressions".)*
- **Big ints, complex numbers**, non-ASCII `int()`/`float()` strings: as in milestone 1.
- **Rejected**: inheritance, special methods other than `__init__`, methods and classes as values, `__dict__`/`__class__`, closures, `*args`/`**kwargs`, keyword arguments to user functions, non-constant defaults, sets, dict comprehensions,
  tuple unpacking, slice assignment, `abs`/`int`/`float` of a value of unknown type, the builtin str/list/dict methods that are not in M2.14, `a is b` between instances, every import except plain `import sys` (only `sys.argv`) and `typing`'s two names.
- **Wrong argument count** to a statically bound function is a compile error (CPython: run-time `TypeError`); through a function value it is a run-time `TypeError`.
- **Unicode tables** come from the installed `python3` (Unicode 17); CPython 3.12 uses 15. **Error text** follows 3.15 wording, only stderr.
- **A local named like a generated function-instance C name** (for example `h__1`) could shadow it.
- **Memory** is never reclaimed. **Recursion**: `RecursionError` at CPython's depth (999 from module level; constructors and generator expressions cost the extra frames CPython counts); the stack limit is raised to at most 64 MB at start-up and `rt_enter` checks a stack floor, so a huge frame raises `RecursionError` instead of crashing. Container nesting for `==`, ordering, `repr` and `hash` stops at 50000 (CPython about 65000). Constructor frame cost in CPython varies with warm-up; canopy counts 2.
- **Accepted known gaps from the round-5 questions** (decided in round 6, nothing changed in the code): computed-name `getattr` of an unimplemented builtin name (`isalpha`, `title`, dunders, and the dict-view route `getattr(d, 'keys')`) aborts with `NotImplementedError`; `setattr` that copies a `__class__` or `__name__` taken from a computed `getattr` aborts with `NotImplementedError`; `Value ** Value` with a base that cannot be proved non-negative is a compile error (M2.10 Q1, Q2, Q4).
- **Parser nesting**: a chain of more than 8000 levels (`+` terms, `and`/`or` operands, unary operators, `**`, conditional-expression links, trailers; a method call `.m()` is two) is rejected with "expression is nested too deeply"; CPython accepts about 61,000 terms of `+`. Comparison chains are not limited (one flat node). Nested parentheses stop at 200 like CPython. Container nesting at run time stops at 50000 (CPython about 65000), unchanged by decision.
- **The 40 GB process** from earlier: not identified (in the sandbox `ps`/`top` were blocked); every script now runs under limits.

## M2.9 Tests edited, moved or deleted

No existing test was weakened or deleted without a replacement. Details and reasons for each: `tests/CHANGES_M2.md`. Moved with the program unchanged except the first line (CPython runs them):
`reject/list_literal`, `dict_literal`, `tuple_literal`, `for_over_str`, `list_annotation` to `tests/run/cont_m1_*`; `reject/type_variable_changes`, `type_ternary_branches` to `tests/dynamic/dyn_m1_*`;
`reject/class_def` to `tests/run/cls_m1_class_def`, `reject/lambda_expr` to `tests/run/fv_m1_lambda_expr`; `reject/untyped_param`, `untyped_param_mixed`, `missing_return_annotation` to `tests/dynamic/dyn_m1_*`.
Each moved because milestone 2 accepts what the milestone-1 test expected to be rejected. The 20 programs of `tests/codon_gap/` were not edited.
Round 4: `tests/reject/typ_import_sys.py` expected `import sys` itself to be rejected (`# expect-error: import`). Its program (`import sys` then `print(sys.argv)`) is still rejected, now because of the bare `sys.argv`; only the first line changed, to `# expect-error: 'sys.argv' cannot be used as a value`.
No other existing test was edited in round 4. New round-4 tests: `sys.argv`: 11 + 1 error-exit in `tests/run` (`sys_args_*`, `err_sys_args_index_error`), 3 in `tests/dynamic` (`dyn_sys_args_*`), 35 in `tests/reject` (`sys_*`);
`%` formatting: 28 in `tests/run` (`fmt_*`, 19 of them `err_fmt_*`), 9 in `tests/dynamic` (`dyn_fmt_*`, `err_dyn_fmt_*`), 1 in `tests/runtime_errors` (`fmt_d_overflow`); no reject tests, since no `%` form is rejected any more.
Harness files changed (mine): `tests/run_tests.py` (also the optional `# args: ...` first-lines convention, round 4), `tests/lexer_test.py`, new `tests/limits.py`.

Round 5: one existing test was edited, `tests/dynamic/dyn_value_arith.py`. `nums[3] ** nums[3]` became `abs(three) ** nums[3]` with a new line `three = 3`, because `Value ** Value` with an unprovable base is now rejected (complex result possible, M2.14 row a). The output is identical (27) and the test still covers a dynamic Value `**`. Nothing else was edited, weakened or deleted; the new round-5 tests are listed per site in M2.14 and in `tests/CHANGES_M2.md`.

## M2.10 The round-5 questions and the person's answers (round 6)

The audit of runtime fallbacks (M2.14) left five questions. The person answered them in round 6. Nothing is open any more.

1. **`__class__` / `__name__` assignment through computed names** (rows f, g). Decided: leave the clear abort and list it as a known gap. No code changed.
2. **Computed-name `getattr` on a value holding a builtin, for a name with no implementation** (row d, and the dict-view route `getattr(d, 'keys')`). Decided: leave the clear abort (`NotImplementedError`) and list it as a known gap. No code changed.
3. **P3: annotations are hints in CPython, canopy trusts them** (row j). Decided: keep trusting annotations and document it as a known difference: a program whose annotations are false gets `TypeError` where CPython keeps running. No code changed.
   *(Superseded by round 7: annotations are hints that warn and widen; current list: `docs/GAPS.md`.)*
4. **`Value ** Value` with an unprovable base is rejected** (row a). Decided: keep rejecting it. No code changed.
5. **Nesting limits** (group E). Decided: raise the operator-chain limit to about 10,000 after checking that the C compilers cope. Done in round 6 (M2.15): the limit is 8000, not 10000, for the reason given there. The container nesting limit (50000) is unchanged, as the person decided.

## M2.14 Round 5: audit of runtime fallbacks that fail where CPython runs the code

The person chose: check each site, then prove it unreachable, make it match CPython, or reject at compile time, with a test for each. Five workers audited by site group (A value operators, B builtin methods, C classes and `globals()`, D design point P3, E sweep and fuzz). Commands: each worker ran under `tests/limits.py` or `/tmp/canopy_limits/safe_run.py`; the head result is in M2.3 and M2.6. The sweep by group E reported more sites than the lead's list; its catalogue (every `rt_fail*` call) was condensed, not reproduced.

| Row | Site | Result | Tests |
|---|---|---|---|
| a | `rt_val.inc` ~271 complex `**` on values | **Rejected** at compile time: a Value `**` is accepted only if the exponent is statically int/bool/Num without float tag or a literal whole number, or the base is a non-negative literal, `abs()`/`len()` or provably non-negative int. Runtime abort kept as defensive. Valid code rejected: `xs[0] ** xs[1]` with an unprovable base (Q4) | `reject/val_pow_complex_*` (7), `dynamic/dyn_pow_value_operands`, `err_dyn_pow_zero_negative` |
| b | `rt_val.inc` ~314 set ops on dict views | **Rejected**: views have their own checker type `TY_VIEW` (kind `Value`, so emitter unchanged) that is only allowed where consumed (for/comprehension iterable, `list/tuple/sum/min/max/len/str/repr/bool/print`, `in`, `==`/`!=`, truth test, expression statement, plain-name assignment of a view-only variable). Set operators, ordering, storing in a container/field, passing to or returning from a function, ternary/`or`, annotations are rejected. No suite program newly rejected. Residual: `getattr(d, 'keys')` via a computed name (Q2) | `reject/val_view_*` (19), `dynamic/dyn_dict_view_consumers`, `err_dyn_dict_view_mutation` |
| c | `rt_val.inc` ~722/~734 `int()`/`float()` of non-ASCII str | **Unreachable**: only a single ASCII `Str_Lit` node reaches `rt_str_to_int/float`; `rt_val_to_int/float` are never emitted. Also fixed a hole: `int()/float()/abs()` of a Value inside specialised copies and lambdas was a run-time TypeError, now a compile error like ordinary code | `reject/val_int_str_*` (10), `val_float_str_*` (2), `val_int_value_in_function`, `val_float_value_in_lambda`, `val_abs_value_in_function`, `dynamic/dyn_int_float_ascii_literals`, `err_dyn_int_literal_empty`, `err_dyn_int_literal_float_text`, `err_dyn_float_literal_invalid` |
| d | `rt_val.inc` ~792, `rt_obj.inc` ~356 "method X.Y is not supported" | **Matched** for the common builtin methods and attributes (new `runtime/rt_meth.inc`, `rt_dunder.inc`, checked against about 2000 generated calls): str count/find/rfind/index/rindex/startswith/endswith/replace/join/split/rsplit/strip/lstrip/rstrip/partition/rpartition/removeprefix/removesuffix/zfill/ljust/rjust/center/splitlines/expandtabs/isspace/isascii/upper/lower; list append/clear/copy/count/extend/index/insert/pop/remove/reverse/sort (CPython 3.15 run detection, exact for NaN under 64 elements); tuple count/index; dict get/pop/popitem/setdefault/update/clear/copy/fromkeys; int/bool/float real/imag/numerator/denominator/bit_length/bit_count/conjugate/is_integer/as_integer_ratio; `hasattr` exact for every dunder. **Rejected** when a class of the program also uses the name: `format isdigit isalpha title capitalize encode isupper islower swapcase casefold format_map from_bytes to_bytes from_number fromhex hex isalnum isdecimal isidentifier isnumeric isprintable istitle maketrans translate isdisjoint mapping mro` through a Value receiver or constant-name `getattr`/`hasattr`. Computed-name `getattr` of an unimplemented name still aborts (Q2) | `dynamic/dyn_bm_str_methods`, `dyn_bm_list_dict_methods`, `dyn_bm_sort_nan`, `dyn_bm_getattr_builtin_names`, `err_dyn_bm_*` (5), `reject/bm_*` (9) |
| e | gap forms: class method named like a builtin method called on a Value; `hasattr(5, 'real')`, `getattr(v[0], 'real', 9)` | **Matched** for implemented names (row d), **rejected** for the others when a class uses the name | same files as row d |
| f | `rt_obj.inc` ~499 assigning `__class__` | **Rejected** for every constant form (`o.__class__ = X`, `setattr/getattr/hasattr/delattr(o, '__class__', ...)`, on instances and Value receivers); classes are never values; non-class value via a computed name now gives CPython's `TypeError` (also `__dict__`). One residual path aborts (Q1) | `reject/class_dunder_class_*` (5), `runtime_errors/class_assign_dunder_class` |
| g | `rt_obj.inc` ~510 assigning `__name__/__qualname__/__module__` on a class | **Rejected** for every constant form; non-str value gives CPython's `TypeError`; assigning a str still aborts (needs a mutable name everywhere), same single residual path as row f (Q1) | `reject/class_dunder_{name_assign,name_assign_type_of,qualname_assign,module_assign,dict_assign,name_read}`, `class_setattr_on_class_name`, `runtime_errors/class_assign_dunder_name`, `err_dyn_setattr_class_*` |
| h | `rt_obj.inc` ~529 / `rt_val_delattr` delete of a field with no present flag | **Unreachable**: every delete path (`del o.f` on an instance, `del v.f`/`delattr(v, 'f')` on a Value marks every class, computed-name `delattr` sets `all_flags`) gives the field a flag, and fields only come from `self.f =` in methods or outside stores, both inside the fixpoint. Runtime check kept | `dynamic/dyn_del_*` (6), `err_dyn_del_twice`, `err_dyn_del_missing_computed`, `err_dyn_del_builtin_receiver` |
| i | `rt_obj.inc` ~678 `rt_globals_setitem` non-str key | **Matched**: non-str keys live in a plain runtime dict (`g_extra`), missing key is `KeyError`, unhashable is `TypeError`; classes are registered at their class statement (a constant-key store to a class name is rejected); `__name__`, `__package__`, `__spec__` return the script values; a module variable read before assignment raises `KeyError`; constant `globals()['sys']` rejected. Statically non-str keys, `in`, `del` and `+=` on `globals()` remain rejected. Leftovers: `__doc__ __file__ __loader__ __cached__ __builtins__` abort; replacing a class through a computed key aborts; names that exist only after `globals()['new'] = ...` are a compile error when read by plain name | `dynamic/dyn_globals_*` (5), `err_dyn_globals_*` (8), `dyn_inst_object_attrs`, `reject/globals_*` (9) |
| j | design point P3 (Value unboxed into a declared slot) | **Audited**: all unbox sites go through `em_unbox` (`rt_val_as_*`, `cls_<C>_cast`, `em_check_num`); only programs that violate their annotations can fail there, except dynamic-call parameters: `fs=[f]; fs[0](3)` with `def f(x: float)` aborted although `mypy --strict` accepts it. **Fixed**: parameters of functions and methods reachable through a dynamic call (`ck_open_params`, `ck_open_method`) now hold every tag their annotation allows (generated C changed in 9 of 615 programs, none newly rejected). The lying-program case is Q3 | `run/p3_thunk_num_params`, `run/p3_value_into_slots`, `dynamic/dyn_p3_value_slots`; lying programs in `/tmp/p3/lies_final/` (28 files, not in the suite) |
| k | sweep (group E) | Genuine CPython errors (`RecursionError`, `OverflowError`, `ZeroDivisionError`, `IndexError`, `KeyError`, dict mutation during iteration, `MemoryError` repeat sizes, `TypeError`/`ValueError` on bad operands, `AttributeError`) agree with CPython. `rt_unreachable` and `em_internal` sit behind checker branches that reject the same construct. Five reachable differences **fixed to match**: (1) a function with a huge frame recursing deeply segfaulted: `rt_enter` now checks `rt_stack_floor` and the soft stack limit is raised to at most 64 MB; (2) container nesting for `==`/ordering/`repr`/`hash` was tied to call depth: separate counter `rt_nest`, limit 50000; (3) recursion depth was off for constructors and generator expressions, which cost extra frames in CPython; (4) a typed function ending in `assert False`/`assert 0` was rejected as "missing return"; (5) about 900 or more chained `not` crashed clang on the generated C: `em_cond` folds the chain | `run/err_rec_big_frame`, `run/err_rec_genexp`, `run/err_rec_ctor_chain`, `run/assert_false_ends_function`, `run/err_assert_false_ends_function`, `dynamic/dyn_deep_nesting`, `err_dyn_deep_nesting_overflow`, `dyn_not_chain_deep` |

Fuzz (group E, generators `/tmp/ge_fuzz/gen_e.py` and `/tmp/ge_fuzz/gen3.py`, driver `run.py`, every program under limits): final head, 2782 programs compared and agreeing plus 9 ending in the decided 64-bit `OverflowError`, 554 under `-O2 -fsanitize=address,undefined` with no finding; 3 mismatches, all the row-d computed-name `getattr` abort (CPython prints a bound-method repr with an address, so those programs are not deterministic). Earlier batches that session: about 4463 `gen_e` and 2499 `gen3` programs, no new mismatch. Top rejection reasons: `**` with a Value operand (109), dict view in a disallowed position (90), `globals()` other than `globals()[name]` (54), `hasattr`/`getattr` of a builtin attribute (53, 38), `int()`/`float()` of a non-literal str (39, 49). These counts are the worker's report; I did not re-run the fuzz.

Known gaps added by round 5: `list.sort()` of 64 or more elements containing NaN can order differently from CPython; `float.as_integer_ratio()` beyond 64 bits (`1e-30`, `1e300`) raises the decided `OverflowError`; the other open items are Q1 to Q5 above.

Current list: `docs/GAPS.md`.

## M2.15 Round 6: the nesting limit

**Result: `P_MAX_NESTING` went from 1500 to 8000.** A chain longer than the limit is a compile error ("expression is nested too deeply"), never a crash and never a wrong binary.

**Why 8000 and not 10000.** Every chain form I tried compiled and matched `python3` at 10000 with clang, and with GCC 14 in Docker (2 GB), except one: a chain of `v and v and ...` or `v or v or ...` over a tagged value inside a function. GCC 14 `-O2` compiled 9000 and 9250 terms but was killed by the 2 GB limit at 9500 and 9750 (and 9990, 10000), so a 10000 limit would let a program through that the C compiler cannot build under the usual limits. I chose 8000, which leaves a margin below the cliff. I did not look for the cause inside GCC.

**How it was checked.** A probe generated about 50 chain forms at 1500, 2500, 5000 and 10000 operators (module level and inside a typed function) with the limit temporarily set to 100000, built each with `canopy -o` (clang, the Mac default) and compared stdout and exit code with `python3`; forms CPython cannot parse (unary chains, `not`, conditional chains, which CPython refuses at about 3000 to 6000) were compared with a hand-computed expected line. The same programs were emitted and compiled in Docker with `gcc:14` (`-std=c11 -Wall -Wextra -Werror -O2`, `--memory=2g --pids-limit=256`). Forms covered: `+ - * // % /` on int, float and tagged values, `str` concatenation and `* 1`, `| & ^ << >>`, comparison chains (`<=`, `==`, mixed, str, tagged, first link false), `and`/`or` over bool, int, tagged values and alternating, `not or`, unary `- ~ +` and `not`, right-nested `if`/`else` (same type and int/float alternating), method chains, `[0]` and `[0:1]` chains, float `**` chains. Found at the old code and fixed:

| Problem found | What I did |
|---|---|
| Comparison chain `a <= b <= ...` of about 2500 links: clang stops ("bracket nesting level exceeded maximum of 2048") because the emitter nested one `if` per link | `em_compare` emits one `do { ... } while (0)` with an `if (!r) break;` per link |
| Right-nested conditional chain of about 2500 links: same clang error, one `else { }` per link | `em_if_exp` emits the chain flat: one `do { if (c1) { r = a; break; } ... r = d; } while (0)`; only for links of the same type as the outer one, other chains keep the old shape |
| `and`/`or` chain: one result temp per link; at module level `not g or not g or ...` made clang need 4.7 GB at 10000 terms (1.7 GB at 5000) | `em_bool_op` extends the shorter chain's result temp in place: one temp per chain. Same program: 117 MB at 7500 |
| canopy itself segfaulted on a method chain of about 6000 calls and on a `[0]` chain of 10000 (recursion in the checker and emitter on the 8 MB stack) | `raise_stack_limit` in `main` raises the soft stack limit to 64 MB (or the hard limit) before anything runs, as `rt.c` does for generated programs |

Chains that CPython and canopy both reject, not touched: nested parentheses, call nesting and list nesting stop at 200 levels in the lexer (CPython's own limit); a right-nested `**` chain is rejected by the existing exponent rule after two levels (`int ** int needs a provably non-negative exponent`), only `1.0 ** 1.0 ** ...` chains run (to 10000, compared with the expected value by hand).

**Exact edge** with limit 8000 (found by bisection at limit 10000, the offsets are the same): 7997 operators for `x + x + ...` (and `* | << not - ~`, `if`/`else` links, `and` and `or` operands) in `print(...)` and in `return`; 7995 for `(x - 1) or ... or x`; 3998 method calls (each is two trailers); 7996 for `[0]` and `[0:1]` chains; an `and`/`or` mix alternates and is accepted longer.

**Tests added (all generated by `tests/run_tests.py`, because 8000-term programs are too long to check in).** `dynamic` (compared with `python3`, 10 programs `chain_*`): arithmetic, bit operators, `and`/`or`/`not`, comparison chains, tagged values, method/subscript/slice chains (7990 or 3990), conditional chains (2100 links, above clang's 2048 bracket limit and below CPython's own limit), a module-level program, and the edge program with exactly 7997 operators in `print` and in `return`. `runtime` (expected output worked out by hand, 1 program `chain_unary_ternary`): `- ~ + not` chains of 7990 and 7989 operators, conditional chains and tagged-value forms that CPython cannot parse. `reject` (13 programs `nest_over_*`): 7998 and 8000 operators of `+`, float `*`, `str +`, `|`, `and`, tagged `or`/`-`, `not`, unary `-`, conditional links, `[0]`, and 4000 method calls, each expecting "nested too deeply". Each chain sits in its own function, because clang took more than two minutes on one function holding twelve 8000-term chains.

**Not done or not tested.** I did not re-run the fuzzers or the ASan/UBSan runs after the emitter change (the full suite and the GCC run above passed). A comparison chain has no nesting limit; I checked 10000 links with clang and GCC and saw canopy accept 30000, but did not compile that. Long `elif` chains (statement nesting, not expression nesting) were not tested. The new tests together run in about 50 s on this machine with all cores.

# Milestone 1 status (kept as written at the end of milestone 1; its remarks about Linux GCC and the missing test limits are superseded by M2.2 and M2.6)



This file records what was run and what was seen. It draws no conclusion about whether canopy should continue.

Head when this file was written: `revision-000000000000006e` (the commit that rewrote the untyped-parameters wording in `docs/DESIGN.md`).
Machine: macOS, Apple Silicon. CPython: `python3` 3.15.3 (the task asked for 3.12 behaviour; no 3.12 is installed, see "Unfinished").
Odin: `dev-2026-12:709b1cf51`.

## 1. Implemented and passing

### Commands run and their results

```
odin version                                    -> dev-2026-12:709b1cf51
odin build src -out:canopy -vet -strict-style   -> exit 0, no output (no warnings)
python3 tests/run_tests.py                      -> exit 0
```

Real output of that last full `python3 tests/run_tests.py` run, at the head above:

```
============================================================
run      206 passed, 0 failed
reject   115 passed, 0 failed
runtime  37 passed, 0 failed
smoke    2 passed, 0 failed
lexer    344 passed, 0 failed, 1 skipped
mypy     243 passed, 0 failed
TOTAL    947 passed, 0 failed
```

`run` = `tests/run/` (compiled binary against `python3`: stdout and exit code), `reject` = `tests/reject/` (compile must fail with the
expected substring), `runtime` = `tests/runtime_errors/` (programs that differ from CPython on purpose: 64-bit OverflowError), `smoke` =
`canopy file.py -o out`, `lexer` = token stream against Python's `tokenize`, `mypy` = `mypy --strict` on `tests/run/`.
The full list of commands used for the checks in sections 3 and 4 is given there.

### What milestone 1 covers

Everything in the milestone spec plus the decisions made while building it (details and reasons in `docs/DESIGN.md`):

- `canopy file.py -o out`, `--emit-c out.c`, `--cc <path>`, `--dump-tokens`, `--dump-ast`; exit 1 on a compile error, first error aborts.
- Types `int` (signed 64-bit, checked `+ - * unary- ** <<`), `float`, `bool`, `str` (UTF-8, `len` counts code points), `None`.
- Module-level statements and fully annotated `def` functions with recursion (CPython's recursion limit is emulated).
- All the spec's operators and statements, chained comparisons, `and`/`or` value semantics, `for ... in range(...)` with 1 to 3 arguments.
- Added by decisions: `<< >> & | ^ ~` and their augmented forms; `in` / `not in` on `str`; `is None` / `is not None`; chained assignment;
  `int('literal')` and `float('literal')` (ASCII literals only); float `**` under the literal-exponent rule; reads of possibly-unbound
  variables checked at run time.
- Tagged runtime value `rt_num` (int, float or bool tag) for slots declared `float` or `int` that an int or bool can reach.
- Runtime errors print `<ErrorName>: <message>` to stderr and exit 1.
- Compiler layout as specified: `#soa` tokens, flat `u32` AST, interning, the arenas of the spec; one file and one entry procedure per stage.

The workers' own differential runs (not re-run for this file; their reports, not something I saw now): about 650,000 runtime cases against
`python3` with 0 mismatches at `-O0` and on a sample under ASan/UBSan, and about 3,900 random mixed-type programs with 0 mismatches.

## 2. Unfinished

Known gaps (each is a construct canopy rejects, or a place where it differs from CPython on purpose):

Current list: `docs/GAPS.md`.

- **Big ints (F13).** Ints are arbitrary precision like CPython with a fast path for values that fit in 64 bits; the old 64-bit `OverflowError` is gone.
  `range()` with bounds or a step beyond int64 iterates like CPython (tests `tests/run/big_range_*.py`). Remaining big-int gaps (a huge range given to `sum`/`min`/`max`/`set`/`tuple`, fixed 4300-digit limit, speed/memory) are in `docs/GAPS.md`; the design is DESIGN "Big ints". (Decided.)
- **Complex numbers.** A float `**` whose base may be negative and whose exponent is not a constant whole number is rejected. (Decided rule.)
- **`float ** int-variable`** is also rejected by that rule, although it can never be complex. An exact match is possible; not built.
- **`int ** int` with an exponent not provably non-negative** (`2 ** n` where `n` is not a literal, a bool, `len()`/`abs()`, or a non-negative
  `range` variable): rejected, because the result type depends on the value (int or float).
- **`int(s)` / `float(s)`** of anything but an ASCII string literal, `int(s, base)`, and non-ASCII literals: rejected (CPython's Unicode digit
  and whitespace tables are not implemented).
- **Escapes.** Surrogate escapes (`'\ud800'`) and `\N{...}` are rejected. (Decided.) Non-ASCII identifiers are rejected.
- **Variables first assigned inside a loop body and read earlier in that body**: CPython accepts, canopy rejects ("type is not known yet").
- **An inferred (not declared) variable that receives a value of another type** is rejected; only declared slots hold tagged values.
- **Recursion.** The `RecursionError` cutoff matches CPython (depth 999 from module level). A function whose C frame is over about 8 KB, recursed
  to the limit, would overflow the default 8 MB C stack and crash.
- **Memory.** Runtime strings are never freed (`str * n` above 16 GiB is a `MemoryError`).
- **Error text.** Only the first line `<ErrorName>: <message>` is written to stderr, no traceback. ZeroDivisionError and similar messages use 3.12
  wording; the installed CPython is 3.15.3, so these were not compared against a real 3.12. The DeprecationWarning of `~bool` is not printed.
- **Platforms.** Only macOS (Apple clang) was available. The generated C and `rt.c` were not compiled with GCC on Linux; they use C11,
  plain ISO C11 with no compiler extension; GCC 14 and TinyCC were run later, see "Portable C (plain C11)" in `docs/DESIGN.md`.
- **Everything outside the subset** is rejected with a compile error: classes, lists, dicts, sets, tuples, subscripts, attribute access, f-strings,
  imports, generators, decorators, lambdas, `try`/`with`/`raise`/`del`, nested functions, functions as values, keyword arguments on user
  functions, `for` over anything but `range`, `while ... else`, tuple targets, `:=`, `@`, and unannotated parameters
  (`untyped parameters are not supported yet`). The complete list with reasons is in `docs/DESIGN.md`.
- **Planned design for unannotated parameters** (decided, not built): one specialised copy of the function per argument-type combination, as Codon
  does; the tagged value is only for types the compiler cannot work out. See the last section of `docs/DESIGN.md`.

Other unfinished items:

- **Tests edited.** I edited 11 existing tests after the suite first ran, and added 2:
  - Values beyond 64 bits replaced by in-range ones: `bounds_divmod`, `prog_isqrt_newton`, `shl_augmented`, `err_int_inf`.
  - Float `**` with a non-literal exponent replaced by literal exponents or bases (the decided rule): `pow_float`, `fslot_arith`,
    `assign_aug_float`, `errx_float_pow_overflow`, `errx_float_zero_neg_pow`.
  - Tuple display removed (not supported): `shl_variable`. `int(str(77))` removed (decided literal-only rule): `str_conv`.
  - Added: `bit_invert_bool`, `pow_nonneg_proofs`.
- **`tests/run_tests.py` has no memory cap and no output cap**, and when a timeout expires it kills only the direct child, so a `cc` child
  could survive. Another task owns that file; I did not change it. The scratch scripts used during the work were given limits
  (`/tmp/canopy_limits/safe_run.py`); I did not find the process that used about 40 GB.
- **`docs/DESIGN.md` claims were not recorded** with `record_documentation_claims`; they are plain text.
- **Gcc on Linux** and **a real CPython 3.12** were not available (see the gaps above).

## 3. Codon comparison

Source: `docs/CODON_COMPARISON.md`, written by another task. The tables and claim checks in this section are copied from it unchanged.
Codon **0.20.8** (`~/.codon/bin/codon`, built per program with `codon build -release`), CPython 3.15.3.

**Revision covered.** That file's comparison ran at earlier revisions: `tests/run/` first run (197 files) at `revision-0000000000000051`,
a second run of 7 files added after the first at `revision-0000000000000065`, `tests/codon_gap/` (20 files) at `revision-0000000000000065`,
`tests/runtime_errors/` (37 files) between revisions 51 and 65. I edited 11 of the `tests/run/` files after the first run and 2 more files were
added later, so the table below does not describe the current `tests/run/`. Section 3.3 gives a fresh run at the current head.

### 3.1 Summary table (copied)

| Group | Files | Accepted | Rejected | Matched | Mismatched |
|---|---|---|---|---|---|
| `tests/run/` (197 + 7) | 204 | 168 | 36 | 109 | 59 |
| `tests/codon_gap/` | 20 | 7 | 13 | 6 | 1 |
| `tests/runtime_errors/` | 37 | 35 | 2 | not scored (these differ from CPython by design) | not scored |

"matched" = stdout byte-identical to `python3 file.py` and equal exit codes. A non-zero exit from `codon build` counts as rejected.
Of the 36 rejected in `tests/run/`, 33 are compile errors with a message and 3 are Codon compiler crashes (`is_chain`: SIGSEGV; `logic_not` and
`fslot_convert`: SIGABRT). Of the 59 mismatched: 23 print the same stdout but Codon exits with SIGABRT where CPython exits 1 (22 programs) or aborts
part-way through (1); 20 run to completion with exit 0 where CPython raises an error and exits 1; 15 exit 0 on both with different stdout;
1 (`range_limits`) wrapped its counter and printed without end.

### 3.2 Claim checks and the `tests/codon_gap/` table (copied)

| Program | Feature | Codon | Result |
|---|---|---|---|
| method_assign_class | assign a new method to a class at run time | rejected | 15 (1-4): error: 'Dog[T_name.0]' object has no attribute 'speak' |
| method_assign_instance | assign a function to one instance | rejected | 9 (1-2): error: 'Box[int]' object has no attribute 'show' |
| method_replace | replace an existing method on the class | rejected | 15 (1-8): error: 'Greeter' object has no attribute 'hello' |
| attr_instance_outside | new attribute on an instance from outside | rejected | 10 (1-2): error: 'Point[int,int]' object has no attribute 'label' |
| attr_class_outside | new attribute on a class from outside | rejected | 6 (1-7): error: 'Config' object has no attribute 'debug' |
| attr_delete | `del instance.attr` | rejected | 10 (1-9): error: cannot delete given expression |
| func_replace_module | replace a module-level function (`def` twice, then `price = cheap`) | accepted | matched (output `30`, `75`, `3 25`) |
| func_replace_globals | replace a module function through `globals()[name]` | rejected | 18 (1-8): error: name 'globals' is not defined |
| setattr_computed | `setattr`/`getattr` with a computed name; also `hasattr`/`getattr` with a default | rejected | 8 (5-42): error: expected static expression |
| var_two_types | unannotated variable holds int, str, float, list, None in turn (module level) | accepted | mismatched: line 4 `[1, 2, 3] list` vs `[1, 2, 3] List[int]`; all other lines identical |
| var_two_types_in_function | same, as a local variable inside a function | accepted | matched |
| var_types_branch | variable gets a different type on different branches or loop iterations | rejected | 8 (5-24): error: 'str' does not match expected type 'int' |
| list_mixed | list of int, str, float, None, bool, list | rejected | 2 (9-44): error: 'Optional[int]' does not match expected type 'Optional[List[int]]' |
| dict_mixed | dict with values of different types | rejected | 2 (5-57): error: 'Optional[str]' does not match expected type 'Optional[float]' |
| nested_json_like | nested dicts and lists with mixed values, walked with `isinstance` | rejected | 6 (13-32): error: 'Optional[int]' does not match expected type 'Optional[str]' |
| union_return | function returns str, int or float on different branches | rejected | 6 (9-17): error: 'str' does not match expected type 'int' |
| untyped_params | unannotated `add(a, b)` called with int, float, str, list | accepted | matched |
| union_typing | `Union[int, str]`, `Optional[int]`, `list[Union[int, str]]` | accepted | matched |
| dict_order | dict insertion order | accepted | matched (see claim checks) |
| unicode_strings | non-ASCII `len`, index, slice, print | accepted | matched (see claim checks) |

Claim checks from that file:

- **"Dicts keep insertion order".** `tests/codon_gap/dict_order.py` was accepted and matched CPython byte for byte, exit 0 on both. It covers
  7 string keys, `.values()` and `.items()`, `del` followed by re-insertion of the same key, 6 int keys inserted in non-sorted order, printing the
  dict, and a stress part with 400 pseudo-random int keys with deletions and re-insertions. In Codon 0.20.8, in these tests, dicts did keep insertion
  order. This disagrees with the documented-differences page the brief mentions; that page was not re-read.
- **"Strings are full Unicode".** `tests/codon_gap/unicode_strings.py` was accepted and matched CPython byte for byte (`len` 19 for
  `héllo wörld ✓ 日本語 😀`, indexing, slicing, `ord`/`chr`, iteration, `upper()`, ordering). The `tests/run/` programs `in_unicode`, `str_unicode`,
  `unicode_concat`, `unicode_escape_values`, `unicode_len`, `unicode_ordering` and `unicode_roundtrip` also matched. In these tests, strings
  behaved as Unicode (code points), not ASCII.
- **Unannotated parameters, one copy per argument type.** `untyped_params`: `add(a, b)` called with int, float, str and list was accepted and
  matched CPython. How many copies Codon generates was not inspected.
- **`Union[...]` types.** `union_typing` was accepted and matched.
- **Mixed-type lists.** Rejected without a `Union` annotation (`list_mixed`, `dict_mixed`, `nested_json_like`); the annotated
  `list[Union[int, str]]` in `union_typing` was accepted.
- **Functions returning different types on different branches.** Rejected (`union_return`).
- **A variable holding different types.** Accepted and matched when the types change by sequential assignment, at module level and in a function
  (`var_two_types`, `var_two_types_in_function`; only the printed type name `List[int]` vs `list` differs). Rejected when the type depends on a
  branch or loop (`var_types_branch`).
- **No run-time changes to a class's fields or methods.** All six class-changing programs were rejected.
- **Replacing a module-level function.** Accepted and matched with a second `def` or `name = other_function` (`func_replace_module`); rejected
  through `globals()` (`func_replace_globals`).
- **`setattr`/`getattr` with a computed name.** Rejected, `expected static expression`.

### 3.3 Fresh run at the current head (mine)

I re-ran all of `tests/run/` (206 files) and `tests/codon_gap/` (20 files) at `revision-000000000000006e`, with the same Codon, so the lists in
section 5 describe the current files. For each program: `python3 -I FILE`; canopy (`canopy FILE --emit-c out.c`, then
`cc -std=c11 -Wall -Wextra -Werror -Iruntime out.c runtime/rt.c -lm`, then the binary); `codon build -release` then the binary. Stdin is
`/dev/null`. Every child ran through `/tmp/canopy_limits/safe_run.py`: process-group kill, polled resident-memory cap (CPython 1 GiB, canopy
binary 2 GiB, `codon build` 4 GiB, Codon binary 2 GiB), output cap (1 MiB for CPython, 4 MiB otherwise), time limits (CPython 20 s, canopy
binary 30 s, `cc` 120 s, `canopy` 60 s, `codon build` 300 s, Codon binary 60 s). The only limit that was hit was an output limit on Codon's
`range_limits` binary (the counter wraps and it prints without end), as in the copied file. The script is `/tmp/canopy_status/status_cmp.py` and its
results are `/tmp/canopy_status/results.json` (outside the repository).

| Group | Files | canopy accepted | canopy matched CPython | canopy rejected | Codon accepted | Codon matched | Codon mismatched | Codon rejected |
|---|---|---|---|---|---|---|---|---|
| `tests/run/` | 206 | 206 | 206 | 0 | 169 | 112 | 57 | 37 |
| `tests/codon_gap/` | 20 | 0 | 0 | 20 | 7 | 6 | 1 | 13 |

Against the copied table: Codon's `tests/codon_gap/` row is identical. In `tests/run/` the differences are the two new files (`bit_invert_bool`:
rejected by Codon; `pow_nonneg_proofs`: handled) and two edited files that Codon now handles (`prog_isqrt_newton`, `shl_augmented`). The
other edited files kept their earlier Codon outcome: `pow_float`, `assign_aug_float`, `shl_variable`, `str_conv` matched before and now;
`bounds_divmod`, `err_int_inf`, `fslot_arith`, `errx_float_pow_overflow`, `errx_float_zero_neg_pow` mismatched before and now.

## 4. canopy on `tests/codon_gap/` (20 programs)

Each was run as in section 3.3. All 20 are rejected at compile time (exit 1, message `file:line:col: error: ...`), so none was compiled or
compared with `python3`; `python3` runs each of them cleanly (exit 0). canopy's first error line:

| Program | canopy | First error (line:col, message) | Codon (same file) |
|---|---|---|---|
| attr_class_outside | rejected | 2:1 classes are not supported | rejected |
| attr_delete | rejected | 2:1 classes are not supported | rejected |
| attr_instance_outside | rejected | 2:1 classes are not supported | rejected |
| dict_mixed | rejected | 2:5 dict displays and dict comprehensions are not supported | rejected |
| dict_order | rejected | 2:5 dict displays are not supported | accepted, matched |
| func_replace_globals | rejected | 18:1 subscripts are not supported (lists, dicts, tuples and generic types such as li... | rejected |
| func_replace_module | rejected | 2:1 missing return annotation on function 'price': the return type must be decl... | accepted, matched |
| list_mixed | rejected | 2:9 list displays and list comprehensions are not supported | rejected |
| method_assign_class | rejected | 2:1 classes are not supported | rejected |
| method_assign_instance | rejected | 2:1 classes are not supported | rejected |
| method_replace | rejected | 2:1 classes are not supported | rejected |
| nested_json_like | rejected | 2:8 dict displays and dict comprehensions are not supported | rejected |
| setattr_computed | rejected | 2:1 classes are not supported | rejected |
| unicode_strings | rejected | 5:7 subscripts are not supported (lists, dicts, tuples and generic types such as li... | accepted, matched |
| union_return | rejected | 10:10 list displays and list comprehensions are not supported | rejected |
| union_typing | rejected | 2:1 import statements are not supported | accepted, matched |
| untyped_params | rejected | 9:11 list displays and list comprehensions are not supported | accepted, matched |
| var_two_types | rejected | 3:10 attribute access '.__name__' is not supported | accepted, mismatched |
| var_two_types_in_function | rejected | 4:14 attribute access '.__name__' is not supported | accepted, matched |
| var_types_branch | rejected | 2:1 import statements are not supported | rejected |

Accepted by canopy: 0 of 20. Matched with `python3` among the accepted: not applicable (none accepted).

## 5. The two lists

"Handles" means the program compiles and its stdout and exit code equal CPython's. `tests/runtime_errors/` is left out. Counts cover the 226
programs of `tests/run/` (206) and `tests/codon_gap/` (20), from the run in section 3.3. `tests/run/` was written by the test task for the
canopy spec, and in 47 of its programs `python3` itself exits 1 on purpose (the `err_*`, `errstr_*` and `errx_*` programs); such a program counts
as handled when canopy's stdout and exit code equal CPython's.

### 5.1 canopy handles, Codon does not: 94 programs (all in `tests/run/`)

arith_basic, arith_truediv, arith_unary, bit_augmented, bit_bool, bit_invert_bool, bit_shr, bool_arith, bounds_divmod, bslot_arith,
bslot_arith_float, bslot_basic, bslot_bitwise, bslot_compare, bslot_convert, bslot_logic, bslot_minmax, bslot_params, bslot_pow_neg,
bslot_tagchange, bslot_ternary, bslot_ternary_float, cmp_int_float, conv_str_whitespace_sign, err_after_loop, err_assert_fail,
err_assert_message, err_bslot_floordiv_zero, err_bslot_mod_zero, err_bslot_pow_neg_zero, err_bslot_truediv_zero, err_float_floordiv_zero,
err_float_mod_zero, err_float_pow_negzero_base_neg, err_float_pow_overflow_const_base, err_float_pow_overflow_float_exp,
err_float_pow_overflow_huge, err_float_pow_overflow_int_exp, err_float_pow_paren_huge_neg, err_float_pow_paren_neg_zero,
err_float_pow_paren_zero_neg, err_float_pow_zero_huge_neg, err_float_pow_zero_negative, err_int_inf, err_int_nan, err_parse_float_dots,
err_parse_float_empty, err_parse_float_exponent, err_parse_float_word, err_parse_int_abc, err_parse_int_empty, err_parse_int_inner_space,
err_parse_int_point, err_parse_int_prefix, err_parse_int_underscore, err_pow_const_base_zero_neg_slot, err_range_zero_step,
err_shift_negative, err_shift_negative_zero, err_shr_negative, err_shr_negative_zero, err_zero_div_int, err_zero_mod, err_zero_truediv,
err_zero_truediv_float, errstr_assert_after_output, errstr_assert_in_loop, errx_float_pow_overflow, errx_float_zero_neg_pow,
errx_int_of_inf, errx_int_of_nan, floordiv_int, fslot_arith, fslot_basic, fslot_branches, fslot_compare, fslot_convert, fslot_logic,
fslot_mutate, fslot_params, fslot_ternary, func_basic, in_chain, in_order, is_chain, logic_not, logic_short_circuit, logic_truthiness,
mod_int, none_is_x, pow_const_base_float_slot, pow_int, range_limits, shl_bool

### 5.2 Codon handles, canopy does not: 6 programs (all in `tests/codon_gap/`)

dict_order, func_replace_module, unicode_strings, union_typing, untyped_params, var_two_types_in_function

### 5.3 For reference

Handled by both: 112 programs (all in `tests/run/`). Handled by neither: 14 programs (all in `tests/codon_gap/`: attr_class_outside, attr_delete,
attr_instance_outside, dict_mixed, func_replace_globals, list_mixed, method_assign_class, method_assign_instance, method_replace,
nested_json_like, setattr_computed, union_return, var_two_types, var_types_branch).
Totals: 94 + 6 + 112 + 14 = 226.
