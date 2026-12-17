# Changes to milestone-1 tests during milestone 2 (kept up to date by the tests worker)

Rule used: a milestone-1 reject test whose program is now a valid, accepted feature is **moved** to `tests/run/` (passes
`mypy --strict`) or `tests/dynamic/` (does not), with the program text unchanged and only the first line replaced by a
descriptive comment (CPython runs it, so it has no `# expect-error:` header any more). A reject test that must stay a
reject test is kept; its expected substring is changed only when the compiler's message changes. No test was weakened,
skipped or deleted without a replacement.

## Moved (deleted from tests/reject, added elsewhere with the same program)

| milestone-1 file | now | reason |
|---|---|---|
| `tests/reject/list_literal.py` | `tests/run/cont_m1_list_literal.py` | list displays are item 1; the program `xs = [1, 2, 3]; print(len(xs))` is valid and passes mypy |
| `tests/reject/dict_literal.py` | `tests/run/cont_m1_dict_literal.py` | dict displays are item 1 |
| `tests/reject/tuple_literal.py` | `tests/run/cont_m1_tuple_literal.py` | tuple displays are item 1 |
| `tests/reject/for_over_str.py` | `tests/run/cont_m1_for_over_str.py` | `for` over a str is item 1 (milestone 1 allowed only `range`) |
| `tests/reject/list_annotation.py` | `tests/run/cont_m1_list_annotation.py` | `list[int]` annotations are item 1/3 |
| `tests/reject/type_variable_changes.py` | `tests/dynamic/dyn_m1_variable_changes.py` | an unannotated variable that holds int then float is now accepted (widening to `Num`); mypy rejects it, so it is a dynamic test |
| `tests/reject/type_ternary_branches.py` | `tests/dynamic/dyn_m1_ternary_branches.py` | `1 if c else "a"` now has the joined type `Value`; accepted; mypy accepts the join `object` but the file lives with the other widening tests |

## Kept unchanged although the parser now accepts the syntax (the checker still rejects them in round 1)

These stay in `tests/reject` with their milestone-1 header. They must be revisited when their item lands; the decision for
each is recorded here so nothing is silently weakened.

| file | expectation | decision |
|---|---|---|
| `set_literal.py` (`set`) | parser message `set displays are not supported` | unchanged, still matches |
| `tuple_unpack.py` (`tuple`) | parser message `tuple unpacking is not supported ...` | unchanged, still matches |
| `del_stmt.py` (`del`) | `del x` of a plain name, parser message `'del' of a plain name is not supported` | unchanged, still matches |
| `class_def.py` (`class`) | classes are item 2 (a later round) | unchanged until classes land; then move or change (listed below when it happens) |
| `attribute_assign.py`, `dunder_class.py`, `dunder_dict.py` | attribute access on an int | unchanged: attribute access on a scalar stays a compile error; message to be confirmed with the checker |
| `lambda_expr.py` (`lambda`) | lambda is item 5 | unchanged until item 5 |
| `untyped_param.py`, `untyped_param_mixed.py` | untyped parameters are item 4 | unchanged until item 4 |
| `import_stmt.py`, `from_import.py` (`import`) | `import os`, `from math import sqrt` stay rejected | unchanged, the checker message names the module |
| `setattr_call.py`, `range_as_value.py`, `in_*_int_*.py`, `not_in_int_left.py` | scalar-only misuse | unchanged; the `only supported with str` text of the `in` tests changes with the checker (see below if edited) |

## Edited

(none so far)

## Deleted without replacement

(none)

## Counts of new tests (round 1, tests worker)

| group | item 1 (containers) | item 3 (typing/imports) | widening |
|---|---|---|---|
| `tests/run` (mypy --strict clean) | 33 `cont_*` programs + 21 `err_cont_*` error-exit programs (+5 moved milestone-1 programs, `cont_m1_*`) | 13 `typ_*` programs | - |
| `tests/dynamic` (no mypy) | 18 `dyn_*` programs + 26 `err_dyn_*` error-exit programs (+2 moved milestone-1 programs, `dyn_m1_*`) | - | 10 `dyn_widen_*` (module level, function level, loops, branches, Num, swap, chained, global read, operations) |
| `tests/reject` | 67 `cont_*` (set/dict/tuple-unpack/starred/del/str,list,dict methods/slice assignment/generator expressions/builtins/type/isinstance/annotations/declared-type mismatch) | 25 `typ_*` (every other import form, Union/Optional misuse) | included in `cont_declared_*` |
| `tests/runtime_errors` | 10 `overflow_*` programs for containers (list/dict/tuple/comprehension/generator-expression arithmetic past 64 bits) | - | - |

## Substrings that are provisional (the checker of round 1 had not landed when this was written)

The parser messages were read from `src/parser.odin` and are final: `set displays are not supported`, `set comprehensions ...`,
`dict comprehensions ...`, `tuple unpacking is not supported`, `tuple targets are not supported`, `star arguments ...`, `'del' of a plain
name is not supported`, `'del' of a tuple or list target ...`, `dict unpacking`, `slices inside a tuple subscript ...`,
`annotated assignment to an attribute or a subscript ...`. The checker was still the interim version that rejects every new node with
`... are not supported yet`; the following expected substrings are therefore taken from the checker contract comment, not from a real
message, and must be re-checked once the checker lands (run `python3 tests/run_tests.py --only reject -k cont_ -k typ_`):
`unsupported method` (14 files `cont_*_method_*`), `slice` (`cont_slice_*`), `generator expression` (`cont_genexpr_*`), `import` (all
`typ_import_*`, `typ_from_*`), `Union` / `Optional` (misuse), `unhashable`, `iterable` (`cont_for_over_int`), `len`, `type`, `isinstance`, `Foo`, `Bogus`,
`Any`, `unsupported type annotation`, `return`.

## Contract points found while writing the tests (reported to the lead)

* `x: tuple[int, ...]` is a parser error (`'...' (Ellipsis) is not supported`), so no test uses it; the DESIGN says `tuple[...]` annotations are accepted.
* `int(s)` / `float(s)` of a non-literal str stays rejected (milestone 1), and `int()/float()/abs()` of a Value is a compile error, so no test applies
  them to container elements.
* `object` is not an accepted annotation; mixed containers in `tests/run` are written without an annotation (mypy infers `list[object]`).
* A static list/dict key (`{[1]: 2}`, `[1] in d`) is a compile error per the contract although CPython only fails at run time: tested as reject
  (`cont_dict_literal_list_key`, `cont_contains_dict_in_dict`) and, with a run-time key, as `err_dyn_unhashable_*`.
* `typ_import_after_use`: CPython raises NameError (the module-level annotation is evaluated before the import), so canopy must reject it.
* DESIGN P3 (a `Value` stored in a declared `int`/`str` slot aborts with TypeError although CPython does not) is the one place where an accepted
  program can differ from CPython; it is not testable against `python3` and no test covers it.
* Runtime error texts of CPython 3.15 (the installed `python3`) differ from 3.12 in some messages (`cannot use 'list' as a dict key ...`,
  `argument of type 'int' is not a container or iterable`); only stderr is affected, stdout and exit code are compared.

# Round 2 (items 2, 4, 5: classes, unannotated parameters, functions as values)

## Moved milestone-1 reject tests (program text unchanged, first line replaced)

| milestone-1 file | now | reason |
|---|---|---|
| `tests/reject/class_def.py` | `tests/run/cls_m1_class_def.py` | `class Point: pass` is accepted (item 2) |
| `tests/reject/lambda_expr.py` | `tests/run/fv_m1_lambda_expr.py` | `f = lambda x: x + 1` (never called) is accepted (item 5); mypy --strict is clean because the lambda is not called |
| `tests/reject/untyped_param.py` | `tests/dynamic/dyn_m1_untyped_param.py` | unannotated parameters are accepted (item 4); mypy --strict rejects them, so it is a dynamic test |
| `tests/reject/untyped_param_mixed.py` | `tests/dynamic/dyn_m1_untyped_param_mixed.py` | same, `def add(a: int, b) -> int` |
| `tests/reject/missing_return_annotation.py` | `tests/dynamic/dyn_m1_missing_return_annotation.py` | a missing return annotation is inferred now (M2.5); mypy --strict wants the annotation |

## Milestone-1 reject tests kept, to re-check when the class and specialisation checkers land

`attribute_assign.py` (`x = 1; x.foo = 2`, `attribute`), `dunder_class.py` (`__class__`), `dunder_dict.py` (`__dict__`), `setattr_call.py` (`setattr` on an int:
the message may stop naming `setattr` once constant-name `setattr` is compiled like `o.name = v`), `decorator.py` (`decorator`), `global_stmt.py`, `call_too_many_args.py`
(`argument`), `type_call_argument.py` (`argument`), `print_bad_keyword.py`. Nothing was edited; revisit if the checker's message changes.

## New tests of round 2 (tests worker)

| group | item 2 (classes) | item 4 (unannotated parameters) | item 5 (functions as values) |
|---|---|---|---|
| `tests/run` (mypy --strict clean) | 15 `cls_*` + 4 `err_cls_*` (+1 moved `cls_m1_class_def`) | none possible (mypy requires annotations) | 7 `fv_*` (+1 moved `fv_m1_lambda_expr`) |
| `tests/dynamic` | 12 `dyn_cls_*` + 10 `err_dyn_cls_*` | 19 `dyn_fn_*` + 7 `err_dyn_fn_*` (+3 moved `dyn_m1_*`) | 16 `dyn_fv_*` + 7 `err_dyn_fv_*` |
| `tests/reject` | 20 `cls_*` | 14 `fn_*` | 10 `fv_*` |
| `tests/runtime_errors` | 3 `overflow_cls_*` | - | - |

`tests/runtime_errors` must pass `mypy --strict` (the self-check enforces it), so run-time overflow of unannotated functions, lambdas and slots cannot be tested there;
they would need `# expect-*` headers in `tests/dynamic`, which the harness does not read (dynamic programs are compared with `python3`, which does not overflow). Reported to the lead.

## Decisions while writing

* `tests/reject/fv_nonlocal.py` expects `nested functions are not supported`: a `nonlocal` statement that CPython accepts needs an enclosing function, and the
  parser rejects the nested `def` before it reaches the `nonlocal`. The `nonlocal` message itself is only reachable inline.
* A reject program must be valid Python, so `def f(a, b=1, c)` (a CPython SyntaxError) and a `nonlocal` with no binding are not reject files; the parser message
  `parameter without a default follows parameter with a default` is not covered by a file.
* `tests/run` cannot hold unannotated lambdas that are called (mypy: `no-untyped-call`), so those are `tests/dynamic/dyn_fv_lambda_*`.
* `tests/run/cls_two_classes.py` uses an empty-string sentinel instead of `None` for the reader field, because mypy infers the type of `self.reader = None`.
* Substrings that are the parser's final messages: `inheritance is not supported`, `nested classes are not supported`, `nested functions are not supported`, `module level`,
  `decorators are not supported`, `tuple unpacking is not supported`, `star parameters`, `global`. Substrings that come from the checker and must be re-verified when the class
  and specialisation checkers land (they were not committed at revision b5): `__slots__`, `__str__`, `__eq__`, `__repr__`, `__len__`, `keyword`, `__class__`, `Missing`,
  `closure`, `default`, `argument`, `keyword arguments are not supported when calling`, `keyword arguments are not supported`, `attribute`. Each is the name of the rejected construct, which any
  reasonable message contains; the first run of `--only reject -k cls_ -k fn_ -k fv_` after the checkers land shows any that differ.
* Not covered by a reject file because the message is not known yet: a class-body assignment (`count = 0` in a class), a bound method used as a value (`f = p.total`),
  a method without a receiver parameter.

## Contract points that look wrong or untestable (reported to the lead)

* An instance field that holds a function and is called as `self.fn(x)` (`dyn_fv_field_holds_function`): CPython does not bind it. The runtime lookup order in the
  task text (method slot, per-instance function, AttributeError) does not mention a plain field holding a function; the test shows whether `rt_val_call_method` handles it.
* Calling a constructor or function with the wrong argument count through a statically known name may be a compile error (milestone 1 for functions): the run-time TypeError
  versions are in `err_dyn_cls_ctor_*` and `err_dyn_fv_*`; the static versions are the reject files `fn_call_too_few`, `fn_call_too_many`.
* `type(f).__name__` of a function is `function`; `dyn_fv_type_name` tests it for a `def` and a lambda held in a list (Value).
* P2 test `dyn_fn_dead_branch` relies on `isinstance(x, str)` folding for the specialised copy; `dyn_fn_in_loop` contains an ill-typed expression in dead code (`sq(s) if False else s`).

# Round 3 (items 6 and 7: tagged values; run-time changes of classes and names)

No milestone-1 or earlier-round test was edited, moved or deleted in round 3. Every new file is added; nothing was weakened.

# Round 4 (sys.argv: `import sys` accepted with only the argv[0]-free forms of `sys.argv`)

## Edited existing test

* `tests/reject/typ_import_sys.py` (program text unchanged: `import sys` then `print(sys.argv)`): its first line was `# expect-error: import` because round 2 rejected every `import sys`. `import sys` is now accepted, and the program is still rejected, now for the bare `print(sys.argv)` (argv[0] is the script path in CPython but the executable path in the binary). The header is now `# expect-error: 'sys.argv' cannot be used as a value`, a longer and more specific substring, so the test is not weakened.

## Harness change (tests/run_tests.py)

* New optional convention: a `# args: a b 'c d'` line in the leading block of comment lines of a run / dynamic / gap program gives arguments (shlex syntax) that are passed to both `python3 file.py ...` and the binary (`read_args`). The self-check passes them to python3 too. Programs without the line run with no arguments exactly as before.

## New tests

* tests/run: `sys_argc_plain`, `sys_args_empty_slice`, `sys_args_values`, `sys_args_numbers`, `sys_args_slices_steps`, `sys_args_unicode`, `sys_args_empty_strings`, `sys_args_index`, `err_sys_args_index_error`, `sys_args_in_function`, `sys_args_comprehension` (all pass `mypy --strict`).
* tests/dynamic: `dyn_sys_args_branch`, `dyn_sys_args_mixed`, `dyn_sys_args_none`.
* tests/reject: 35 programs named `sys_*` (other sys attributes, `from sys import`, `import sys as`, `import sys, os`, `import os`, bare `sys.argv` uses, argv[0], negative/variable index, slices from 0 / negative / variable / without a lower bound, negative and variable steps, `sys = 1`, defining or passing a name `sys`, assigning `sys.argv` / `sys.path`, item assignment and del, use before import, import inside a function, sys without import).

## New tests of round 3 (tests worker)

Prefixes: `val_` / `dyn_val_` / `err_val_` / `err_dyn_val_` for item 6, `mut_` / `dyn_mut_` / `err_mut_` / `err_dyn_mut_` for item 7.

| group | item 6 (values) | item 7 (run-time changes) |
|---|---|---|
| `tests/run` (mypy --strict clean) | 14 `val_*` + 4 `err_val_*` | 13 `mut_*` + 6 `err_mut_*` |
| `tests/dynamic` | 21 `dyn_val_*` + 15 `err_dyn_val_*` | 18 `dyn_mut_*` + 8 `err_dyn_mut_*` |
| `tests/reject` | 16 `val_*` | 25 `mut_*` |

`tests/run` item-7 programs use `setattr`/`getattr`/`hasattr`/`delattr` with computed or constant names on instances, `del o.attr` and
`globals()[name]`, because mypy --strict accepts those; `Dog.speak = f`, `a.show = lambda: ...` and `Config.debug = True` are rejected by mypy, so those programs live in `tests/dynamic`.

## Substrings (all read from the real messages of ./canopy at revision cd)

`inheritance is not supported`, `metaclass=`, `dunder attributes are not supported`, `deleting a class attribute is not supported`, `setattr() of an attribute of a value of type str/list is not supported`,
`globals() is only supported as globals()[name]`, `deleting a global through it is not supported`, `the builtin 'vars'/'locals'/'dir'/'sorted'/'round'/'divmod'`, `eval/exec/compile is banned`,
`type() is only supported as type(x).__name__`, `methods cannot be used as values`, `cannot be a class` (delattr / hasattr on a class), `special method '__getattr__' is not supported`,
`attributes of functions are not supported`, `hasattr() takes exactly 2`, `'__import__' is not supported`, `unsupported type annotation` (`int | str`, `object`), `only Union and Optional can be imported`,
`int() is only supported for int, float, bool and str literals`, `abs() is only supported for int, float and bool`, `set displays are not supported`, `unsupported method 'bit_length'/'count'/'sort'`,
`tuple unpacking is not supported`, `needs a provably non-negative exponent`.

## Decisions while writing

* A test program was changed (not weakened) when canopy rejected an unrelated construct that the test did not mean to cover: `v is t` between instances (`'is' ... only supported with None`), a static `'a' == 1`
  (milestone-1 compile error for unrelated static types), `print(*xs)`; a loop variable read by a lambda before it is definitely assigned (`dyn_mut_globals_func_table` now assigns `name = ''` first).
* `hasattr`/`getattr`/`delattr` with a class as first argument is a compile error, so class-level attributes are read only as `Config.debug`.
* `tests/run` files need a descriptive first-line comment (self-check); each new `tests/run` file has one.

## Known compiler failures found by these tests when they were written (all fixed at the head: the five tests below pass)

Added by the lead after round 3 (new files only, nothing edited or deleted): `tests/reject/val_attr_real_of_value.py`,
`val_hasattr_real_of_int.py`, `val_getattr_default_builtin_attr.py` and `val_bit_length_with_class.py`. They cover builtin attribute names
(`real`, `bit_length`) read through a value of unknown type, which differed from CPython before the checker rejected them.
A reject test for `str % x` through a widened variable was added and removed again in the same session (the rule it tested broke legitimate `Value % int`;
the case is listed as a known gap in `docs/DESIGN.md` M2.12).

The failures as found:

* `run/mut_globals_read.py`, `run/mut_globals_read_used.py`, `run/err_mut_globals_key.py`: `globals()['alpha']` on a module name that is never assigned through `globals()` raises `KeyError: 'alpha'` (CPython: 1).
* `dynamic/dyn_mut_class_attr_new.py`: a deleted instance attribute does not let the class attribute show through: `Config.level = 3; c = Config(); c.level = 99; del c.level; print(c.level)` raises AttributeError (CPython: 3).

# Round 4 (printf-style `str % args`)

## Edited existing tests

None. No existing test expected `str % x` to be rejected or to fail with `NotImplementedError` (searched `tests/` for the removed texts `str formatting with % is not supported` and `str % formatting is not supported`; only `docs/STATUS.md` named the gap), so nothing was edited, moved or deleted, and nothing was weakened.

## New tests (all compare stdout and exit code with `python3`)

* `tests/run` (mypy --strict clean): `fmt_basic`, `fmt_widths_flags`, `fmt_floats`, `fmt_unicode`, `fmt_mapping`, `fmt_star`, `fmt_arg_kinds`, `fmt_aug_assign`, `fmt_in_expressions`, and the error exits
  `err_fmt_not_all_converted`, `err_fmt_not_enough`, `err_fmt_not_enough_star`, `err_fmt_d_str`, `err_fmt_x_float`, `err_fmt_f_none`, `err_fmt_c_float`, `err_fmt_c_two_chars`, `err_fmt_c_range`,
  `err_fmt_unsupported_char`, `err_fmt_incomplete`, `err_fmt_incomplete_width`, `err_fmt_star_float`, `err_fmt_key_error`, `err_fmt_mapping_required`, `err_fmt_mapping_mixed`, `err_fmt_incomplete_key`,
  `err_fmt_d_nan`, `err_fmt_aug_assign`. mypy --strict checks `%` against a literal format string, so every failing format of an `err_fmt_*` program is read from a `str` variable (mypy cannot see through it).
* `tests/dynamic`: `dyn_fmt_widened_variable` (`x = 5; x = 'a%d'; print(x % 3)`), `dyn_fmt_value_arguments`, `dyn_fmt_numbers_keep_modulo`, `dyn_fmt_every_tag_as_argument`, `dyn_fmt_in_function`,
  and the error exits `err_dyn_fmt_value_d_str`, `err_dyn_fmt_value_not_all`, `err_dyn_fmt_value_key_error`, `err_dyn_fmt_int_mod_str`.
* `tests/runtime_errors/fmt_d_overflow.py`: `%d` of a float beyond 64 bits. CPython prints the big integer, canopy raises the 64-bit OverflowError (the decided rule), so the expected output is written as a header.
* `tests/reject`: none added. No `%` form is rejected any more; the remaining compile errors of a `str % x` program come from the operand (`'%s' % len`, `'%s' % type(5)`, a class used as a value), not from `%`.

## Known gaps

* Error texts follow CPython 3.12 and 3.13 (`unsupported format character 'y' (0x79) at index 1`, `incomplete format`, `%d format: a real number is required, not str`, `* wants int`, `%c requires int or char`; 3.14 rewords only the last one). CPython 3.15 (the installed `python3`)
  rewords many of them (`stray % at position 0`, `format argument 2: %d requires a real number, not str`, `not enough arguments for format string (got 1)`) and raises ValueError instead of TypeError for a few mapping-key mix-ups; only stderr and the class of an uncaught error differ, never stdout or the exit code.
* Integers are 64 bit: `%d`/`%x` of a float beyond +-2**63 is `OverflowError: integer result does not fit in 64 bits`, where CPython prints the big integer.

# Round 5 (audit group A: value operators `**`, dict views, int()/float() of str)

## Edited existing tests

* `tests/dynamic/dyn_value_arith.py`: `nums[3] ** nums[3]` became `abs(three) ** nums[3]` (new line `three = 3`; the result 27 and the rest of the output are unchanged). `Value ** Value` is now rejected at compile time unless the base is provably >= 0 or the exponent cannot be a non-whole float (see below), because a negative base with a fractional float exponent is a complex number in CPython. The program still covers a dynamic `int ** Value`.

## New tests

* `**` (`runtime/rt_val.inc` complex result): reject `tests/reject/val_pow_complex_*` (value_value, fractional_literal, dict_values, aug_assign, computed_exponent, negative_literal_base, int_value_pair); `tests/dynamic/dyn_pow_value_operands.py` (every accepted form, compared with python3) and `err_dyn_pow_zero_negative.py`.
* dict views (`rt_val_or` set operations): reject `tests/reject/val_view_*` (or, and, sub, xor, or_variable, or_list_operand, ordering_compare, in_list, in_dict_value, passed_to_function, returned, ternary, or_operand, value_receiver, aug_assign, added, subscripted, variable_mixed, annotated_variable); `tests/dynamic/dyn_dict_view_consumers.py` (every accepted position) and `err_dyn_dict_view_mutation.py`.
* int()/float() of a str (`rt_val_to_int/float` non-ASCII abort): reject `tests/reject/val_int_str_*`, `val_float_str_*`, `val_int_value_in_function`, `val_float_value_in_lambda`, `val_abs_value_in_function`; `tests/dynamic/dyn_int_float_ascii_literals.py`, `err_dyn_int_literal_empty`, `err_dyn_int_literal_float_text`, `err_dyn_float_literal_invalid`.

## Known gaps

* `getattr(d, name)()` with a name that is `keys`, `values` or `items` (constant or computed) on a dict held in a Value returns a view as a plain Value, so `a = m(); b = m(); a | b` still reaches the `set operations on dict views are not supported` abort. Closing it needs a decision on computed attribute names with Value receivers (audit group B).

# Round 5 (audit group B: methods and attributes of builtin values through Value receivers)

## Edited existing tests

None. No existing test was edited, moved, weakened or deleted: the names that were rejected before stay rejected unless a class of the program also uses them (`val_bit_length`, `val_method_on_value`, `val_attr_real_of_value`, `val_getattr_default_builtin_attr`, `val_hasattr_real_of_int`, `cont_*_method_*` still pass unchanged).

## New tests

* `tests/dynamic/dyn_bm_str_methods.py` (about 130 str calls on 13 strings: ASCII, accented, CJK space, line-break characters, empty), `dyn_bm_list_dict_methods.py` (list, tuple, dict, int, float methods and attributes, sorts of 100 to 300 elements), `dyn_bm_sort_nan.py` (list.sort with NaN, lists shorter than 64), `dyn_bm_getattr_builtin_names.py` (`real`/`imag`/`numerator`/`denominator`/`count`/`join`/`get`/`bit_length` through getattr, hasattr, computed names and bound methods; hasattr of 11 dunders on 8 builtin types): all compared with python3, every receiver is a Value and every name is also used by a class of the program.
* error exits: `tests/dynamic/err_dyn_bm_sort_mixed.py`, `err_dyn_bm_list_pop_empty.py`, `err_dyn_bm_str_index_missing.py`, `err_dyn_bm_int_attr_called.py`, `err_dyn_bm_dict_pop_missing.py`.
* reject: `tests/reject/bm_user_method_isalpha_call.py`, `bm_user_method_title_call.py`, `bm_user_attr_hex_load.py`, `bm_user_attr_format_call.py`, `bm_getattr_const_isdigit.py`, `bm_hasattr_const_mapping.py`, `bm_view_isdisjoint_call.py`, `bm_float_fromhex_call.py`, `bm_no_user_name_count_call.py`.

## Known gaps

* `list.sort()` of a list of 64 or more elements that contains NaN can order differently from CPython (galloping merges are not reproduced; runs, binary insertion and every total order are).
* `float.as_integer_ratio()` beyond 64 bits (`1e-30`, `1e300`) is the decided OverflowError.
* getattr with a computed name that is a CPython attribute without an implementation (`str.isalpha`, `str.title`, `float.hex`, any dunder) on a Value that holds a builtin is still the NotImplementedError abort: it cannot be rejected without rejecting computed names on instances held in Values (see the question in the report).

# Round 5 (audit group E: recursion depth, C stack, nesting limits, other fallbacks)

## Edited existing tests

None. No existing test was edited, moved, weakened, skipped or deleted.

## New tests

* `tests/run/err_rec_big_frame.py` (a function with 220 locals recurses past 1000 levels: RecursionError, not a C stack overflow), `err_rec_genexp.py` (a generator expression costs a frame, as in CPython), `err_rec_ctor_chain.py` (a constructor call that runs `__init__` costs an extra frame), `assert_false_ends_function.py` and `err_assert_false_ends_function.py` (`assert False` / `assert 0` ends a typed function, no "missing return").
* `tests/dynamic/dyn_deep_nesting.py` and `err_dyn_deep_nesting_overflow.py`: nested lists compare, print and hash to depths of a few thousand like CPython; beyond the nesting limit the program stops with RecursionError instead of crashing.
* `tests/dynamic/dyn_not_chain_deep.py`: a chain of 1200 `not` operators (the parser accepts 1500) compiles; the emitter folds the chain, before this the generated C crashed clang. It is a dynamic test because mypy --strict recurses once per `not`.

## Known gaps

* The parser nesting limit was 1500 in round 5 and is 8000 since round 6 (`P_MAX_NESTING`); CPython compiles `+` chains of about 61000 terms. Such programs are rejected at compile time with a clear message, not miscompiled.
* The container nesting limit is `RT_NEST_LIMIT` 50000; CPython reaches about 65000 levels (C stack based), so programs between the two limits raise RecursionError where CPython still runs.

## Round 6: the nesting limit (STATUS.md M2.15)

No existing test was edited, moved, weakened or deleted. New tests are generated by `tests/run_tests.py` (`write_inline_chains`, `chain_reject_programs`), because the programs have thousands of operators:

* group `dynamic` (compared with `python3`): `chain_arith`, `chain_bits`, `chain_logic`, `chain_compare`, `chain_value`, `chain_trailers`, `chain_ternary`, `chain_module_level`, `chain_edge`, `chain_edge_return`.
* group `runtime` (expected output by hand): `chain_unary_ternary` (unary and conditional chains that CPython cannot parse).
* group `reject`: 13 programs `nest_over_*`, 7998 to 8000 operators and 4000 method calls, each expecting "nested too deeply".
