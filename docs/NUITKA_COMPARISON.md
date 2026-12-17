# canopy vs Nuitka vs CPython: correctness, speed, size, startup

This file records what was run and what was seen. It draws no conclusion about canopy. Nuitka is a Python-to-C compiler whose output calls libpython; canopy's output is plain C with no libpython. The two are compared here only on what was measured.

Everything below was run on 2026-12-13 between about 22:50 and 23:40 local time. The scripts and raw results are in `/tmp/nuitka_cmp/` (outside the repository, see the last section). Only this file and `bench/` are in the repository.

One result was rerun later: the canopy `string_append` row (speed table, ratio table, peak-memory table and its own section), on 2026-12-14 at about 00:21 local time, after the string-append change described in `docs/DESIGN.md` ("String appends"). No other cell, and no other tool's column, was rerun.

## Setup

<!-- dowel:claim key=canopy-driver-cc-flags kind=derived_fact supports=entity-6d1426cde2669497,entity-6f3e1b29eb05a77d -->
| Item | Value |
|---|---|
| Machine | Apple M5, 10 cores, 24 GiB RAM, macOS 27.0.1 (build 26A434), Darwin 27.0.0 arm64 |
| CPython (baseline) | `python3` = Homebrew 3.15.3 (`/opt/homebrew/bin/python3`), run as `python3 -X utf8 -B file.py` in the correctness run and `python3 -B file.py` in the timings, with `PYTHONUTF8=1` set |
| Nuitka | **4.4.3**, run on **Python 3.15.3** (the same Homebrew Python as the baseline), installed with `pip install nuitka` into a venv at `/tmp/nuitka_cmp/venv315` |
| Nuitka C compiler | `/usr/bin/clang`, Apple clang 21.0.0 (`clang-2100.4.1.1`). The scons command line (`--show-scons`) has `-O2 -flto -std=c11 -fvisibility=hidden` |
| canopy | built from the repository head `revision-000000000000013d` with `odin build src -out:/tmp/nuitka_cmp/bin/canopy -vet -strict-style` (Odin `dev-2026-12:709b1cf51`), exit 0 |
| canopy C compiler | `cc` = the same Apple clang 21.0.0, called by the canopy driver at `revision-000000000000013d` as `cc -std=c11 -O2 ... rt.c <prog>.c` in one command (since change `change-00000000000004f3`, `run_c_compiler` in `src/main.odin` compiles the runtime to a cached object and the program separately, both with `-std=c11 -O2`, and links; since change `change-00000000000004fb` it compiles one C file per Python module in parallel, with cached objects, with the same `-std=c11 -O2`; `bench/compare.py` between the two showed the compiled programs unchanged in speed, see docs/GAPS.md); binaries were built with `canopy prog.py -o prog` |
| Codon (optional column) | 0.20.8, `~/.codon/bin/codon build -release -o <exe> <file.py>` |
| hyperfine | 1.19.0, run as `hyperfine -N` (no shell) |

### How Nuitka was installed

One install approach was needed (the limit was three).

1. `python3.15 -m venv /tmp/nuitka_cmp/venv315 && pip install nuitka` installed Nuitka 4.4.3, and `python -m nuitka --version` runs on Python 3.15.3.
2. The first hello-world compile failed in the C backend: the Homebrew `ccache` that Nuitka finds on `PATH` aborts with `Library not loaded: /opt/homebrew/opt/fmt/lib/libfmt.11.dylib` (the installed `ccache` 4.11.3 is broken). I did not repair Homebrew. Every Nuitka run therefore uses `--disable-ccache`, so **no compile cache was used for any tool**.
3. With that flag hello world compiled in 3.3 s and ran.

Nuitka's flags for every normal-mode compile: `--disable-ccache --assume-yes-for-downloads --remove-output --jobs=1 --quiet --output-dir=<dir> --output-filename=<name> prog.py` in the correctness run (`--jobs=1` because four compiles ran at once), and the same without `--jobs` (so all 10 cores) in the compile-time measurements of the benchmark programs. No `--standalone` or `--onefile` was used except where a table says so. Nuitka warned on every compile: `You did not specify to follow or include anything but main program`.

After the main run I also made a second venv with Python 3.13 (`/tmp/nuitka_cmp/venv313`, Nuitka 4.4.3 again) only to see whether the Nuitka mismatches below depend on Python 3.15. See the notes in that section. No other result in this file uses 3.13.

## 1. Correctness on `tests/run`, `tests/dynamic`, `tests/codon_gap`

Snapshot of the three folders at `revision-000000000000013d`, copied to `/tmp/nuitka_cmp/snap` and not edited. For each program: `python3` runs it; canopy and Nuitka each compile it; the binary runs with the same arguments (a `# args: a b` comment in the leading comment block is passed to `python3` and to both binaries, as `tests/run_tests.py` does). Stdin is `/dev/null`. No mypy. Every child process ran through `tests/limits.py` (copied to `/tmp/nuitka_cmp/scripts/`): run 30 s, 2 GiB, 16 MiB output; Nuitka compile 900 s, 3 GiB; canopy compile 120 s, 2 GiB. No limit was reached by any of the 657 programs (python3, canopy or Nuitka).

**matched** = stdout byte-identical to `python3` and the same exit code. Stderr is not compared (`err_*` programs print tracebacks). 207 of the 657 programs exit with 1 under CPython (the `err_*` family); the rest exit 0.

| Folder | Programs | canopy compiled | canopy matched | Nuitka compiled | Nuitka matched |
|---|---|---|---|---|---|
| `tests/run` | 389 | 389 | 389 | 389 | 384 |
| `tests/dynamic` | 248 | 248 | 248 | 247 | 245 |
| `tests/codon_gap` | 20 | 20 | 20 | 20 | 20 |
| **Total** | **657** | **657** | **657** | **656** | **649** |

The canopy column is from my own run of the same harness on the same snapshot (cheap, so I did not rely on the suite alone). The 10 chain programs that `tests/run_tests.py` generates at run time are not files in `tests/dynamic` and are not part of the 248.

The whole run (657 programs, canopy and Nuitka, 4 in parallel) took 941 s. Nuitka's peak resident memory in a compile was at most 598 MiB (one compile process group, `--jobs=1`).

### Programs Nuitka fails or does not match (8)

| Program | Result | What differs |
|---|---|---|
| `dynamic/dyn_not_chain_deep` | **compile failed** | Nuitka stops with `nuitka.Errors.CodeTooComplexCode` for module `__main__` (the program has a chain of 1200 `not` operators). No binary. |
| `dynamic/dyn_fv_type_name` | compiled, stdout differs | line 1: CPython `function False False`, Nuitka `compiled_function False False` (the type name of a function value). |
| `dynamic/dyn_val_param_every_tag` | compiled, stdout differs | line 10: CPython `function`, Nuitka `compiled`; the program prints `type(x).__name__` of every kind of value. |
| `run/err_rec_big_frame` | compiled, stdout and exit code differ | CPython raises `RecursionError` (exit 1) after line 1. The Nuitka binary does not hit the limit, prints line 2 `66793100` and exits 0. |
| `run/err_rec_ctor_chain` | compiled, stdout and exit code differ | same: CPython `RecursionError`, exit 1; Nuitka prints a second line `701`, exit 0. |
| `run/err_rec_genexp` | compiled, stdout and exit code differ | same: CPython `RecursionError`, exit 1; Nuitka prints a third line `600`, exit 0. |
| `run/fslot_basic` | compiled, stdout differs | line 11: `big: float = 9223372036854775807` then `print(big - 1)`; CPython `9223372036854775806`, Nuitka `9223372036845912271`. |
| `run/str_repeat` | compiled, stdout differs | line 8: `print(len('ab' * -1), len(-1 * 'ab'), len('ab' * -100))`; CPython `0 0 0`, Nuitka `-2 -2 -200`. |

Notes on these, all from small follow-up runs in `/tmp/nuitka_cmp/repro`:

- `len('ab' * -1)` alone gives `-2` in a Nuitka build, on Python 3.15.3 and on Python 3.13 (both with Nuitka 4.4.3).
- `big = 9223372036854775807; print(big - 1)` gives a wrong number in a Nuitka build on both Pythons, and the wrong digits are not the same between builds: `...845912271` (the test run), `...773318655` (minimal program, 3.15), `...852782687` and `...853862399` (minimal program, 3.13). CPython gives `9223372036854775806` on both. I did not find the cause.
- `err_rec_big_frame`, `err_rec_ctor_chain`, `err_rec_genexp`, `dyn_fv_type_name` and `dyn_val_param_every_tag` were also compiled with Nuitka on Python 3.13 and compared with `python3.13`: all five differed there as well. `dyn_not_chain_deep` was not tried on 3.13.
- canopy has no mismatch and no compile failure on these 657 programs.

## 2. Benchmark programs

Nine programs in `bench/` (a one-line comment at the top of each says what it does). They are written in the subset canopy accepts: eight are typed, `value_*` use unannotated functions and mixed values. They were sized so CPython takes about 0.5 to 1.4 s. For each, the output of canopy, Nuitka (normal mode) and Codon was compared with `python3` before timing; canopy and Nuitka matched on all nine.

| Program | What it does |
|---|---|
| `int_collatz` | integer loops: total Collatz steps below 300000 |
| `float_mandel` | float maths: Mandelbrot escape counts, 360 x 240 grid, 500 iterations |
| `recursion_fib` | recursion: `fib(37)`, `ack(2, 300)`, `ack(3, 6)` |
| `list_dict_sieve` | list and dict: sieve to 6,000,000 into a `list[bool]`, a `list[int]` of primes, a `dict[int, int]` of last digits |
| `string_append` | string building: 200,000 `s += str(...)` appends to one string |
| `string_index` | string indexing: 20 scans of a 400,000-character string by `s[k]` |
| `class_particles` | classes: 1000 `Particle` objects, 12,000 steps through methods that read and write fields |
| `value_untyped` | tagged-value code: unannotated functions given ints, floats and strs, and a mixed list |
| `value_tree` | tagged-value code: nested list/dict built and walked with `isinstance` and recursion |

Codon (optional column) did not compile `value_tree` (`'Optional[T.8]' does not match expected type 'int'`) or `value_untyped` (`'float' does not match expected type 'int'`). All seven other Codon binaries printed the same output as `python3`.

### Speed

Median wall time in seconds over 15 runs after 1 warm-up, from `hyperfine -N`. The standard deviation is in brackets. The table shows the second of two complete passes; the first pass is in `/tmp/nuitka_cmp/results/pass1/`. Between the two passes the medians differ by at most 11% (Codon `class_particles`, about 1 ms), 9.6% (canopy `list_dict_sieve`), 7.3% (Nuitka `list_dict_sieve`), 6.7% (Codon `int_collatz`) and 5.3% (Codon `float_mandel`); every other cell differs by 5.0% or less, and the python3 column by 1.8% or less.

| Program | python3 | canopy | Nuitka (normal) | Codon (optional) |
|---|---|---|---|---|
| `int_collatz` | 1.240 (0.010) | 0.134 (0.001) | 0.546 (0.016) | 0.061 (0.000) |
| `float_mandel` | 0.558 (0.010) | 0.022 (0.000) | 0.591 (0.009) | 0.033 (0.000) |
| `recursion_fib` | 1.315 (0.018) | 0.107 (0.000) | 1.607 (0.025) | 0.043 (0.000) |
| `list_dict_sieve` | 1.144 (0.047) | 0.066 (0.001) | 0.812 (0.051) | 0.021 (0.000) |
| `string_append` | 0.701 (0.026) | 0.0041 (0.0016), rerun on 2026-12-14 after the string-append change, see below | 0.672 (0.037) | 5.092 (0.189) |
| `string_index` | 0.744 (0.029) | 0.070 (0.001) | 0.580 (0.007) | 0.009 (0.000) |
| `class_particles` | 0.561 (0.028) | 0.213 (0.011) | 0.773 (0.032) | 0.011 (0.000) |
| `value_untyped` | 0.811 (0.013) | 0.043 (0.001) | 0.533 (0.013) | does not compile |
| `value_tree` | 0.706 (0.005) | 0.122 (0.001) | 0.549 (0.007) | does not compile |

Ratio = python3 median divided by the tool's median (above 1 is faster than python3; below 1 is slower):

| Program | canopy | Nuitka | Codon |
|---|---|---|---|
| `int_collatz` | 9.25 | 2.27 | 20.45 |
| `float_mandel` | 25.91 | 0.94 | 16.93 |
| `recursion_fib` | 12.33 | 0.82 | 30.90 |
| `list_dict_sieve` | 17.33 | 1.41 | 55.49 |
| `string_append` | 171 (rerun, see below) | 1.04 | 0.14 |
| `string_index` | 10.59 | 1.28 | 82.19 |
| `class_particles` | 2.63 | 0.73 | 48.83 |
| `value_untyped` | 18.97 | 1.52 | - |
| `value_tree` | 5.78 | 1.29 | - |

I did not look into why Codon's `string_index` takes 9 ms (it may have removed work); the number is as measured.

### `string_append` under canopy, before and after the string-append change

**Before** (canopy built from `revision-000000000000013d`, 2026-12-13): the binary prints the same two lines as `python3` (checked by running it without a memory cap), but it used far more memory than every other run in this file, so it was **not** put through hyperfine. One run under `/usr/bin/time -l`:

| | wall | user | sys | max resident set | peak memory footprint |
|---|---|---|---|---|---|
| canopy | 65.25 s | 2.13 s | 3.94 s | 11,917 MiB | 48,672 MiB |
| python3 | 0.75 s | 0.70 s | 0.00 s | 15 MiB | 8 MiB |

The machine has 24 GiB, so most of the 65 s is not CPU time. The earlier runs of the same binary while developing the benchmark took 64 to 84 s. The bench builder's own check of this binary ran under the 2 GiB cap and was killed by the cap, so its record in `bench_build.json` says `same_output: false`; that is the cap, not a different output.

**Cause** (found on 2026-12-14, not known when the table above was made): every `s += x` allocated a block of the full new length from the runtime's never-freed arena and copied the whole string into it, so time and memory grew with the square of the length. Measured with the old compiler at 5,000, 10,000 and 20,000 appends of the same program: peak resident 0 (too short to poll), 115 and 440 MB, so doubling the appends quadrupled the memory. The same pattern in a probe (200,000 appends of two bytes each, comprehension-built pieces) ran 58.9 s and reached a footprint of about 34 GB in Activity Monitor while the resident-set poll showed only 1.4 GB: on macOS the resident figure undercounts a program like this because its pages are compressed and swapped, so a resident-memory cap alone does not protect the machine.

**After** (2026-12-14, 00:21 local time; canopy built with `odin build src -out:/tmp/canopy-sa/new/canopy -vet -strict-style` (no warnings) from head `revision-000000000000014c`, whose compiler and runtime are those of `revision-000000000000014b`; the same method as the other rows: `hyperfine -N --warmup 1 --runs 15` and `/usr/bin/time -l`, with `python3 -B` run beside it in the same session). The two outputs are byte-identical (`cmp`). The machine was not quiet: 1-minute load average 7.6 before and 6.5 after (the timing passes above had 2.7 to 4.3), 20 users logged in, other tasks running.

| | median of 15 | mean (sd) | min to max | max resident set (3 runs) | peak memory footprint |
|---|---|---|---|---|---|
| canopy | 4.1 ms | 4.6 ms (1.6 ms) | 3.0 to 8.6 ms | 2.98 MiB (3,129,344 bytes, all 3 runs) | 2.48 MiB (2,605,392 bytes) |
| python3 | 699.6 ms | 702.9 ms (14.7 ms) | 681.4 to 729.2 ms | 14.4 and 15.0 MiB (2 runs) | 6.9 and 7.5 MiB |

Against the run before the change (wall 65.25 s, 11,917 MiB resident, 48,672 MiB footprint): about 16,000 times shorter, about 4,000 times less resident memory, and 171 times faster than `python3` on this machine and load. A 4 ms run is near what hyperfine can resolve (it prints its warning); under this load the spread is large (3.0 to 8.6 ms). An earlier 15-run pass in the same session, made with the runtime before the code point counter for `len()` was added (it does not use `len` in a loop), gave a median of 3.4 ms with `python3` at 762 ms and a load average of 6.8.

### Peak memory (one run each, `/usr/bin/time -l`, max resident set size in MiB)

| Program | python3 | canopy | Nuitka | Codon |
|---|---|---|---|---|
| `int_collatz` | 12.9 | 1.7 | 16.5 | 7.3 |
| `float_mandel` | 13.0 | 1.7 | 16.5 | 7.4 |
| `recursion_fib` | 13.0 | 1.7 | 16.6 | 7.3 |
| `list_dict_sieve` | 76.7 | 114.0 | 79.9 | 27.4 |
| `string_append` | 14.4 | 3.0 (rerun 2026-12-14; 11,917 before the change) | 17.7 | 18.6 |
| `string_index` | 13.3 | 2.1 | 16.6 | 7.7 |
| `class_particles` | 13.2 | 1.9 | 16.4 | 7.4 |
| `value_untyped` | 13.0 | 1.7 | 16.5 | - |
| `value_tree` | 53.1 | 57.6 | 56.3 | - |

## 3. Binary size

Bytes. "Nuitka normal" is the default mode: a small executable that loads libpython at run time; `otool -L` shows `/opt/homebrew/opt/python@3.15/Frameworks/Python.framework/Versions/3.15/Python`, a 5,887,200-byte file, plus the Python standard library of that installation. canopy's binary links only `libSystem`. The Codon binary loads `@rpath/libcodonrt.dylib` (2,226,304 bytes) and `libomp.dylib` (826,400) from `~/.codon/lib/codon`.

| Program | canopy | Nuitka normal | Nuitka `--standalone` (folder / its executable) | Nuitka `--onefile` | Codon |
|---|---|---|---|---|---|
| `hello` (`print('hello')`) | 266,296 | 299,104 | 14,643,424 / 5,551,792 | 4,189,952 | 33,640 |
| `int_collatz` | 266,520 | 316,032 | 14,660,176 / 5,568,544 | 4,206,368 | 33,704 |
| `value_tree` | 266,552 | 332,448 | 14,676,544 / 5,584,912 | 4,206,368 | does not compile |

The other benchmark programs, normal mode only: canopy 266,376 to 267,208; Nuitka 315,808 to 332,704; Codon 33,752 to 50,472. Over the 657 test programs the canopy binary's median was 266,472 bytes (min 266,296, max 299,480) and Nuitka's normal-mode binary's median 315,808 (min 299,104, max 447,920). Standalone and onefile were built for three programs, not for all.

## 4. Startup

`hello_c.py` is `print('hello')`. `hyperfine -N --warmup 20 --runs 300` (onefile: `--warmup 10 --runs 100`). Median in milliseconds, two passes (about 8 minutes apart); the standard deviation is from the second pass.

| | pass 1 | pass 2 | sd (pass 2) |
|---|---|---|---|
| `python3 -B hello_c.py` | 10.48 | 10.51 | 0.34 |
| canopy binary | 1.07 | 1.06 | 0.04 |
| Nuitka normal | 15.05 | 15.16 | 1.51 |
| Nuitka standalone | 13.04 | 13.01 | 0.21 |
| Nuitka onefile | 165.2 | 161.1 | 46.6 (mean 181, min 130, max 295) |
| Codon | 7.02 | 6.95 | 0.18 |

hyperfine warns about commands that take less than 5 ms; the canopy number (about 1 ms) is near what it can resolve. A Nuitka onefile binary unpacks itself when it starts (as Nuitka documents it); I did not measure how much of the time above is the unpacking.

## 5. Compile time

Seconds for one program, one machine state. Serial, in the benchmark builder, with the machine as described below: canopy is the median of 3 builds per program (0.68 to 0.71 for all ten programs), Nuitka and Codon are single builds.

| | canopy (`canopy prog.py -o`, includes `cc -O2` of the runtime) | Nuitka normal (default `--jobs`) | Codon `-release` | Nuitka `--standalone` | Nuitka `--onefile` |
|---|---|---|---|---|---|
| range over the benchmark programs and `hello` | 0.68 to 0.71 | 3.23 to 3.33 | 1.0 to 1.6 for the builds that succeeded (0.86 and 0.90 for the two that failed) | 8.9 to 9.0 (24.8 for the first, `hello`) | 11.7 to 11.9 |

In the 657-program correctness run (4 builds at a time, Nuitka `--jobs=1`, so slower per build): canopy median 0.76 s, mean 0.82, max 2.91; Nuitka median 4.04 s, mean 4.40, max 14.44.

## Measurement conditions and caveats

- **The machine was not quiet.** Another task was running the full test suite and GCC checks in Docker, and other work was going on (20 users logged in per `uptime`). The 1-minute load average on 10 cores was 6 to 8 during the correctness run, 3.0 to 4.3 during timing pass 1, 2.7 to 3.9 during pass 2 and 2.9 to 3.3 during the startup runs (`os.getloadavg()` before each benchmark is stored in `results/bench_time.json`). I could not get a quiet machine (`ps` and `top` are blocked in the sandbox, so I could not list who was using the CPU). The two passes agree closely (see Speed), which suggests the load did not change the single-threaded timings much, but I did not prove that. The correctness run's compile times and the Nuitka compile peak memory were taken with 4 builds at once.
- Compile times of the correctness run are therefore larger than the serial ones in section 5.
- No compile cache was used (`ccache` is broken here, see Setup), so Nuitka's times are cold-cache.
- CPython is 3.15.3 as installed by Homebrew with default settings. Nuitka's results are for Nuitka 4.4.3 on that same Python; the benchmark ratios against `python3` are for that pairing only. I did not try other Python versions for timing.
- Nuitka was run in its default mode with its own flags (`-O2 -flto`). I did not try `--lto=no`, PGO or other tuning options. canopy was run through its driver (`-O2`); no other flags were tried.
- The benchmark programs were written by me, after reading what canopy accepts, and were adjusted until canopy accepted them and its output equalled `python3`. They are a mix of typed and mixed-value code, but nine small programs say little about other programs.
- Each timing cell is 15 runs after one warm-up; each peak-memory cell is one run.
- `PYTHONUTF8=1` was set for all programs, so that Nuitka's binaries and `python3` use UTF-8 for stdout the same way `tests/run_tests.py` does with `-X utf8`.
- The correctness run compares stdout and exit codes only.
- Nuitka's `--standalone` and `--onefile` were built for three programs (`hello`, `int_collatz`, `value_tree`), not for the whole set.

## What was not done

- A timing run on a quiet machine.
- Any change to canopy, the runtime, the tests or the harness in the first runs: the 9 programs in `bench/` and this file were the only repository changes then. The string-append change that followed is described in `docs/DESIGN.md` and `docs/STATUS.md`.
- A cause for the Nuitka mismatches, and a check of `dyn_not_chain_deep` on another Python.

## Where the scripts and results are

All under `/tmp/nuitka_cmp/` (a temporary folder: it can disappear on reboot).

| Path | Content |
|---|---|
| `scripts/correctness.py` | the correctness run: `python3 -I scripts/correctness.py -j 4` |
| `scripts/bench_build.py` | builds each benchmark with canopy, Nuitka, Codon; standalone and onefile for three |
| `scripts/bench_time.py` | hyperfine runs, peak memory, `bench_time.py startup` for the hello-world startup |
| `scripts/summarize.py`, `scripts/summarize_bench.py` | the summaries used above |
| `scripts/limits.py` | a copy of `tests/limits.py` as it was then (resident-size cap; `tests/limits.py` has capped by physical footprint since 2026-12-14, this copy has not been updated) |
| `results/correctness.jsonl` | one record per program (python3, canopy and Nuitka outcome, compile time, size, reason) |
| `results/bench_build.json`, `results/bench_time.json`, `results/hf_*.json`, `results/startup*.json`, `results/pass1/` | benchmark builds, timings (pass 2 in the top folder, pass 1 in `pass1/`), startup |
| `repro/` | the small programs and the Python 3.13 comparison used for the Nuitka mismatch notes |
| `snap/` | the snapshot of `tests/`, `runtime/`, `src/`, `docs/` and `bench/` the runs used |

To repeat a single benchmark by hand:

```
python3 -m venv V && V/bin/pip install nuitka
odin build src -out:canopy -vet -strict-style
canopy bench/int_collatz.py -o int_collatz_canopy
V/bin/python -m nuitka --disable-ccache --output-dir=out --output-filename=int_collatz_nuitka bench/int_collatz.py
hyperfine -N --warmup 1 --runs 15 'python3 -B bench/int_collatz.py' ./int_collatz_canopy ./out/int_collatz_nuitka
```
