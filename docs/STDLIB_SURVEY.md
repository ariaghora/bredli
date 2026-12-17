# Stdlib survey: what canopy needs before it compiles CPython's own `.py` files

Question: which Python language features and native (C) cores does canopy need before it can compile CPython's real
stdlib `.py` files unmodified, so the next milestone can be picked from data? The project rule is in `docs/DESIGN.md`
M4 "The stdlib rule": canopy compiles Python, nothing from the stdlib is rewritten in C, and only the parts that are C
inside CPython (`_random`, `math`, `itertools`, `_collections`, ...) are written in C, as native cores under `runtime/`.

This is a snapshot. Every number below came from a command run against the repository head and the Python described
in section 2; it is not kept current by the compiler. Re-measure before relying on it after canopy changes.

## 1. Result in brief

* **All 35 surveyed files fail to compile with canopy at head.** First errors by kind: 8 inheritance (`class X(Base)`,
  `metaclass=`), 7 `try`, 4 decorators, 3 `raise`, 2 star parameters, 2 nested `def`, 2 bytes literals, 2 `invalid syntax`,
  and one each for `@`, `...`, `for ... else`, the `compile` ban, and a dunder attribute (table in section 3).
* **`random.py` first fails at line 103**, `class Random(_random.Random):`. Its own source has **25 distinct blocking
  features** (9 of the 13 feature groups below) plus two native cores it must import, `_random` and `itertools`.
* **The import closure of `random.py` decides the milestone, not `random.py` itself.** At import time `random.py` pulls in
  12 more pure-Python files (13 files, 6,879 lines: `os`, `_collections_abc`, `abc`, `types`, `operator`, `bisect`,
  `posixpath`, `genericpath`, `ntpath`, `stat`, `_py_abc`, `_weakrefset`). Together they have **61 distinct blocking
  features, all 13 groups**. There is no smaller feature set that compiles `random.py` unmodified; `import random` is
  the object model, exceptions, generators, decorators, metaclasses, bytes and big ints.
* **After those 61 features exist, the other 22 surveyed files are close:** 6 of them (`heapq`, `textwrap`,
  `json.decoder`, `json.scanner`, `keyword`, `re._constants`) have nothing left, and the rest need 18 more small
  features between them (`complex`, relative imports, `id`, `slice`, walrus, `divmod`, `all`, `lazy import`, `match`, ...).
* **Two files can never compile unmodified under the current rules:** `dataclasses.py:499` calls `exec(...)` and
  `collections/__init__.py:447` (`namedtuple`) calls `eval(...)`. canopy bans `eval`/`exec`/`compile` "for good".
* **canopy rejects the *names* `compile`, `eval`, `exec` wherever they appear**, including `re.compile(...)`, a method
  `def compile(self)` and an attribute `self.eval`. 11 of the 35 files call `re.compile` or similar.
* **The Lib on this machine is 3.15.3 and already uses PEP 810 `lazy import`** (`dataclasses.py:8-9`,
  `collections/__init__.py:35-36`). That is a syntax error for canopy's parser, which targets 3.12 syntax.
* **Unannotated, dynamic stdlib code is not the problem.** Seven verbatim `heapq.py` functions (94 lines with a driver)
  compile with canopy at head and print exactly what `python3` prints. The blockers are missing language features.

## 2. How this was measured, and what "accepts" and "blocks" mean

| item | value |
|---|---|
| Python used as the source | `python3` = 3.15.3 (`/opt/homebrew/opt/python@3.15/bin/python3.15`), `Lib/` at `/opt/homebrew/opt/python@3.15/Frameworks/Python.framework/Versions/3.15/lib/python3.15` |
| canopy | built from repository head, revision-000000000000022f, with `odin build src -out:/tmp/survey/bin/canopy -vet -strict-style` (exit 0; built twice, the probe and file results were identical both times) |
| running canopy | `canopy <file> --emit-c <tmp>.c`, always through `tests/limits.py` `run_limited` (2 GiB memory cap, 60 s); the scripts themselves ran under `/tmp/canopy_limits/capped.py` |
| first error | the first `file:line:col: error:` line canopy prints. Run twice per file: on the file in `Lib/` and on a lone copy in an empty directory. All 35 gave the same error both ways |
| import closure | `ast` walk of every `import` / `from ... import`; follows top-level, `try`, `if` and class-body imports; **function-level imports are recorded but not followed**; `if __name__ == "__main__"` and `TYPE_CHECKING` blocks are skipped; frozen modules (`os`, `abc`, ...) are read from `Lib/` |
| feature counts | `ast` walk of each file (occurrences, not files) |
| "canopy at head" verdict per feature | 86 minimal programs, one construct each, compiled with `--emit-c`: 23 accepted, 63 rejected. "accepts" means the compile succeeded; the output was not compared, except in the two runtime checks below |
| builtins | every builtin name the files use was probed with `_x = <name>`; canopy answers "the builtin '<name>' is not supported yet" for 22 names |
| "blocks" | a feature blocks a file when the file uses it (count above 0) and canopy rejects it. canopy stops at the first error, so this is a lower bound: anything the probes do not cover is not in it (section 10) |
| groups F1 to F13 | features that belong to one piece of compiler work, defined in section 7 |
| `lines` | newline count plus one |

Runtime checks done: `x = 2 ** 70; print(x)` now prints `1180591620717411303424` as `python3` does (F13, checked at the final build this turn; before F13 the
binary exited 1 with `OverflowError: integer result does not fit in 64 bits`). The `heapq` excerpt (`heappush`, `heappop`, `heapreplace`,
`heappushpop`, `heapify`, `_siftdown`, `_siftup`) gave identical stdout and exit code 0 from both.

The throwaway scripts lived in `/tmp/survey` and are not kept in the repository.

## 3. The files, why each is in the set, and canopy's first error

First block: `random.py` and its import-time closure (the requested first target). Second block: commonly used modules.
Third block: modules the second block imports, added because they decide whether the second block can compile.

| file | lines | why it is in the set | first canopy error at head |
|---|---|---|---|
| `random` | 1096 | first target; its C rewrite was removed | 103:13 inheritance is not supported (`class Random(_random.Random)`) |
| `bisect` | 119 | imported by random (`bisect`) | 35:9 raise statements are not supported |
| `operator` | 476 | imported by random (`index`) | 118:14 operator `@` is not supported yet |
| `os` | 1218 | imported by random (`urandom`, `register_at_fork`) | 45:5 try statements are not supported |
| `abc` | 189 | `ABCMeta` for `_collections_abc` and `os` | 28:26 inheritance is not supported |
| `_py_abc` | 153 | pure fallback `abc` imports when `_abc` is missing | 14:14 inheritance is not supported |
| `_weakrefset` | 148 | used by `_py_abc` | 15:9 nested functions are not supported |
| `_collections_abc` | 1184 | imported by random (`Sequence`) and by `os` | 39:21 `...` (Ellipsis) is not supported (`type(...)`) |
| `types` | 356 | imported by `_weakrefset` | 10:1 try statements are not supported |
| `stat` | 228 | imported by `os`, `posixpath`, `genericpath` | 168:9 `for ... else` is not supported |
| `posixpath` | 598 | `os.path` on this platform | 45:16 bytes literals are not supported |
| `genericpath` | 221 | imported by `posixpath` and `ntpath` | 19:5 try statements are not supported |
| `ntpath` | 906 | `os.py` imports it under `elif 'nt' in _names:`; included because the walk follows `if` branches, canopy cannot tell the branch is dead | 36:16 bytes literals are not supported |
| `heapq` | 612 | priority queue; pure code plus a `_heapq` accelerator | 330:11 star parameters (`*iterables`) are not supported |
| `functools` | 1209 | decorators, `wraps`, `lru_cache`, `partial`: the most dynamic everyday module | 51:9 try statements are not supported |
| `string` | 324 | `Template`, `Formatter` (a package in 3.15: `string/__init__.py`) | 82:5 decorators are not supported (`@classmethod`) |
| `textwrap` | 476 | regex-driven string processing | 78:21 `compile` is banned (`re.compile(...)`) |
| `fractions` | 1079 | numbers tower, `__slots__`, big ints | 23:1 decorators are not supported (`@functools.lru_cache`) |
| `statistics` | 1881 | imports `random`, `math`, `fractions`, `decimal`; `random.py` imports it inside `_test` | 153:22 inheritance is not supported |
| `copy` | 301 | dispatch tables, `__reduce_ex__`, `__deepcopy__` | 56:12 inheritance is not supported (`class Error(Exception)`) |
| `dataclasses` | 1827 | class decorator generating methods | 8:6 invalid syntax (`lazy import copy`, 3.15 syntax) |
| `enum` | 2199 | metaclass, `__set_name__`, descriptors | 23:16 inheritance is not supported (`class nonmember(object)`) |
| `collections` (`collections/__init__.py`) | 1668 | `namedtuple`, `OrderedDict`, `Counter`, `ChainMap` | 35:6 invalid syntax (`lazy from copy import copy as _copy`, 3.15 syntax) |
| `json` (`json/__init__.py`) | 396 | package with `**kw` forwarding | 121:40 star parameters (`**kw`) are not supported |
| `json.decoder` | 378 | part of `json` | 6:1 try statements are not supported |
| `json.encoder` | 460 | part of `json` | 5:1 try statements are not supported |
| `json.scanner` | 75 | part of `json` | 4:1 try statements are not supported |
| `numbers` | 428 | imported by `fractions` and `statistics` | 37:13 inheritance is not supported (`metaclass=ABCMeta`) |
| `reprlib` | 231 | imported by `functools`, `collections` and `dataclasses` | 12:5 nested functions are not supported |
| `keyword` | 66 | imported by `collections` and `dataclasses` | 64:13 dunder attributes are not supported (`.__contains__`) |
| `copyreg` | 223 | imported by `copy` and `re` | 14:9 raise statements are not supported |
| `re` (`re/__init__.py`) | 443 | imported by `textwrap`, `fractions`, `dataclasses`, `string` and the three `json` submodules; `posixpath` and `ntpath` import it inside functions | 141:1 decorators are not supported (`@enum.global_enum`) |
| `re._parser` | 1066 | part of `re` | 83:5 decorators are not supported |
| `re._compiler` | 783 | part of `re` | 158:21 raise statements are not supported |
| `re._constants` | 225 | part of `re` | 23:19 inheritance is not supported |

Closure sizes (import-time, function-level imports not followed), from the same walk: `functools` 14 files, `textwrap` 21,
`fractions` 22, `dataclasses` 23, `json` 28, `statistics` 38 (30,567 lines, `_pydecimal` included), `enum` 2,
`collections` 13, `copy` 8, `heapq` 1, `bisect` 1, `string` 1, `operator` 1.

## 4. Native modules

### 4.1 Per file

"Required" are imports at top level or under `if`; "optional" are `try: import x` / `except ImportError` imports; "lazy" are
imports inside functions. `math` is left out: canopy already has it. A module is listed only if it is C in CPython.

| file | required natives (top-level / if) | optional (try/except ImportError) | lazy (inside functions) |
|---|---|---|---|
| random | _random, itertools | - | _sha2, time |
| bisect | - | _bisect | - |
| operator | builtins | _operator | - |
| os | posix, sys | posix | - |
| abc | - | _abc | - |
| _py_abc | - | - | - |
| _weakrefset | _weakref | - | - |
| _collections_abc | sys | - | - |
| types | - | _types, sys | - |
| stat | - | _stat | - |
| posixpath | errno, sys | posix | pwd |
| genericpath | - | - | - |
| ntpath | sys | - | - |
| heapq | - | _heapq | - |
| functools | _thread | _functools | - |
| string | _string | - | - |
| textwrap | - | - | - |
| fractions | sys | - | - |
| statistics | itertools, sys | _statistics | - |
| copy | - | - | - |
| dataclasses | itertools, sys | - | - |
| enum | builtins, sys | - | - |
| collections | _weakref, itertools, sys | _collections | - |
| json | - | - | - |
| json.decoder | - | _json | - |
| json.encoder | - | _json | - |
| json.scanner | - | _json | - |
| numbers | - | - | - |
| reprlib | _thread, builtins, itertools | - | math, sys |
| keyword | - | - | - |
| copyreg | - | - | - |
| re | _sre | - | - |
| re._parser | - | - | unicodedata |
| re._compiler | _sre | - | sys |
| re._constants | _sre | - | - |

### 4.2 Native cores `random.py` needs

Union over the 13-file closure, from the walk: `_abc, _bisect, _operator, _random, _sha2 (lazy), _stat, _types, _weakref,
builtins, errno, itertools, posix, pwd (lazy), sys, time (lazy)`, plus `math`, which canopy has. Sorted by what is
actually required:

| core | needed for | required? |
|---|---|---|
| `_random` | `random.py:103` `class Random(_random.Random)`: the Mersenne Twister, `random()`, `seed()`, `getstate()`, `setstate()`, `getrandbits()`. canopy must let a Python class inherit from a native class | **required**, no Python fallback |
| `itertools` | `accumulate` and `repeat` (`random.py:60`); later also `statistics`, `dataclasses`, `collections`, `reprlib` | **required**, C only in CPython |
| `math` | exists (`runtime/rt_math.inc`). Of the 15 names `random.py` takes from `math`, canopy accepts 14 as direct calls or constants; **`math.lgamma` is missing** ("module 'math' has no attribute 'lgamma' supported by canopy") | partly there |
| `posix` | `os.py:55` `from posix import *`, plus `_exit`, `_have_functions`, `_create_environ`; `random.py` needs `urandom` (`random.py:57`) and `register_at_fork` (`random.py:1013`). How much of `posix` the import of `os`/`posixpath` really needs at run time was not checked | **required** (via `os`) |
| `errno` | `posixpath` imports it at top level | **required** (via `posixpath`) |
| `sys` | `os`, `posixpath`, `ntpath`, `_collections_abc` import it; canopy supports only `sys.argv` today | **required**, today a gap |
| `builtins` | `operator` does `import builtins` | **required** (as a module value) |
| `_abc` | `abc.py:85` tries it first and falls back to `_py_abc`, which needs `_weakrefset` and `_weakref`. In the closure edges, `types` is reached only through `_weakrefset`. Choosing the native `_abc` therefore removes 3 files (`_py_abc`, `_weakrefset`, `types`) and the `_weakref` core from the closure, provided canopy can skip the `except ImportError` branch in `abc.py` (decision 3 in section 8). `ABCMeta` itself is still compiled from `abc.py` and still needs metaclasses | one of the two is required |
| `_bisect`, `_operator`, `_stat`, `_types` | accelerators with pure-Python fallbacks in `bisect`, `operator`, `stat`, `types` | optional |
| `_sha2`, `time`, `pwd` | only inside functions: `_sha2` in `seed()` (`random.py:160`), `time` in `_test_generator` (`random.py:973`), `pwd` in a `posixpath` function; never run by `import random` | lazy |

Not an accelerator even though it sits in a `try`: `collections/__init__.py:47` `from _collections import deque` and `:60`
`defaultdict` have no Python version, and `:51` registers `deque` right after. `re` needs `_sre` (the regex engine), the largest
core in the set.

## 5. Features by file (counts)

Rows are features, columns are files, cells are occurrences in that file (blank = 0). "files" is the number of files
with a count above 0. "canopy at head" is the probe verdict from section 2. Rejected rows come first, grouped by theme in
the order of the groups in section 7; accepted rows are last. The `builtins not supported by canopy` row sums the 22
builtin names listed under the table. `method referenced as a value` and `special_method_not_init` (any special method
except `__init__`) are approximations made from names in the same file. `dunder attribute other than __name__` counts
every `x.__y__` access, which can include some that canopy accepts (the probe for `__class__` is rejected).

| feature | canopy at head | files | random | bisect | operator | os | abc | _py_abc | _weakrefset | _collections_abc | types | stat | posixpath | genericpath | ntpath | heapq | functools | string | textwrap | fractions | statistics | copy | dataclasses | enum | collections | json | json.decoder | json.encoder | json.scanner | numbers | reprlib | keyword | copyreg | re | re._parser | re._compiler | re._constants |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lines | | | 1096 | 119 | 476 | 1218 | 189 | 153 | 148 | 1184 | 356 | 228 | 598 | 221 | 906 | 612 | 1209 | 324 | 476 | 1079 | 1881 | 301 | 1827 | 2199 | 1668 | 396 | 378 | 460 | 75 | 428 | 231 | 66 | 223 | 443 | 1066 | 783 | 225 |
| try | rejects | 31 | 8 | 1 | 4 | 26 | 1 | 1 | 2 | 15 | 3 | 1 | 15 | 5 | 22 | 7 | 19 | 1 | 1 | 1 | 15 | 3 | 10 | 24 | 14 |  | 10 | 8 | 3 |  | 5 |  | 3 | 3 | 9 | 1 |  |
| raise | rejects | 30 | 26 | 2 | 8 | 23 |  | 3 | 1 | 32 | 9 |  | 10 | 2 | 14 |  | 30 | 9 | 3 | 11 | 56 | 3 | 28 | 54 | 16 | 3 | 16 | 12 | 2 | 41 | 2 |  | 9 | 13 | 83 | 5 |  |
| raise_from | rejects | 18 | 2 |  |  | 3 |  |  | 1 | 2 | 1 |  | 1 | 2 | 1 |  | 3 |  | 1 |  | 1 |  | 1 | 5 |  |  | 4 |  | 1 |  | 1 |  | 1 |  | 6 |  |  |
| try_else | rejects | 14 | 2 |  | 1 | 1 | 1 |  |  | 6 |  |  | 3 |  | 2 | 2 | 1 |  |  | 1 | 1 |  | 2 |  | 1 |  |  |  |  |  |  |  | 1 |  |  |  |  |
| raise_bare | rejects | 8 | 1 |  |  | 4 |  |  |  | 1 |  |  | 4 |  | 7 |  |  |  |  |  | 1 |  |  | 1 |  |  |  | 6 |  |  |  |  |  |  |  |  |  |
| finally | rejects | 6 |  |  |  | 1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 1 | 1 |  |  | 1 | 1 |  | 1 |  |  |  |  |  |  |
| def_*args | rejects | 18 | 2 |  | 4 | 11 |  |  |  | 2 | 2 |  | 1 | 1 | 1 | 1 | 10 | 1 |  |  | 1 |  |  | 3 | 10 |  |  |  |  |  |  |  | 1 | 3 |  | 2 | 1 |
| def_posonly | rejects | 16 | 1 |  | 7 |  | 1 | 1 |  | 2 | 1 |  | 10 | 8 | 12 |  | 5 | 3 |  | 2 | 4 | 1 | 4 |  | 12 |  |  |  |  |  |  |  |  |  |  |  |  |
| call_*args | rejects | 15 | 1 |  | 2 | 3 |  |  |  |  | 2 |  | 2 |  | 2 |  | 13 |  |  | 3 | 1 | 3 | 2 | 7 | 12 |  |  |  |  |  |  |  | 2 |  |  | 2 |  |
| def_**kwargs | rejects | 15 | 3 |  | 2 | 1 | 1 | 1 |  | 3 | 1 |  |  |  |  |  | 10 | 3 | 3 |  |  | 1 | 2 | 3 | 10 | 4 |  |  |  |  |  |  |  |  |  |  |  |
| call_**kwargs | rejects | 14 |  |  | 3 | 1 | 1 | 1 |  | 1 | 3 |  |  |  |  |  | 10 |  | 3 |  |  | 1 | 3 | 2 | 4 | 4 |  |  |  |  |  |  | 1 |  |  |  |  |
| star_in_display | rejects | 2 |  |  |  |  |  |  |  | 1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 1 |  |  |  |  |  |  |
| dict_unpack | rejects | 1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 3 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| dunder attribute other than __name__ | rejects | 29 | 5 |  | 16 | 3 | 12 | 10 | 9 | 19 | 30 |  | 2 | 5 | 2 | 4 | 54 | 2 | 1 | 10 | 3 | 5 | 38 | 132 | 94 | 1 | 3 | 7 |  |  | 8 | 2 | 25 | 4 |  |  | 2 |
| class-body assignment (class attribute) | rejects | 20 | 3 |  |  | 1 | 3 | 1 | 7 | 13 | 6 |  |  |  |  |  | 9 | 5 | 8 | 7 | 2 |  | 1 | 15 | 7 |  |  | 2 |  | 1 | 1 |  |  | 11 |  |  | 2 |
| special_method_not_init | rejects | 20 | 4 |  | 9 | 18 | 3 | 3 | 12 | 70 | 5 |  |  | 4 |  |  | 24 | 2 |  | 24 | 12 |  | 8 | 45 | 97 |  | 1 |  |  | 46 |  |  |  |  | 5 |  | 2 |
| class_with_base | rejects | 17 | 2 |  |  | 2 | 4 | 1 |  | 20 |  |  |  |  |  |  | 1 |  |  | 1 | 1 | 1 | 1 | 11 | 10 |  | 2 | 1 |  | 4 |  |  |  | 1 |  |  | 2 |
| method referenced as a value (approx.) | rejects | 11 | 36 |  |  |  |  |  |  |  | 9 |  |  |  |  |  | 1 |  |  | 28 | 2 |  |  | 45 | 6 |  |  | 2 |  | 2 | 3 |  |  |  | 16 |  |  |
| super() | rejects | 9 | 4 |  |  |  | 3 | 1 |  | 5 |  |  |  |  |  |  |  | 1 |  | 2 |  |  |  | 6 | 3 |  |  |  |  |  |  |  |  |  |  |  | 2 |
| decorator_other | rejects | 8 |  |  |  | 1 |  |  |  | 26 |  |  |  |  |  |  |  |  |  | 1 | 9 |  | 1 |  | 2 |  |  |  |  | 42 |  |  |  | 1 |  |  |  |
| decorator_property | rejects | 8 |  |  |  |  |  |  |  |  | 7 |  |  |  |  |  | 4 |  |  | 2 | 5 |  |  | 5 | 1 |  |  |  |  | 8 |  |  |  |  | 2 |  |  |
| decorator_classmethod | rejects | 7 |  |  |  | 1 |  |  |  | 18 |  |  |  |  |  |  |  | 1 |  | 4 | 1 |  |  | 10 | 5 |  |  |  |  |  |  |  |  |  |  |  |  |
| class_decorator | rejects | 3 |  |  |  |  |  |  |  |  |  |  |  | 2 |  |  |  |  |  |  |  |  |  | 1 |  |  |  |  |  |  |  |  |  | 2 |  |  |  |
| class_multi_base | rejects | 2 |  |  |  |  |  |  |  | 5 |  |  |  |  |  |  |  |  |  |  |  |  |  | 3 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| decorator_wraps | rejects | 2 |  |  |  |  |  |  |  |  | 1 |  |  |  |  |  | 1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| decorator_staticmethod | rejects | 1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 3 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| import_in_function | rejects | 19 | 6 |  | 1 | 4 |  |  |  | 4 | 2 |  | 4 | 1 | 2 |  | 5 | 3 |  | 1 |  |  | 3 | 1 |  | 1 |  |  |  |  | 1 |  | 1 | 5 | 5 | 1 |  |
| import_in_try/if | rejects | 15 |  | 1 | 2 | 13 | 2 |  |  |  | 2 | 1 | 2 |  | 13 | 2 | 4 |  |  |  | 1 |  |  |  | 6 |  | 1 | 3 | 1 |  |  |  |  |  |  |  |  |
| relative_import | rejects | 4 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 2 |  |  |  |  |  |  |  | 2 | 1 | 3 |  |
| module___getattr__ | rejects | 3 |  |  |  |  |  |  |  | 1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 1 |  |  |  |  |  |  |  | 1 |  |  |  |
| nested_def | rejects | 18 |  |  | 4 | 6 |  |  | 1 |  | 2 |  | 1 |  | 2 |  | 14 | 2 |  | 2 | 8 |  | 5 | 2 | 5 |  |  | 7 | 2 |  | 2 |  |  |  | 2 | 3 |  |
| generator_def | rejects | 10 |  |  |  | 4 |  |  | 1 | 9 | 2 |  |  |  |  | 1 |  |  |  |  | 2 |  | 1 | 4 | 5 |  |  | 4 |  |  |  |  |  |  |  |  |  |
| yield_from | rejects | 7 |  |  |  | 1 |  |  |  | 1 |  |  |  |  |  | 2 |  |  |  |  |  |  | 2 | 2 | 1 |  |  | 6 |  |  |  |  |  |  |  |  |  |
| nonlocal | rejects | 6 |  |  |  |  |  |  |  |  | 1 |  |  |  |  |  | 6 |  |  |  | 3 |  |  | 1 |  |  |  | 1 |  |  |  |  |  |  |  | 1 |  |
| global | rejects | 4 | 1 |  |  |  |  |  |  |  |  |  | 1 |  | 1 |  |  |  |  |  |  |  | 1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| with | rejects | 2 |  |  |  | 2 |  |  |  |  |  |  |  |  |  |  | 4 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| __slots__ | rejects | 10 |  |  | 3 | 1 | 1 |  |  | 27 |  |  |  |  |  |  | 3 |  |  | 1 | 1 |  | 3 |  | 1 |  |  |  |  | 5 |  |  |  |  |  |  |  |
| class_keywords(metaclass=) | rejects | 4 |  |  |  |  | 1 |  |  | 9 |  |  |  |  |  |  |  |  |  |  |  |  |  | 3 |  |  |  |  |  | 1 |  |  |  |  |  |  |  |
| is_non_None | rejects | 24 | 1 |  | 5 | 2 |  | 2 | 2 | 25 | 6 |  | 3 |  | 3 | 2 | 23 | 4 | 1 | 5 | 8 | 2 | 41 | 37 | 6 |  |  | 8 |  |  |  |  | 5 | 6 | 19 | 42 |  |
| type() other than type(x).__name__ | rejects | 14 | 1 |  | 1 | 4 |  | 2 |  | 25 | 32 |  |  |  |  |  |  |  | 1 | 7 | 1 | 3 |  |  | 7 |  |  |  |  |  | 2 |  | 3 | 4 |  |  |  |
| call of an attribute named compile/eval/exec (re.compile) | rejects | 11 |  |  |  |  |  |  |  |  |  |  | 2 |  | 2 |  |  | 1 | 3 | 3 |  |  | 1 |  |  |  | 3 | 3 | 1 |  |  |  |  | 4 |  | 1 |  |
| loop_else | rejects | 11 |  |  | 1 |  |  |  |  | 1 |  | 1 |  |  | 1 |  | 2 |  | 1 |  |  | 1 |  | 2 |  |  |  |  |  |  |  |  | 1 |  | 2 | 2 |  |
| bytes_literal | rejects | 8 |  |  |  | 1 |  |  |  | 1 |  |  | 22 |  | 42 |  |  |  |  |  |  |  |  |  |  |  |  | 1 |  |  |  |  |  | 1 |  | 4 | 1 |
| del_name | rejects | 8 |  |  |  | 10 |  |  |  | 4 | 7 |  |  |  |  |  | 1 |  | 4 |  | 10 | 3 |  |  |  |  |  | 4 |  |  |  |  |  |  |  |  |  |
| str.format() | rejects | 6 |  |  |  | 2 |  |  |  | 1 |  |  |  |  |  |  | 1 | 1 |  |  |  |  |  |  |  |  | 2 | 3 |  |  |  |  |  |  |  |  |  |
| ** | rejects | 5 | 7 |  | 1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 19 | 17 |  |  | 7 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| slice_assign | rejects | 5 |  |  |  |  |  |  |  |  | 1 |  |  |  |  |  | 2 |  |  |  |  |  |  |  | 2 |  |  |  |  |  |  |  |  |  | 1 | 1 |  |
| int methods (bit_length/to_bytes/from_bytes) | rejects | 4 | 5 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 2 |  |  | 7 |  |  |  |  |  |  |  |  |  |  |  | 1 |  |
| slice_del | rejects | 3 |  |  |  |  |  |  |  |  |  |  |  |  | 1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 1 |  | 1 |
| walrus | rejects | 3 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 2 | 2 |  | 2 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| async_def | rejects | 2 |  |  |  |  |  |  | 7 | 2 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| lazy_import | rejects | 2 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 2 |  | 2 |  |  |  |  |  |  |  |  |  |  |  |  |
| @ | rejects | 1 |  |  | 1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| await | rejects | 1 |  |  |  |  |  |  |  | 2 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| big_int_literal | rejects | 1 | 1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| ellipsis | rejects | 1 |  |  |  |  |  |  |  | 1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| match | rejects | 1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 3 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builtins not supported by canopy (all names) | rejects | 28 | 7 |  | 4 | 14 |  | 1 | 3 | 26 | 2 |  | 14 | 2 | 20 | 10 | 13 | 2 | 3 | 12 | 11 | 14 | 3 | 4 | 18 | 2 |  | 3 |  | 2 | 3 |  | 5 | 6 | 1 | 13 |  |
| def | accepts | 34 | 39 | 4 | 69 | 69 | 11 | 8 | 31 | 115 | 34 | 13 | 19 | 22 | 28 | 17 | 77 | 21 | 14 | 49 | 81 | 10 | 56 | 97 | 198 | 6 | 9 | 14 | 3 | 56 | 19 |  | 13 | 17 | 38 | 20 | 4 |
| __all__ | accepts | 27 | 1 |  | 1 | 1 |  |  | 1 | 1 | 1 |  | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |  | 1 | 1 | 1 | 1 | 1 | 1 |  |  |  |
| class | accepts | 25 | 2 |  | 3 | 4 | 5 | 1 | 1 | 28 | 3 |  |  | 2 |  |  | 7 | 3 | 1 | 1 | 2 | 1 | 8 | 18 | 10 |  | 2 | 1 |  | 5 | 1 |  |  | 3 | 3 |  | 2 |
| in/not in | accepts | 25 | 4 |  | 1 | 8 |  | 5 | 2 | 10 | 1 |  | 4 |  | 19 |  | 16 | 1 | 1 | 5 | 3 | 4 | 16 | 64 | 17 |  | 8 | 3 |  |  | 4 |  | 5 |  | 36 | 18 | 1 |
| method | accepts | 24 | 34 |  | 12 | 26 | 9 | 7 | 30 | 108 | 21 |  |  | 4 |  |  | 31 | 18 | 9 | 44 | 26 |  | 15 | 73 | 191 |  | 5 | 4 |  | 56 | 15 |  |  | 2 | 27 |  | 3 |
| f-string | accepts | 23 | 6 |  | 2 | 6 | 3 |  | 3 | 1 |  |  | 1 | 2 |  | 21 | 1 | 1 | 5 | 14 | 1 | 45 | 5 | 21 | 2 |  | 5 |  |  | 3 |  | 2 | 1 |  | 2 |  |
| slice_expr | accepts | 21 |  |  |  | 9 |  |  |  | 3 | 1 |  | 20 | 5 | 31 |  | 9 | 2 | 5 | 9 | 2 |  | 2 | 11 | 8 |  | 11 |  | 6 |  | 10 |  |  | 1 | 19 | 20 | 5 |
| def_kwonly | accepts | 18 | 2 | 4 |  | 2 |  |  |  |  |  |  | 1 |  | 2 | 1 |  |  | 1 |  | 7 | 1 | 6 | 6 | 1 | 4 | 1 | 1 |  |  | 1 |  |  | 3 |  | 1 |  |
| %-format | accepts | 17 | 2 |  | 8 | 6 |  |  |  |  |  |  |  |  | 1 |  |  | 1 | 4 | 8 |  | 2 |  | 88 | 2 |  | 1 |  |  |  | 6 |  | 4 | 3 | 35 | 9 | 2 |
| listcomp | accepts | 17 | 4 |  |  | 1 |  |  |  | 1 | 1 |  | 3 |  | 5 | 8 | 9 |  | 3 |  | 6 | 2 | 18 | 12 | 1 |  |  |  |  |  | 1 |  |  |  |  | 1 | 1 |
| genexp | accepts | 15 | 1 |  | 3 | 3 |  | 1 | 7 | 6 |  |  |  |  | 1 |  | 3 |  | 1 | 2 | 13 |  | 13 | 7 | 4 |  |  |  |  |  |  |  |  |  |  | 3 |  |
| << | accepts | 10 | 2 |  | 1 | 1 |  |  |  | 4 |  |  |  |  |  |  |  |  |  | 1 | 4 |  |  |  |  |  | 1 |  |  |  |  |  | 1 |  | 1 | 1 |  |
| assert | accepts | 10 | 1 |  |  | 1 |  | 1 |  |  |  |  |  |  |  |  |  |  |  |  | 4 |  | 1 |  |  |  |  |  |  |  | 1 |  | 1 | 1 | 3 | 7 |  |
| star_import | accepts | 10 |  | 1 | 1 | 2 |  |  |  |  | 1 | 1 | 1 |  | 1 | 1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 1 | 1 |  |
| chained_compare | accepts | 6 | 2 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 1 | 1 |  |  | 3 |  |  | 2 |  |  |  |  |  | 1 |  |  |  |  |
| lambda | accepts | 6 |  |  |  |  |  |  |  | 1 | 2 |  |  |  |  |  | 3 |  |  |  | 25 |  |  | 5 | 1 |  |  |  |  |  |  |  |  |  |  |  |  |
| dictcomp | accepts | 5 |  |  |  | 1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 3 | 1 |  |  |  |  |  |  |  |  |  | 1 |  |  | 1 |
| setcomp | accepts | 4 |  |  |  |  |  | 1 |  |  |  |  | 1 |  | 5 |  | 1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| __main__ guard | accepts | 3 | 1 |  |  |  |  |  |  |  |  |  |  |  |  |  | 1 |  |  | 1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| def_annotated | accepts | 3 | 3 |  |  |  |  |  |  |  | 1 |  |  |  |  |  |  |  |  |  |  | 5 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| ann_assign | accepts | 1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| star_unpack_target | accepts | 1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 6 |  |  |  |

The `class_with_base`, `def_*args` and similar rows count syntax; the probe says canopy rejects each at the first use.

Unsupported builtin names (probe: `_x = <name>` answers "the builtin '<name>' is not supported yet"), with the files that use
them and the number of uses in each. Names canopy knows and that did not trigger that message: `abs bool chr delattr dict
enumerate float frozenset getattr globals hasattr int isinstance len list max min ord print range repr reversed set setattr
sorted str sum tuple type zip`. `super`, `property`, `staticmethod`, `classmethod`, `object`, `issubclass`, `eval`, `exec`
are covered by their own rows (decorators, `super()`, inheritance) and left out here.

| builtin | files | uses by file |
|---|---|---|
| map | 15 | random(1), operator(4), os(1), _weakrefset(3), posixpath(1), genericpath(1), ntpath(1), heapq(2), functools(1), string(1), textwrap(2), statistics(4), dataclasses(1), collections(6), re._compiler(5) |
| bytes | 10 | random(4), os(10), _collections_abc(2), posixpath(13), genericpath(1), ntpath(18), copy(2), dataclasses(1), json(1), re._compiler(1) |
| any | 8 | _py_abc(1), _collections_abc(1), ntpath(1), functools(1), textwrap(1), enum(1), collections(1), re._compiler(2) |
| iter | 7 | os(1), _collections_abc(15), heapq(8), functools(2), statistics(4), collections(3), re(2) |
| complex | 6 | fractions(3), copy(2), dataclasses(1), collections(1), numbers(2), copyreg(3) |
| bytearray | 5 | random(2), _collections_abc(3), copy(1), json(1), re._compiler(3) |
| callable | 5 | types(1), functools(6), enum(1), copyreg(2), re(1) |
| hash | 5 | _collections_abc(1), fractions(2), statistics(1), enum(1), collections(1) |
| next | 5 | _collections_abc(2), types(1), functools(2), statistics(1), re(2) |
| id | 3 | copy(8), json.encoder(3), reprlib(3) |
| slice | 3 | copy(1), collections(1), re._parser(1) |
| all | 2 | functools(1), collections(4) |
| divmod | 2 | fractions(4), statistics(1) |
| memoryview | 2 | _collections_abc(2), re._compiler(1) |
| ascii, bin, dir, hex, open, pow, round, vars | 1 each | string(1), re._compiler(1), enum(1), re(1), os(2), fractions(1), fractions(2), collections(1) |

## 6. Features ranked by how many files they block

"blocks" is defined in section 2. Columns: files blocked among all 35, among the 13 files of the `random.py` closure, and whether
`random.py` itself uses it (●). The group is the piece of work from section 7 the feature belongs to. Natives are
not in this ranking (section 4).

| # | feature | group | all 35 | closure 13 | random.py |
|---|---|---|---|---|---|
| 1 | try | F1 | 31 | 13 | ● |
| 2 | raise | F1 | 30 | 11 | ● |
| 3 | dunder attribute other than `__name__` | F5 | 29 | 11 | ● |
| 4 | `is` between objects (not `None`) | F11 | 24 | 9 | ● |
| 5 | class-body assignment (class attribute) | F5 | 20 | 7 | ● |
| 6 | special methods other than `__init__` | F5 | 20 | 9 | ● |
| 7 | import inside a function | F7 | 19 | 8 | ● |
| 8 | `def f(*args)` | F2 | 18 | 8 | ● |
| 9 | nested `def` (closure) | F8 | 18 | 6 | |
| 10 | `raise X from Y` | F1 | 18 | 8 | ● |
| 11 | inheritance (`class A(B)`) | F5 | 17 | 5 | ● |
| 12 | positional-only parameters (`/`) | F2 | 16 | 9 | ● |
| 13 | builtin `map` | F3 | 15 | 7 | ● |
| 14 | call with `*args` | F2 | 15 | 6 | ● |
| 15 | `def f(**kwargs)` | F2 | 15 | 7 | ● |
| 16 | import inside `try`/`if` | F7 | 15 | 8 | |
| 17 | call with `**kwargs` | F2 | 14 | 6 | |
| 18 | `try`/`except`/`else` | F1 | 14 | 7 | ● |
| 19 | `type(x)` other than `.__name__` | F5 | 14 | 6 | ● |
| 20 | attribute or method named `compile`/`eval`/`exec` (`re.compile`) | F11 | 11 | 2 | |
| 21 | `for ... else`, `while ... else` | F11 | 11 | 4 | |
| 22 | method referenced as a value (`seed = _inst.seed`) | F5 | 11 | 2 | ● |
| 23 | `__slots__` | F10 | 10 | 4 | |
| 24 | builtin `bytes` | F4 | 10 | 6 | ● |
| 25 | generator function (`yield`) | F9 | 10 | 4 | |
| 26 | `super()` | F5 | 9 | 4 | ● |
| 27 | builtin `any` | F3 | 8 | 3 | |
| 28 | bytes literal | F4 | 8 | 4 | |
| 29 | decorator other than the named ones | F6 | 8 | 2 | |
| 30 | `@property` | F6 | 8 | 1 | |
| 31 | `del name` | F11 | 8 | 3 | |
| 32 | bare `raise` | F1 | 8 | 5 | ● |
| 33 | builtin `iter` | F3 | 7 | 2 | |
| 34 | `@classmethod` | F6 | 7 | 2 | |
| 35 | `yield from` | F9 | 7 | 2 | |
| 36 | builtin `complex` | F3 | 6 | 0 | |
| 37 | `finally` | F1 | 6 | 1 | |
| 38 | `nonlocal` | F8 | 6 | 1 | |
| 39 | `str.format()` | F11 | 6 | 2 | |
| 40 | `**` with a non-literal exponent or float operand | F11 | 5 | 2 | ● |
| 41 | builtin `bytearray` | F4 | 5 | 2 | ● |
| 42 | builtin `callable` | F3 | 5 | 1 | |
| 43 | builtin `hash` | F3 | 5 | 1 | |
| 44 | builtin `next` | F3 | 5 | 2 | |
| 45 | slice assignment | F11 | 5 | 1 | |
| 46 | `metaclass=` | F10 | 4 | 2 | |
| 47 | `global` | F8 | 4 | 3 | ● |
| 48 | `int.bit_length` / `to_bytes` / `from_bytes` | F13 | 4 | 1 | ● |
| 49 | relative import | F7 | 4 | 0 | |
| 50 | builtin `id` | F3 | 3 | 0 | |
| 51 | builtin `slice` | F3 | 3 | 0 | |
| 52 | class decorator | F6 | 3 | 1 | |
| 53 | module `__getattr__` | F7 | 3 | 1 | |
| 54 | slice deletion | F11 | 3 | 1 | |
| 55 | walrus `:=` | F11 | 3 | 0 | |
| 56 | `async def` | F12 | 2 | 2 | |
| 57 | builtin `all` | F3 | 2 | 0 | |
| 58 | builtin `divmod` | F3 | 2 | 0 | |
| 59 | builtin `memoryview` | F4 | 2 | 1 | |
| 60 | multiple inheritance | F5 | 2 | 1 | |
| 61 | `functools.wraps` | F6 | 2 | 1 | |
| 62 | `lazy import` (3.15 syntax) | F12 | 2 | 0 | |
| 63 | `[0, *x]` starred display | F2 | 2 | 1 | |
| 64 | `with` | F9 | 2 | 1 | |
| 65 | `@` operator | F11 | 1 | 1 | |
| 66 | `await` | F12 | 1 | 1 | |
| 67 | integer literal beyond int64 | F13 | 1 | 1 | ● |
| 68 | builtins `ascii`, `bin`, `dir`, `hex`, `pow`, `round`, `vars` (1 file each) | F3 | 1 each | 0 | |
| 69 | builtin `open` | F3 | 1 | 1 | |
| 70 | `@staticmethod` | F6 | 1 | 0 | |
| 71 | `{**d}` | F2 | 1 | 0 | |
| 72 | `...` (Ellipsis) | F11 | 1 | 1 | |
| 73 | `match` | F11 | 1 | 0 | |

`random.py` itself uses 25 of these (● column; the builtin row for `bytes`/`bytearray` counts `isinstance(a, (str, bytes,
bytearray))`). Counting features, not rows: 79 distinct blocking features across all 35 files, 61 in the closure, 25 in
`random.py`, 18 outside the closure.

## 7. Proposed milestones

### 7.1 The groups

Each group is one piece of compiler work. The features in it are the ones counted in sections 5 and 6.

| group | features | files blocked (of 35) | closure files (of 13) |
|---|---|---|---|
| F1 exceptions | `try`, `except`, `else`, `finally`, `raise`, `raise ... from`, bare `raise` | 33 | 13 |
| F2 star-args and signatures | `*args`, `**kwargs` in `def` and in calls, positional-only `/`, `[*x]`, `{**d}` | 26 | 10 |
| F3 other builtins | `map any all iter next callable hash id complex divmod slice ascii bin dir hex open pow round vars` | 27 | 10 |
| F4 bytes type | bytes literals, `bytes`, `bytearray`, `memoryview` | 13 | 6 |
| F5 class core | inheritance, multiple inheritance, `super()`, special methods beyond `__init__`, class attributes, methods as values, dunder attributes, `type(x)` | 31 | 11 |
| F6 decorators | `property`, `classmethod`, `staticmethod`, `wraps`, other function and class decorators | 14 | 4 |
| F7 imports | import in function, import in `try`/`if`, relative imports, module `__getattr__` | 28 | 11 |
| F8 closures | nested `def`, `nonlocal`, `global` | 19 | 7 |
| F9 generators and `with` | `yield`, `yield from`, `with` | 11 | 4 |
| F10 metaclass and slots | `metaclass=`, `__slots__` | 11 | 4 |
| F11 misc syntax | `for/while ... else`, `del name`, slice assignment and deletion, walrus, `match`, `...`, `@`, `str.format()`, `is` between objects, `**` with a variable exponent, the `compile`/`eval`/`exec` name ban | 28 | 10 |
| F12 async and `lazy import` syntax | `async def`, `await`, `lazy import` | 4 | 2 |
| F13 ints beyond int64 and int methods | literal above int64, `bit_length`, `to_bytes`, `from_bytes` | 4 | 1 |

Both count columns come from the same 13-group run as the order in 7.2. `random.py` alone needs 9 of the 13 groups: F1, F2, F3,
F4, F5, F7, F8, F11 and F13; its closure needs all 13.

### 7.2 First milestone: `random.py` compiles unmodified

There is no shortcut: **the smallest feature set that compiles `random.py` unmodified is all 13 groups, 61 features**,
because the closure needs them (section 1). `random.py` alone needs 25 features in F1, F2, F3, F4, F5, F7, F8, F11 and
F13. The closure adds 36 more: `@`, `__slots__`, `async def`, `await`, `any`, `callable`, `hash`, `iter`, `memoryview`,
`next`, `open`, bytes literals, `re.compile`-style names, `**kwargs` calls, class decorators, `metaclass=`, multiple
inheritance, `classmethod`, other decorators, `property`, `wraps`, `del name`, `...`, `finally`, generators, `import`
inside `try`/`if`, `for ... else`, module `__getattr__`, nested `def`, `nonlocal`, slice assignment and deletion, `[*x]`,
`str.format()`, `with`, `yield from`.

Order that unlocks files as early as possible. Each row adds one group; "files" counts files whose blocking features are all
implemented. Language features only: native cores, the `eval`/`exec` ban in `dataclasses` and `collections.namedtuple`, and
everything in section 10 still apply.

| step | add | files compiling (of 35) | closure files (of 13) | newly compiling |
|---|---|---|---|---|
| 1 | F1 exceptions | 0 | 0 | |
| 2 | F7 imports | 1 | 1 | bisect |
| 3 | F11 misc syntax | 2 | 2 | stat |
| 4 | F5 class core | 4 | 2 | json.decoder, keyword |
| 5 | F2 star-args and signatures | 4 | 2 | |
| 6 | F3 other builtins | 7 | 3 | _py_abc, textwrap, copyreg |
| 7 | F10 metaclass and slots | 8 | 4 | abc |
| 8 | F8 closures | 11 | 5 | operator, json.scanner, reprlib |
| 9 | F4 bytes type | 16 | 7 | posixpath, ntpath, copy, json, re._constants |
| 10 | F6 decorators | 22 | 8 | genericpath, string, fractions, numbers, re, re._parser |
| 11 | F9 generators and `with` | 27 | 10 | os, _weakrefset, heapq, functools, json.encoder |
| 12 | F12 async and `lazy import` syntax | 31 | 12 | _collections_abc, types, dataclasses, collections |
| 13 | F13 ints beyond int64 and int methods | 35 | 13 | random, statistics, enum, re._compiler |

Caveats on this order: it was found by trying every ordering of the 13 groups and keeping the one with the largest area under
the unlock curve (closure files weighted 100 times); it ignores dependencies between groups. In practice F1 needs F5
(exceptions are classes: `except ValueError`, `raise X from Y`) and F9's `with` needs F1, so steps 1 and 4 are one piece
of work. Steps 12 and 13 carry the files that need them last only because few files use them: `async def` is needed by
`_collections_abc` and `types` (which `random.py` pulls in), so it cannot be skipped.

Native cores, in parallel with the language work (no language dependency): `_random` first, then `itertools` (`accumulate`,
`repeat`), `errno`, `sys` beyond `argv`, `builtins`, `posix`, and `_abc` or `_weakref` (section 4.2). Without `_random` and
`itertools`, `random.py` compiles but cannot link.

### 7.3 Second milestone: what unlocks the other files

Once the 61 closure features exist, 22 files are left (the closure is done). 6 need nothing more (`heapq`, `textwrap`,
`json.decoder`, `json.scanner`, `keyword`, `re._constants`). The remaining 16 need these 18 features; files that need each
one (all other blockers already gone):

| feature | files it leaves blocked |
|---|---|
| builtin `complex` | fractions, copy, dataclasses, collections, numbers, copyreg |
| relative import (packages) | json, re, re._parser, re._compiler |
| builtin `id` | copy, json.encoder, reprlib |
| builtin `slice` | copy, collections, re._parser |
| walrus `:=` | fractions, statistics, dataclasses |
| builtin `all` | functools, collections |
| builtin `divmod` | fractions, statistics |
| `lazy import` | dataclasses, collections |
| `ascii`, `bin`, `dir`, `hex`, `pow`, `round`, `vars` | string; re._compiler; enum; re; fractions; fractions; collections |
| `@staticmethod` | enum |
| `{**d}` | functools |
| `match` | dataclasses |

Order by files freed: builtins batch (`complex`, `id`, `slice`, `all`, `divmod`, the seven singles), then relative imports,
then walrus, then `lazy import`/`match`/`{**d}`/`@staticmethod`. After that, `dataclasses` and `collections` still cannot
compile because of `exec`/`eval` (section 8, decision 2).

## 8. Decisions only the person can make

1. **Which Lib to compile.** This machine's `python3` is 3.15.3 and its `Lib/` uses `lazy import`, which canopy's 3.12 parser rejects (`dataclasses.py:8`, `collections/__init__.py:35`). Compile the 3.15 Lib (add `lazy import` to the parser, F12) or pin a 3.12 Lib (no `lazy import`; other files differ).
2. **`dataclasses` and `collections.namedtuple`.** `dataclasses.py:499` runs `exec(txt, self.globals, ns)` and `collections/__init__.py:447` runs `__new__ = eval(code, namespace)`. canopy bans `eval`/`exec`/`compile` "for good" (`docs/GAPS.md`). Under the stdlib rule these two files can never compile unmodified. Either narrow the ban, or accept that these two stay out.
3. **Function-level and conditional imports.** `random.py` imports `statistics`, `time`, `argparse`, `hashlib`, `_sha2` and `warnings` inside functions. If canopy resolves every import at compile time, the import-time closure of `statistics` alone is 38 files (30,567 lines, `_pydecimal` included; 13 of them are already in the `random.py` closure), and `os.py` needs `'posix' in sys.builtin_module_names` folded at compile time, otherwise its `nt` branch imports a module that does not exist on this machine (`nt` was not found) and is a compile error. If imports resolve when the function runs, canopy needs exceptions first (`ModuleNotFoundError`). This choice moves the size of milestone 1 more than any single feature.
4. **`_abc` native or `_py_abc` compiled.** The native `_abc` is C in CPython, so the rule allows it; it removes `_py_abc`, `_weakrefset`, `types` and the `_weakref` core from the closure and does not remove the need for metaclasses.

## 9. Effort notes

Rough, from reading how the code is built, not measured. S is days, M is weeks, L is months, for one person who knows the code.
Sources: `docs/DESIGN.md` (sections named) and searches of `runtime/` this turn.

| group | effort | why, from the code |
|---|---|---|
| F1 exceptions | L | `rt_fail` is `_Noreturn`: it flushes stdout, prints `Name: msg` and calls `exit(1)` (`runtime/rt.h:44`, `rt.c:155`), and a search of `runtime/` found no `setjmp`/`longjmp`. Emitted C functions return raw `rt_int`/`rt_float` (DESIGN "Names in the generated C"), so unwinding needs either a handler stack with `setjmp`/`longjmp` or an error status checked after every call. Needs exception classes (F5), `except` matching on the hierarchy, and `finally` across `return`/`break`/`continue` |
| F5 class core | L | a class is a fixed `struct cls_<Name>` with direct C calls and no bases (DESIGN M2.3). Needs layout inheritance, virtual dispatch (the function-pointer slots `cls_<Name>.slots[k]` used for patched methods are a start), an MRO for multiple inheritance, `super()`, dispatch of the many special methods these files define (the `special_method_not_init` row) from the generic `rt_val_*` operations, class attributes, and subclassing a native class (`_random.Random`). Bound methods exist in the runtime (`RT_T_BOUND`) but the checker rejects methods as values ("methods cannot be used as values"), so that part is small |
| F9 generators and `with` | L | generator expressions are evaluated eagerly today (`docs/GAPS.md`); real generators need suspendable frames (a state-machine transform in the emitter, or stackful coroutines). `with` needs F1 |
| F13 ints beyond int64 | L | `rt_int` is `int64_t` throughout the runtime (DESIGN "C types"); needs an arbitrary-precision int type with overflow promotion in every arithmetic path. `random.py` needs it for `getrandbits(k)` with k above 63, `randbytes`, `seed(str)`, and the literal `0xFFFFFFFFFFFFFFFF` |
| F10 metaclass and slots | L | `class ABCMeta(type)` needs `type` as a class, `type.__new__`, and `isinstance`/`issubclass` hooks (`__instancecheck__`, `__subclasscheck__`). Accepting `__slots__` is cheap; the metaclass is the cost |
| F8 closures | M | lambdas are compiled as module-level functions whose free names must be module-level or builtins, otherwise "closures are not supported" (DESIGN M2.6); `rt_func` has no environment pointer. Needs cells for captured variables, `nonlocal` and `global` |
| F7 imports | M | `src/modules.odin` (481 lines) and `src/modules_load.odin` (863) flatten user modules next to the main file with name mangling (DESIGN M4). Needs a `Lib` search path, packages, relative imports, function-level and conditional imports (decision 3), `from x import *` from stdlib modules, and `collections/__init__.py:32` assigns to `sys.modules` |
| F2 star-args | M | the dynamic calling convention exists (`rt_func` thunks taking `rt_val *args, nargs`; binding in `src/callbind.odin`, 262 lines, and `callbind_defaults.odin`, 142). `*args` is tuple packing; `**kwargs` needs a dict and keyword transport through thunks, which is rejected today for calls through function values (`docs/GAPS.md`). Positional-only `/` is small |
| F4 bytes type | M | a new runtime type with its tag, literals, methods and `int.to_bytes`/`from_bytes`; `os`, `posixpath` and `ntpath` branch on `str`/`bytes` everywhere |
| F6 decorators | M | needs functions, methods and classes as values (functions as values exist, DESIGN M2.6; methods and classes do not), attribute assignment on functions (`__wrapped__`; "attributes of functions" is a gap), and `property`/`classmethod`/`staticmethod` as descriptors |
| F3 other builtins | S each | about 19 names; `map`, `iter`, `next`, `any`, `all` need real iterator objects, which ties them to F9 |
| F11 misc syntax | S each | `for/while else`, `del name`, slice assignment and deletion, walrus, `@`, `...` and `is` between objects are parser and emitter work. `str.format()` is M (the format-spec code for f-strings exists, DESIGN M3.6). `**` with a variable exponent needs a value-typed result. The `compile`/`eval`/`exec` check should match the builtin, not the token (S) |
| F12 async and `lazy import` syntax | S to M | `async def` and `await` only have to compile (`_collections_abc` and `types` define the classes and never run them); running coroutines would be L. `lazy import` is S if treated as a plain import, which changes when the import runs |
| native `_random` | S to M | Mersenne Twister, `init_by_array` seeding, `random()`, `getrandbits`, `getstate`/`setstate`; seeding with a value above int64 needs F13 |
| native `itertools` | S to M | `accumulate` and `repeat` first, the rest as files need them |
| native `posix`, `sys`, `errno`, `builtins` | M | `posix` is the large one; a subset is enough if `os.py`'s `_exists` probing tolerates missing names (not checked) |
| native `_sre` | L | regex engine, needed once `re` is on the list (textwrap, fractions, json, dataclasses, enum, string) |

## 10. What was not checked

* **Behavior** was compared with `python3` only for the `heapq` excerpt and `2 ** 70`. "accepts" in section 5 means the compile
  succeeded.
* **canopy stops at the first error**, so the blocking sets are lower bounds. Not probed: type-checker limits on whole files
  (inference, `[-Wannotation]` warnings), execution-order and undefined-name rules, builtin-type method coverage (only the
  three int methods were probed; `str`, `list`, `dict` methods used by the files were not), `from x import y as z` alias forms of
  `math` names, and attribute-level use of `sys`.
* **Function-level imports were not followed** (sections 2 and 8, decision 3). `random.py` has six (section 5).
* **Windows-only code** (`ntpath`, `nt`, `_winapi`) is in the closure only because the walk follows `if` branches.
* **How much of `posix`** the import of `os` and `posixpath` really needs at run time.
* **Other Python versions.** Only 3.15.3 was read. 3.12's `Lib/` differs (no `lazy import`, other files).
* **The effort column** in section 9 is judgement from the code structure, not a measurement.
* **`random.py` semantics**: whether the `random` module would match `python3` after it compiles (`seed`, `getstate`, big
  seeds) is not checked; it depends on F13 and the `_random` core.

## 11. Re-run after F7 (imports)

Measured with the method of section 3: the first `error:` line of `canopy --emit-c` on a lone copy of each file in an empty folder
(through `tests/limits.py` `run_limited`). **before** = a canopy built from the head just before F7 (including the work of other tasks
that were already committed), **after** = a canopy built from the head with F7. A lone copy lives outside `Lib/`, so an import of a C
module under `try: ... except ImportError:` in it is not a CPython-Lib fallback (that rule applies to files found in `Lib/`; `import bisect`
from a program compiles and matches python3, `tests/multi/bisect_lib`). A path in the "after" column is a file that the copy imports.

| file | before F7 | after F7 |
|---|---|---|
| `random` | 150:43 integer literal does not fit in 64 bits | 274:5 class-body assignment cannot use the class-body name `_randbelow_with_getrandbits` |
| `bisect` | 112:5 import only at the top level | 112:5 `_bisect` is a C module with no core (lone copy outside `Lib`; from `Lib` it compiles) |
| `operator` | 118:14 operator `@` | 22:1 `import builtins`: C module, no core |
| `os` | 79:9 `del` of a plain name | 117:5 nested function definition (`os.py`) |
| `abc` | 92:5 nested classes | 92:5 nested classes |
| `_py_abc` | 35:47 positional-only `/` | `_weakrefset.py` 30:17 `yield` |
| `_weakrefset` | 15:9 nested functions | 30:17 `yield` |
| `_collections_abc` | 39:21 `...` | 68:28 bytes literal |
| `types` | 15:5 nested functions | 15:5 function definition not at module level or in a function |
| `stat` | 168:9 `for ... else` | 225:5 `_stat` is a C module, no core |
| `posixpath` | 45:16 bytes literal | 45:16 bytes literal |
| `genericpath` | 85:23 positional-only `/` | 206:1 decorators |
| `ntpath` | 36:16 bytes literal | 36:16 bytes literal |
| `heapq` | 330:11 star parameters | 374:21 `yield` |
| `functools` | 208:5 nested classes | 208:5 nested classes |
| `string` | 82:5 decorators | 82:5 decorators |
| `textwrap` | 78:21 `compile` banned | 77:5 class-body assignment uses the class-body name `whitespace` |
| `fractions` | 23:1 decorators | 23:1 decorators |
| `statistics` | 243:5 nested functions | 247:17 `yield` |
| `copy` | 100:34 star arguments | `types.py` 15:5 function definition |
| `dataclasses` | 8:6 invalid syntax (`lazy import`) | 8:6 invalid syntax (`lazy import`) |
| `enum` | 106:5 nested functions | 124:9 `yield` |
| `collections` | 35:6 invalid syntax (`lazy from`) | 35:6 invalid syntax (`lazy from`) |
| `json` | 121:40 star parameters | `codecs.py` 44:12 bytes literal |
| `json.decoder` | 53:16 `compile` banned | `re/__init__.py` 141:1 decorators |
| `json.encoder` | 18:13 `compile` banned | 20:23 bytes literal |
| `json.scanner` | 11:16 `compile` banned | `re/__init__.py` 141:1 decorators |
| `numbers` | 37:13 `metaclass=` | 37:13 `metaclass=` |
| `reprlib` | 12:5 nested functions | 5:1 `import builtins`: C module, no core |
| `keyword` | 64:13 dunder attribute | 64:13 dunder attribute |
| `copyreg` | 63:5 `for ... else` | `operator.py` 22:1 `import builtins` |
| `re` | 141:1 decorators | 141:1 decorators |
| `re._parser` | 83:5 decorators | 83:5 decorators |
| `re._compiler` | 296:32 bytes literal | 296:32 bytes literal |
| `re._constants` | 46:27 bytes literal | 46:27 bytes literal |

All 35 still fail on a lone copy. Import errors (a missing `lazy import`, `builtins`, `_stat`, `_bisect`) are now reported as import errors where the
imported module is the blocker. `builtins` is C in CPython and has no core yet (`docs/GAPS.md`).
