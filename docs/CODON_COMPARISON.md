# Codon vs CPython on canopy's test programs

This file records what was run and what was seen. It draws no conclusion about canopy.

## Setup

- Codon: **0.20.8** (`~/.codon/bin/codon --version` prints `0.20.8`), release `codon-darwin-arm64.tar.gz` from github.com/exaloop/codon, the build the official installer fetches (`releases/latest`).
- CPython: `python3` 3.15.3 (`/opt/homebrew/bin/python3`).
- Machine: macOS, Apple Silicon (`Darwin arm64`).
- Codon was built per program with `codon build -release -o <exe> <file.py>`, then `<exe>` was run. A non-zero exit from `codon build` is recorded as **rejected**; a program that builds and then fails at run time is **accepted** and judged on output and exit code. Stdin is `/dev/null` for both, as in `tests/run_tests.py`.
- **matched** = stdout is byte-identical to `python3 file.py` and the exit codes are equal. Anything else that was accepted is **mismatched**.
- Exit code `-6` below is what Python's `subprocess` reports for a process killed by SIGABRT; `-11` is SIGSEGV.

### How Codon was installed

1. Downloaded `https://exaloop.io/install.sh` to a scratch directory and read it (65 lines: it fetches the release tarball into `~/.codon` and offers to edit a shell profile).
2. Ran it with `echo n |` so no profile is edited. The download failed: `curl: (35) Recv failure: Connection reset by peer`, nothing installed.
3. Checked the redirect: `releases/latest/download/codon-darwin-arm64.tar.gz` resolves to `v0.20.8`.
4. Downloaded the same tarball with `curl -fL --retry 4 --retry-all-errors` (48,128,938 bytes, succeeded on the first try), then extracted it exactly as the installer does: `tar xzf codon-darwin-arm64.tar.gz -C ~/.codon --strip-components=1`.

So the install script itself did not complete; its steps were repeated by hand. No shell profile was changed, so `codon` is **not on PATH**; use `~/.codon/bin/codon`.

## Revisions and file counts

| Group | Files run | Repository revision of the run |
|---|---|---|
| `tests/run/` first run | 197 | revision-0000000000000051 |
| `tests/run/` second run (7 files added after the first run) | 7 | head at revision-0000000000000065 |
| `tests/runtime_errors/` | 37 | between revision 51 and 65 (count was 37 then and at revision 65) |
| `tests/codon_gap/` | 20 | revision-0000000000000065 |

`tests/run/` holds 204 files at revision 65. The 197 were not re-run if they changed after the first run. The suite is still growing, so these numbers are a snapshot.

## Totals

| Group | Files | Accepted | Rejected | Matched | Mismatched |
|---|---|---|---|---|---|
| `tests/run/` (197 + 7) | 204 | 168 | 36 | 109 | 59 |
| `tests/codon_gap/` | 20 | 7 | 13 | 6 | 1 |
| `tests/runtime_errors/` | 37 | 35 | 2 | not scored (these differ from CPython by design) | not scored |

Of the 36 rejected in `tests/run/`, 33 are compile errors with a message and 3 are Codon compiler crashes (`is_chain`: SIGSEGV; `logic_not` and `fslot_convert`: SIGABRT).

Of the 59 mismatched in `tests/run/`:

- 23 print the same stdout but Codon exits with SIGABRT where CPython exits 1 (22 programs) or Codon aborts part-way through (1: `conv_str_whitespace_sign`, stdout stops at line 5).
- 20 run to completion with exit 0 where CPython raises an error and exits 1 (the 16 `err_*`/`errx_*` programs in the first run and 4 in the second).
- 15 exit 0 on both with different stdout.
- 1 (`range_limits`): Codon's binary did not hang. Its counter wrapped past the 64-bit limit and it printed without end, so the first harness (no output limit) killed it at the 60 s timeout. The current harness stops it with an output limit (8.8 MB in 0.13 s). Counted as a mismatch.

## `tests/run/` results

### Rejected by Codon (36)

CPython's results for these are not tabulated here. First error line, with the path removed.

| Program | Codon's first error |
|---|---|
| arith_basic | 17 (57-62): error: 'Int[N.0]' object has no attribute '__suffix_x_ff__' |
| arith_truediv | 15 (7-19): error: 'bool' does not match expected type 'int' |
| arith_unary | 17 (7-12): error: '1' object has no attribute '__neg__' |
| bit_augmented | 57 (1-10): error: unsupported operand type(s) for &: 'int' and '1' |
| bit_bool | 3 (7-15): error: unsupported operand type(s) for \|: '1' and '2' |
| bool_arith | 4 (20-25): error: '1' object has no attribute '__neg__' |
| bslot_arith | 2 (1-14): error: 'int' does not match expected type 'bool' |
| bslot_arith_float | 2 (1-16): error: 'float' does not match expected type 'bool' |
| bslot_basic | 2 (1-14): error: 'int' does not match expected type 'bool' |
| bslot_bitwise | 2 (1-14): error: 'int' does not match expected type 'bool' |
| bslot_compare | 2 (1-14): error: 'int' does not match expected type 'bool' |
| bslot_convert | 2 (1-14): error: 'int' does not match expected type 'bool' |
| bslot_logic | 7 (1-14): error: 'int' does not match expected type 'bool' |
| bslot_minmax | 21 (1-14): error: 'int' does not match expected type 'bool' |
| bslot_params | 62 (7-22): error: 'bool' does not match expected type 'int' |
| bslot_pow_neg | 2 (1-16): error: 'float' does not match expected type 'bool' |
| bslot_tagchange | 17 (1-14): error: 'int' does not match expected type 'bool' |
| bslot_ternary | 16 (1-26): error: 'int' does not match expected type 'bool' |
| bslot_ternary_float | 12 (1-30): error: 'float' does not match expected type 'bool' |
| err_bslot_floordiv_zero | 6 (1-15): error: 'int' does not match expected type 'bool' |
| err_bslot_mod_zero | 6 (1-15): error: 'int' does not match expected type 'bool' |
| err_bslot_pow_neg_zero | 7 (7-16): error: 'bool' does not match expected type 'float' |
| err_bslot_truediv_zero | 6 (1-17): error: 'float' does not match expected type 'bool' |
| err_pow_const_base_zero_neg_slot | 7 (7-16): error: 'bool' does not match expected type 'float' |
| floordiv_int | 13 (7-18): error: 'bool' does not match expected type 'int' |
| fslot_convert | compiler crash (SIGABRT): `Assert failed: cannot find '%_tup_461.0'`, translate.cpp:231 |
| fslot_mutate | 10 (1-7): error: 'float' does not match expected type 'int' |
| func_basic | 35 (7-22): error: 'bool' does not match expected type 'int' |
| is_chain | compiler crash (SIGSEGV), no message |
| logic_not | compiler crash (SIGABRT): LLVM `Call parameter type does not match function signature` |
| logic_truthiness | 39 (1-15): error: 'bool' does not match expected type 'int' |
| mod_int | 14 (7-18): error: 'bool' does not match expected type 'int' |
| none_is_x | 11 (1-14): error: 'int' does not match expected type 'bool' |
| pow_const_base_float_slot | 22 (7-16): error: 'bool' does not match expected type 'float' |
| pow_int | 24 (7-15): error: 'bool' does not match expected type 'int' |
| shl_bool | 2 (7-16): error: unsupported operand type(s) for <<: '1' and '3' |

### Accepted but mismatched (59)

`py/codon` are the exit codes. The last column is the first stdout line that differs.

| Program | py/codon | First difference (CPython vs Codon) |
|---|---|---|
| bit_shr | 0/0 | line 1: `5 2 1 0 0 0 0 0` vs `5 2 1 0 0 0 5 0` |
| bounds_divmod | 0/0 | line 3: `0 0 0 0 1 -2` vs `1 0 0 0 1 -2` |
| cmp_int_float | 0/0 | line 1: `False True` vs `True True` |
| conv_str_whitespace_sign | 0/-6 | line 5: CPython `10.5 10.55 10000000000.0 1.0 1000000.0`, Codon printed nothing and aborted (builtin.codon:676) |
| err_after_loop | 1/-6 | stdout identical; Codon aborts |
| err_assert_fail | 1/-6 | stdout identical; Codon aborts |
| err_assert_message | 1/-6 | stdout identical; Codon aborts |
| err_float_floordiv_zero | 1/-6 | stdout identical; Codon aborts |
| err_float_mod_zero | 1/-6 | stdout identical; Codon aborts |
| err_float_pow_overflow_const_base | 1/0 | line 4: CPython nothing, Codon `inf` |
| err_float_pow_overflow_float_exp | 1/0 | line 4: CPython nothing, Codon `inf` |
| err_float_pow_overflow_huge | 1/0 | line 5: CPython nothing, Codon `inf` |
| err_float_pow_overflow_int_exp | 1/0 | line 4: CPython nothing, Codon `inf` |
| err_float_pow_zero_huge_neg | 1/0 | line 5: CPython nothing, Codon `inf` |
| err_float_pow_zero_negative | 1/0 | line 4: CPython nothing, Codon `inf` |
| err_float_pow_negzero_base_neg | 1/0 | line 3: CPython nothing, Codon `-inf` |
| err_float_pow_paren_huge_neg | 1/0 | line 3: CPython nothing, Codon `inf` |
| err_float_pow_paren_neg_zero | 1/0 | line 3: CPython nothing, Codon `inf` |
| err_float_pow_paren_zero_neg | 1/0 | line 3: CPython nothing, Codon `inf` |
| err_int_inf | 1/0 | CPython prints a 300+ digit integer, `inf`, then raises OverflowError (exit 1). Codon exits 0 and prints only two lines, `inf` and `not reached`; the other two `print` calls produced no line |
| err_int_nan | 1/0 | line 3: CPython nothing, Codon `5` |
| err_parse_float_dots | 1/-6 | stdout identical; Codon aborts (builtin.codon:676) |
| err_parse_float_empty | 1/-6 | stdout identical; Codon aborts (builtin.codon:676) |
| err_parse_float_exponent | 1/-6 | stdout identical; Codon aborts (builtin.codon:676) |
| err_parse_float_word | 1/-6 | stdout identical; Codon aborts (builtin.codon:676) |
| err_parse_int_abc | 1/-6 | stdout identical; Codon aborts (builtin.codon:571) |
| err_parse_int_empty | 1/-6 | stdout identical; Codon aborts (builtin.codon:571) |
| err_parse_int_inner_space | 1/-6 | stdout identical; Codon aborts (builtin.codon:571) |
| err_parse_int_point | 1/-6 | stdout identical; Codon aborts (builtin.codon:571) |
| err_parse_int_prefix | 1/-6 | stdout identical; Codon aborts (builtin.codon:571) |
| err_parse_int_underscore | 1/-6 | stdout identical; Codon aborts (builtin.codon:571) |
| err_range_zero_step | 1/-6 | stdout identical; Codon aborts (range.codon:22) |
| err_shift_negative | 1/0 | line 5: CPython nothing, Codon `1` |
| err_shift_negative_zero | 1/0 | line 4: CPython nothing, Codon `0` |
| err_shr_negative | 1/0 | line 3: CPython `0`, Codon `1` |
| err_shr_negative_zero | 1/0 | line 3: CPython nothing, Codon `0` |
| err_zero_div_int | 1/-6 | stdout identical; Codon aborts (int.codon:159) |
| err_zero_mod | 1/-6 | stdout identical; Codon aborts (int.codon:184) |
| err_zero_truediv | 1/-6 | stdout identical; Codon aborts (float.codon:116) |
| err_zero_truediv_float | 1/-6 | stdout identical; Codon aborts (float.codon:116) |
| errstr_assert_after_output | 1/-6 | stdout identical; Codon aborts |
| errstr_assert_in_loop | 1/-6 | stdout identical; Codon aborts |
| errx_float_pow_overflow | 1/0 | line 4: CPython nothing, Codon `inf` |
| errx_float_zero_neg_pow | 1/0 | line 4: CPython nothing, Codon `inf` |
| errx_int_of_inf | 1/0 | line 3: CPython nothing, Codon `9223372036854775807` |
| errx_int_of_nan | 1/0 | line 2: CPython nothing, Codon `0` |
| fslot_arith | 0/0 | line 1: `11 9 30` vs `11.0 9.0 30.0` |
| fslot_basic | 0/0 | line 1: `1` vs `1.0` |
| fslot_branches | 0/0 | line 4: `0 0 1 0 0.0` vs `0 0.0 1.0 0.0 0.0` |
| fslot_compare | 0/0 | line 3: `False True True True False False` vs `True False False True False True` |
| fslot_logic | 0/0 | line 1: `2.5 2.5 3` vs `2.5 2.5 3.0` |
| fslot_params | 0/0 | line 1: `2` vs `2.0` |
| fslot_ternary | 0/0 | line 1: `0 0 1` vs `0 0.0 1.0` |
| in_chain | 0/0 | line 18: `eval L` vs `eval M` |
| in_order | 0/0 | line 1: `eval b` vs `eval abc` |
| logic_short_circuit | 0/0 | line 43: `4` vs `True` |
| prog_isqrt_newton | 0/0 | line 12: `2147483648 3037000499` vs `2147483648 -4611686018427387904` |
| range_limits | 0/TIMEOUT | line 5: CPython `9223372036854775806`, Codon printed `-9223372036854775808` and then kept printing without end (counter wrapped); the first harness killed it at 60 s, the current harness stops it with an output limit (8.8 MB in 0.13 s) |
| shl_augmented | 0/0 | line 10: `36 1237940039285380274899124224` vs `36 0` |

### Programs Codon handles (accepted and matched, 109)

arith_mixed_float, assign_aug_float, assign_aug_int, assign_branches, assign_chained, assign_types_infer, bit_and_or_xor, bit_invert, bit_precedence, bit_programs, bool_compare, bounds_float_limits, bounds_int_limits, bounds_int_min_literal, cmp_basic, cmp_chained, cmp_int_float_nan, cmp_str_vs_logic, conv_bool, conv_float, conv_from_str, conv_int, conv_str, conv_str_float_special, ctrl_calls_between, ctrl_cond_expr, ctrl_early_return, ctrl_if_chain, ctrl_nested_loops, ctrl_pass_none, ctrl_recursion_deep, ctrl_while, float_basic, float_floordiv_mod, float_math_series, float_signed_zero_divmod, floordiv_mod_identity, fprint_digits, fprint_edge, fprint_inf_nan, fprint_str_agree, func_arg_eval_order, func_module_vars, func_none_return, func_recursion, in_basic, in_control, in_functions, in_nul, in_unicode, is_none, logic_and_or_values, logic_chains, logic_cond_side_effects, logic_conditions, pow_float, pow_float_const_base, pow_float_const_exponent, pow_float_huge_exponent, pow_float_negative_base, pow_float_negzero_base, pow_float_paren_exponent, pow_float_paren_huge, pow_float_paren_literal, pow_int_float, print_basic, print_bool_none, print_in_functions, print_numbers, print_sep_end, prog_ackermann, prog_collatz, prog_digits, prog_fib, prog_fizzbuzz, prog_gcd_lcm, prog_hanoi_count, prog_integrate, prog_mandel_ascii, prog_modpow, prog_perfect, prog_pi_series, prog_primes_sieve, prog_string_build, range_basic, range_bounds_once, range_empty, range_negative, range_reassign_var, range_var_after, shl_basic, shl_precedence, shl_variable, str_aug_assign, str_build_loop, str_compare, str_concat, str_conv, str_escapes, str_len, str_long_repeat, str_nul, str_repeat, str_unicode, unicode_concat, unicode_escape_values, unicode_len, unicode_ordering, unicode_roundtrip

### Programs Codon does not handle (95)

The 36 rejected and the 59 mismatched programs in the two tables above.

## `tests/runtime_errors/` (Codon's behaviour, not scored)

These programs are written for canopy's OverflowError, which CPython does not raise (it prints big ints, exit 0). CPython exit code is 0 for all 37. Codon: 2 rejected, 35 accepted; of the accepted, 31 exit 0, 4 abort with SIGABRT (-6).

| Program | Codon | Codon exit | First line where Codon's stdout differs from CPython's |
|---|---|---|---|
| overflow_abs | accepted | 0 | line 2: `-9223372036854775808` (CPython `9223372036854775808`) |
| overflow_add | accepted | 0 | line 3: `-9223372036854775808` (CPython `9223372036854775808`) |
| overflow_add_negative | accepted | 0 | line 2: `9223372036854775807` (CPython `-9223372036854775809`) |
| overflow_augmented | accepted | 0 | none: same text as CPython |
| overflow_bslot_shl | rejected | - | 5 (1-14): error: 'int' does not match expected type 'bool' |
| overflow_factorial | accepted | 0 | line 2: `21 -4249290049419214848` (CPython `21 51090942171709440000`) |
| overflow_fibonacci | accepted | 0 | none: same text as CPython |
| overflow_float_slot_int | accepted | 0 | line 1: `9.223372036854776e+18` (CPython `9223372036854775806`) |
| overflow_floordiv_int_min | accepted | 0 | line 2: `-9223372036854775808` (CPython `9223372036854775808`) |
| overflow_int_of_float | accepted | 0 | line 3: `1` (CPython `1000000000000000019884624838656`) |
| overflow_int_of_float_2_63 | accepted | 0 | line 2: `9223372036854774784` (CPython `9223372036854775808`) |
| overflow_int_of_float_computed | accepted | 0 | line 3: `1` (CPython `999999999999999983222784`) |
| overflow_int_of_float_negative | accepted | 0 | line 2: `-9223372036854775808` (CPython `-1000000000000000019884624838656`) |
| overflow_int_str | accepted | -6 | aborts at line 4 (CPython `99999999999999999999`); builtin.codon:617 |
| overflow_int_str_boundary | accepted | -6 | aborts at line 2 (CPython `9223372036854775808`); builtin.codon:617 |
| overflow_int_str_long_digits | accepted | -6 | aborts at line 2 (CPython `1000000000000000000000`); builtin.codon:617 |
| overflow_int_str_negative | accepted | -6 | aborts at line 3 (CPython `-9223372036854775809`); builtin.codon:617 |
| overflow_mul | accepted | 0 | line 2: `0` (CPython `18446744073709551616`) |
| overflow_mul_int_min_by_minus_one | accepted | 0 | line 2: `-9223372036854775808` (CPython `9223372036854775808`) |
| overflow_mul_large_negative | accepted | 0 | line 1: `9223372036709301616` (CPython `-9223372037000250000`) |
| overflow_neg | accepted | 0 | line 2: `-9223372036854775808` (CPython `9223372036854775808`) |
| overflow_pow | accepted | 0 | line 3: `-9223372036854775808` (CPython `9223372036854775808`) |
| overflow_pow_constant | accepted | 0 | line 2: `-8446744073709551616` (CPython `10000000000000000000`) |
| overflow_pow_constant_negative | accepted | 0 | line 2: `0` (CPython `18446744073709551616`) |
| overflow_pow_float_slot_exponent | rejected | - | 10 (7-16): error: 'bool' does not match expected type 'float' |
| overflow_pow_odd_base | accepted | 0 | line 3: `-6289078614652622815` (CPython `12157665459056928801`) |
| overflow_shl_augmented | accepted | 0 | none: same text as CPython |
| overflow_shl_boundary | accepted | 0 | line 3: `-9223372036854775808` (CPython `9223372036854775808`) |
| overflow_shl_constant | accepted | 0 | line 2: `-9223372036854775808` (CPython `9223372036854775808`) |
| overflow_shl_constant_assign | accepted | 0 | line 2: `-4611686018427387904` (CPython `13835058055282163712`) |
| overflow_shl_constant_negative | accepted | 0 | line 2: `-1` (CPython `-18446744073709551616`) |
| overflow_shl_large_count | accepted | 0 | line 1: Codon printed only `after`; CPython printed `0`, `0`, `1267650600228229401496703205376`, `after` |
| overflow_shl_minus_one_64 | accepted | 0 | line 2: `-9223372036854775808` (CPython `-18446744073709551616`) |
| overflow_shl_one_63 | accepted | 0 | line 2: `-9223372036854775808` (CPython `9223372036854775808`) |
| overflow_sub | accepted | 0 | line 2: `9223372036854775807` (CPython `-9223372036854775809`) |
| overflow_sub_from_zero | accepted | 0 | line 2: `-9223372036854775808` (CPython `9223372036854775808`) |
| overflow_sum_loop | accepted | 0 | line 3: `-9223372033854775809` (CPython `9223372039854775807`) |

In short, Codon's `int` is a 64-bit integer: the arithmetic results above are consistent with two's-complement wrap-around, `int(float)` out of range gave `1`, `-9223372036854775808` or `9223372036854774784` in the cases seen, and `int(str)` out of range aborted. No program printed an OverflowError or exited 1.

## `tests/codon_gap/` results

These 20 programs use features canopy plans to support. Every one runs cleanly under `python3` (exit 0). Codon column is the first error line (path removed) or the comparison.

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

Note: `getattr_default.py`, an earlier separate program, was run once before being merged into `setattr_computed.py`. Codon rejected it with `10 (25-26): error: expected static expression`.

## Claim checks

### "Dicts keep insertion order"

`tests/codon_gap/dict_order.py` (accepted, matched CPython byte for byte, exit 0 on both). It covers: 7 string keys; `.values()` and `.items()`; `del` followed by re-insertion of the same key (the key moved to the end); 6 int keys inserted in non-sorted order; printing the dict; and a stress part with 400 pseudo-random int keys, then deleting every third key and re-inserting 20 of them, with `list(d) == order` checked against a separately kept list at each step. Codon printed `334 True`, `222 True`, `242 True`, the same as CPython.

In Codon 0.20.8, in these tests, dicts did keep insertion order. This disagrees with the documented-differences page the brief mentions; I did not re-read that page in this task.

### "Strings are full Unicode"

`tests/codon_gap/unicode_strings.py` (accepted, matched CPython byte for byte). String used: `héllo wörld ✓ 日本語 😀`. Both printed `len` 19; the same indexing (`s[1]`, `s[-1]`, `s[12]`, `s[14]`), slicing (`s[0:5]`, `s[6:11]`, `s[-3:]`), `len('日本語')` = 3, `len('😀')` = 1, `len('é')` = 1, comparison (`'a' < 'é'`, `'é' < '日'` both True), `ord`/`chr` (233, 128512, `é`, `日`), iteration, and `upper()` (`HÉLLO WÖRLD ✓ 日本語 😀`). The existing `tests/run/` programs `in_unicode`, `str_unicode`, `unicode_concat`, `unicode_escape_values`, `unicode_len`, `unicode_ordering` and `unicode_roundtrip` also matched.

In Codon 0.20.8, in these tests, strings behaved as Unicode (code points), not ASCII.

### Other claims

| Claim | What was seen |
|---|---|
| Unannotated parameters accepted, one copy per argument type | `untyped_params`: `add(a, b)` called with int, float, str and list was accepted and matched CPython (`3`, `3.5`, `abcd`, `[1, 2, 3]`). I did not inspect how many copies Codon generates. |
| `Union[...]` types | `union_typing`: `Union[int, str]` parameter with `isinstance`, `Optional[int]` return, and `list[Union[int, str]]` were accepted and matched. |
| Mixed-type lists | Rejected without a `Union` annotation (`list_mixed`, `dict_mixed`, `nested_json_like`). The annotated `list[Union[int, str]]` in `union_typing` was accepted. |
| Functions returning different types on different branches | Rejected (`union_return`, line 6: `'str' does not match expected type 'int'`). |
| A variable holding different types | Accepted and matched when the types change by sequential assignment, at module level and inside a function (`var_two_types`, `var_two_types_in_function`; only the printed type name `List[int]` vs `list` differs). Rejected when the type depends on a branch or loop (`var_types_branch`). |
| No run-time changes to a class's fields or methods | All six class-changing programs were rejected (`method_assign_class`, `method_assign_instance`, `method_replace`, `attr_instance_outside`, `attr_class_outside`, `attr_delete`). |
| Replacing a module-level function | Accepted and matched when done with a second `def` or `name = other_function` (`func_replace_module`); rejected through `globals()` (`func_replace_globals`). |
| `setattr`/`getattr` with a computed name | Rejected, `expected static expression`. |

## Commands used

All commands ran in a copy of the repository; Codon output was written under `/tmp`.

```sh
# install
curl -fsSL https://exaloop.io/install.sh -o /tmp/codon_dl_script/install.sh   # read it, then:
echo n | /bin/bash /tmp/codon_dl_script/install.sh                            # failed: connection reset
curl -fL --retry 4 --retry-all-errors -sS -o /tmp/codon_dl_tar/codon-darwin-arm64.tar.gz \
  https://github.com/exaloop/codon/releases/latest/download/codon-darwin-arm64.tar.gz
mkdir -p ~/.codon && tar xzf /tmp/codon_dl_tar/codon-darwin-arm64.tar.gz -C ~/.codon --strip-components=1
~/.codon/bin/codon --version                                                  # 0.20.8

# comparisons (harness below, run from the repository root)
python3 _cmp_harness.py tests/run            /tmp/codon_results/run.json
python3 _cmp_harness.py tests/codon_gap      /tmp/codon_results/gap.json
python3 _cmp_harness.py tests/runtime_errors /tmp/codon_results/rterr.json
# the 7 tests/run files added after the first run were copied to /tmp/codon_new_run and run the same way
```

Per program, the harness runs `python3 FILE`, then `~/.codon/bin/codon build -release -o EXE FILE`, then `EXE`, with stdin from `/dev/null`, 4 programs in parallel. It was kept outside the repository as `_cmp_harness.py`.

**Which version produced the tables.** All the tables and counts above come from the first version of the harness. It captured output with `subprocess.run(capture_output=True, timeout=...)`, so it held a program's whole stdout and stderr in memory, and it had a 60 s run limit and a 300 s build limit but no limit on output or memory. The version printed below replaces it. It has not been used to re-run the tables, and no result above was changed.

**Why the first version needed limits.** Codon's `range_limits` binary does not hang. The loop counter wraps around and the program prints without end. I measured it afterwards, with a bounded run:

- Reading its stdout through a pipe in 64 KB chunks, 1,000,013,824 bytes arrived in 2.97 s (about 336 MB/s), and the program had not stopped.
- The old pattern, cut to a 1 s timeout, held 358,662,144 bytes in memory, and the Python process reached a maximum resident size of 858 MB. After `decode().split('\n')`, which the old `diff` helper does, it held 17,079,150 lines and reached 2,452 MB.
- At that rate a 60 s run would capture about 20 GB. I did not run it for 60 s.

The `range_limits` rows above record the run that the first harness ended at 60 s (`TIMEOUT` in its JSON). The program was not hung: it was printing the whole time, and the current harness reports it as an output limit.

**Limits in the current version** (constants at the top of the script):

| Limit | Value | How it is enforced |
|---|---|---|
| Run time | 60 s per program run, 300 s per `codon build` (`CMP_RUN_TIMEOUT` and `CMP_BUILD_TIMEOUT` override them for testing) | Polled every 0.02 s |
| Output | 4 MB of stdout plus stderr per child | Output goes to temp files, and their sizes are polled. Only the first 4 MB are read back. Backstop: `ulimit -f` 32 MB per file |
| Memory | 2 GB summed over the child's process group | Polled with `proc_listpids` (process group) and `proc_pid_rusage` (larger of resident size and physical footprint) from `libproc`, because `ps` is refused inside the sandbox. No `RLIMIT_AS` |
| Process group | Each child starts with `start_new_session=True` | The whole group gets SIGKILL on any limit, and also after a normal exit, so a grandchild cannot survive |

A limit that is hit is its own outcome (`timeout`, `output limit`, `memory limit`). The JSON row keeps `*_limit`, `*_limit_head` (first lines of output), `*_elapsed_s`, `*_peak_mb` and `*_out_bytes`, and the `*_rc` field holds `TIMEOUT`, `OUTPUT_LIMIT` or `MEMORY_LIMIT`. A row where either side hit a limit is never counted as matched. Because the polls are 20 ms apart, a limit can be passed by a little before the kill.

**Checks of the limits** (programs in a scratch folder, not in the repository; `CMP_RUN_TIMEOUT=5` for the first four, default limits for `range_limits`):

| Program | Under | Outcome | After | Output / peak memory |
|---|---|---|---|---|
| `print_forever` (`while True: print('x' * 79)`) | CPython | output limit | 0.03 s | 8.9 MB written |
| `print_forever` | Codon | output limit | 0.06 s | 13.6 MB written |
| `alloc_forever` (appends `'x' * 50000000` forever) | CPython | memory limit | 0.18 s | peak 2355 MB |
| `alloc_forever` | Codon | memory limit | 0.21 s | peak 2187 MB |
| `spin_forever` (starts `sleep 7311`, then spins) | CPython | timeout | 5.03 s | no `sleep 7311` left afterwards |
| `spin_plain` (`x += 1` forever) | CPython / Codon | timeout / timeout | 5.01 s / 5.01 s | no output |
| `tests/run/range_limits` | Codon | output limit | 0.13 s | 8.8 MB written, first lines `9223372036854775805`, `9223372036854775806`, `9223372036854775800` |

`tests/run/range_limits.py` under CPython finished normally in that run.

```python
import ctypes, json, os, re, shutil, signal, struct, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor

# usage: python3 _cmp_harness.py SRCDIR OUT.json [NAME.py ...]
# Each child runs in its own process group. The group is killed on timeout, when stdout+stderr pass
# OUTPUT_CAP, or when the group's memory passes MEMORY_CAP. Output goes to temp files, never to memory.

CODON = os.path.expanduser('~/.codon/bin/codon')
RUN_TIMEOUT = float(os.environ.get('CMP_RUN_TIMEOUT', 60))      # seconds per program run
BUILD_TIMEOUT = float(os.environ.get('CMP_BUILD_TIMEOUT', 300))  # seconds per codon build
OUTPUT_CAP = 4 * 1024 * 1024        # bytes of stdout + stderr per child
MEMORY_CAP = 2 * 1024 ** 3          # bytes, summed over the child's process group
FSIZE_BLOCKS = 65536                # backstop: ulimit -f, 512-byte blocks = 32 MB per file
POLL = 0.02                         # seconds between checks
LIMIT_RC = {'timeout': 'TIMEOUT', 'output limit': 'OUTPUT_LIMIT', 'memory limit': 'MEMORY_LIMIT'}

srcdir, outjson = sys.argv[1], sys.argv[2]
bindir = tempfile.mkdtemp(prefix='codon_bins_')
ansi = re.compile(r'\x1b\[[0-9;]*m')
root = os.getcwd()

_lib = ctypes.CDLL('/usr/lib/libproc.dylib')

def group_pids(pgid):
    buf = (ctypes.c_int * 1024)()
    n = _lib.proc_listpids(2, pgid, buf, ctypes.sizeof(buf))   # PROC_PGRP_ONLY
    return [p for p in buf[:max(n, 0) // 4] if p > 0]

def proc_bytes(pid):
    # larger of resident size and physical footprint (footprint includes compressed pages)
    buf = ctypes.create_string_buffer(512)
    if _lib.proc_pid_rusage(pid, 2, buf) != 0:                   # RUSAGE_INFO_V2
        return 0
    resident, footprint = struct.unpack_from('QQ', buf.raw, 64)
    return max(resident, footprint)

def group_bytes(pgid):
    return sum(proc_bytes(p) for p in group_pids(pgid))

def run_limited(argv, timeout):
    d = tempfile.mkdtemp(prefix='cmp_io_')
    try:
        op, ep = os.path.join(d, 'out'), os.path.join(d, 'err')
        wrapped = ['/bin/sh', '-c', 'ulimit -f %d 2>/dev/null; exec "$@"' % FSIZE_BLOCKS, 'sh'] + argv
        status, peak = 'exit', 0
        with open(op, 'wb') as fo, open(ep, 'wb') as fe:
            p = subprocess.Popen(wrapped, stdin=subprocess.DEVNULL, stdout=fo, stderr=fe,
                                 start_new_session=True)
            t0 = time.monotonic()
            try:
                while True:
                    exited = p.poll() is not None
                    if os.path.getsize(op) + os.path.getsize(ep) > OUTPUT_CAP:
                        status = 'output limit'
                        break
                    if exited:
                        break
                    mem = group_bytes(p.pid)
                    peak = max(peak, mem)
                    if mem > MEMORY_CAP:
                        status = 'memory limit'
                        break
                    if time.monotonic() - t0 > timeout:
                        status = 'timeout'
                        break
                    time.sleep(POLL)
            finally:
                try:
                    os.killpg(p.pid, signal.SIGKILL)   # whole group, also after a normal exit
                except (ProcessLookupError, PermissionError):
                    pass
                p.wait()
        elapsed = time.monotonic() - t0
        out_bytes = os.path.getsize(op) + os.path.getsize(ep)
        with open(op, 'rb') as fo, open(ep, 'rb') as fe:
            out, err = fo.read(OUTPUT_CAP + 1), fe.read(OUTPUT_CAP + 1)
        return {'status': status, 'rc': p.returncode, 'out': out, 'err': err,
                'out_bytes': out_bytes, 'elapsed': elapsed, 'peak': peak}
    finally:
        shutil.rmtree(d, ignore_errors=True)

def clean(b):
    return ansi.sub('', b.decode('utf-8', 'replace')).replace(root + '/', '')

def first_err(stderr):
    lines = [l for l in clean(stderr).splitlines() if l.strip()]
    for l in lines:
        if 'error' in l.lower():
            return l.strip()
    return lines[0].strip() if lines else ''

def last_line(b):
    lines = [l for l in clean(b).splitlines() if l.strip()]
    return lines[-1].strip() if lines else ''

def head(*streams, n=3, width=160):
    for b in streams:
        lines = [l[:width] for l in clean(b[:8192]).splitlines() if l.strip()][:n]
        if lines:
            return lines
    return []

def diff(a, b):
    al = a.decode('utf-8', 'replace').split('\n')
    bl = b.decode('utf-8', 'replace').split('\n')
    for i in range(max(len(al), len(bl))):
        x = al[i] if i < len(al) else '<missing>'
        y = bl[i] if i < len(bl) else '<missing>'
        if x != y:
            return 'line %d: cpython=%r codon=%r' % (i + 1, x, y)
    return ''

def note(r, prefix, res):
    r[prefix + '_elapsed_s'] = round(res['elapsed'], 2)
    r[prefix + '_peak_mb'] = round(res['peak'] / 1048576, 1)
    r[prefix + '_out_bytes'] = res['out_bytes']
    if res['status'] != 'exit':
        r[prefix + '_limit'] = res['status']
        r[prefix + '_limit_head'] = head(res['out'], res['err'])

def rc_of(res):
    return res['rc'] if res['status'] == 'exit' else LIMIT_RC[res['status']]

def one(name):
    f = os.path.join(srcdir, name)
    r = {'name': name}
    c = run_limited(['python3', f], RUN_TIMEOUT)
    r['cpy_rc'] = rc_of(c)
    r['cpy_out'] = clean(c['out'])[:900]
    r['cpy_err'] = last_line(c['err'])
    note(r, 'cpy', c)
    exe = os.path.join(bindir, name[:-3])
    b = run_limited([CODON, 'build', '-release', '-o', exe, f], BUILD_TIMEOUT)
    if b['status'] != 'exit':
        r['codon'] = 'BUILD ' + b['status'].upper()
        note(r, 'build', b)
        return r
    if b['rc'] != 0:
        r['codon'] = 'REJECTED'
        r['build_rc'] = b['rc']
        r['codon_err'] = first_err(b['err'])
        return r
    r['codon'] = 'ACCEPTED'
    x = run_limited([exe], RUN_TIMEOUT)
    if os.path.exists(exe):
        os.remove(exe)
    r['codon_rc'] = rc_of(x)
    r['codon_out'] = clean(x['out'])[:900]
    r['codon_err'] = last_line(x['err'])
    note(r, 'codon', x)
    both = c['status'] == 'exit' and x['status'] == 'exit'
    r['stdout_same'] = both and x['out'] == c['out']
    r['rc_same'] = both and x['rc'] == c['rc']
    r['match'] = r['stdout_same'] and r['rc_same']
    if both and not r['stdout_same']:
        r['diff'] = diff(c['out'], x['out'])
    return r

def safe_one(name):
    try:
        return one(name)
    except Exception as e:
        return {'name': name, 'codon': 'HARNESS ERROR', 'error': repr(e)}

names = sys.argv[3:] or sorted(n for n in os.listdir(srcdir) if n.endswith('.py'))
try:
    with ThreadPoolExecutor(max_workers=4) as ex:
        rows = list(ex.map(safe_one, names))
finally:
    shutil.rmtree(bindir, ignore_errors=True)
os.makedirs(os.path.dirname(outjson), exist_ok=True)
with open(outjson, 'w') as fh:
    json.dump(rows, fh, indent=1)
acc = [r for r in rows if r['codon'] == 'ACCEPTED']
rej = [r for r in rows if r['codon'] == 'REJECTED']
mat = [r for r in acc if r['match']]
print('%s: files=%d accepted=%d rejected=%d matched=%d mismatched=%d' % (
    srcdir, len(rows), len(acc), len(rej), len(mat), len(acc) - len(mat)))
for r in rows:
    for who in ('cpy', 'build', 'codon'):
        if who + '_limit' in r or (who == 'build' and r['codon'].startswith('BUILD ')):
            print('LIMIT %s %s: %s after %ss, %s bytes output, peak %s MB, first lines: %s' % (
                r['name'], who, r.get(who + '_limit'), r.get(who + '_elapsed_s'),
                r.get(who + '_out_bytes'), r.get(who + '_peak_mb'), r.get(who + '_limit_head')))
    if r['codon'] == 'HARNESS ERROR':
        print('ERROR', r['name'], r['error'])
```

To run only some programs, name them after the output path, for example `python3 _cmp_harness.py tests/run /tmp/codon_results/limit_range.json range_limits.py`.
