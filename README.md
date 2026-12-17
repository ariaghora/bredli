# canopy

A compiler from a typed Python subset to C. The design is in `docs/DESIGN.md`.
Known gaps are listed in `docs/GAPS.md`.

## Build and install

One command, from any directory (it needs `odin` and a C compiler, and installs to `/usr/local/bin/canopy`):

```
sh install.sh
```

Options:

- `--prefix DIR` (or the `PREFIX` environment variable) installs to `DIR/bin/canopy` instead.
- `--uninstall` removes the installed binary.
- `--help` prints the usage.

The script builds in a temporary directory and leaves the repository untouched. It uses `sudo` only when the destination is not writable, and says so first. It finishes by compiling and running a small program with the installed binary and comparing the output with `python3`.

The binary embeds a snapshot of `runtime/`, so run the script again after any change to that folder. `CANOPY_RUNTIME=<dir>` makes canopy compile an on-disk runtime folder instead of the embedded copy; leave it unset normally.

## Using canopy

```
canopy prog.py            # builds ./prog (./prog.exe on Windows) in the current directory
canopy prog.py -o out     # builds out
canopy prog.py --emit-c out.c    # writes the C only
canopy prog.py -Wmixed    # also warns when untyped places become mixed-type tagged values
canopy prog.py -w         # turns all warnings off
canopy prog.py -Werror    # makes warnings errors (exit 1, no binary written)
```

Without `-o` (and without `--emit-c`, `--dump-tokens` or `--dump-ast`) the executable is named after the source file without its extension. canopy refuses to run when that name would be the source file itself (an input with no extension, such as `canopy prog`); give `-o` then. Windows is only a naming convention so far: canopy has not been built or tested there.

<!-- dowel:claim key=pep604-annotations-readme kind=derived_fact supports=entity-0dfa0627f0a2b958,entity-6e2f5465f00f73b5,entity-1312ff059d1928c1,entity-2bb7e46ab3327812,entity-309c30d2a692ad35,entity-1c63874209a68bd6,entity-e1e0917ad41c6622 -->
Annotations accept `int`, `float`, `bool`, `str`, `None`, `list`, `list[X]`, `dict[K, V]`, `tuple[...]`,
`set[T]`, `bytes`, `bytearray`, `memoryview`, `Union[...]`, `Optional[X]`, a class name, and the PEP 604 spellings `X | Y` and `X | None` (any
number of members, duplicates allowed, no `typing` import needed; `X | None` and `None | X` mean
`Optional[X]`). Both spellings normalise to the same internal type, and `isinstance(x, int | str)` behaves like
`isinstance(x, (int, str))`. Outside annotations `int | str` is a compile error because canopy has no
`types.UnionType`; string annotations, forward annotations and `from __future__ import annotations` are not
supported. Diagnostics print a union in the normalised `Union[...]`/`Optional[...]` form for both spellings.

## Imports

At module level canopy supports `import m`, `import m as n`, `from m import a, b as c` and `from m import *`:

- the built-in `math` module, a native core in the runtime (CPython's `math` is C) with CPython-compatible values and
  errors (`docs/DESIGN.md` M4);
- user modules: `<name>.py` next to the main file. Each module's top-level code runs once at its first import,
  `__name__` is `"__main__"` in the main file and the module name elsewhere, module globals can be read and
  assigned through the module (`mymod.x`, `mymod.x = 5`), classes and functions work across files, and a
  `math.py` in the script directory shadows the built-in module as in CPython (a `random.py` there is imported as an
  ordinary user module).

`import sys` (only `sys.argv`, see above) and `from typing import Union, Optional` keep their earlier rules.
Other standard-library modules (`os`, `time`, `json`, ...), relative imports, packages/dotted names, circular
imports, `import a, b`, imports inside functions or nested blocks, and using `math.*` functions as values are
compile errors. `import random` is a compile error (`module 'random' is not supported`) until canopy compiles
CPython's own `Lib/random.py`; stdlib modules that CPython writes in Python are not rewritten in C. See
`docs/GAPS.md` for the full list.

## Warnings

canopy warns by default when a value contradicts a type the program wrote down:
an annotated variable (`x: Optional[int] = "s"`), a class-level field annotation
(`class Person: age: int`), a field whose type mypy infers from `self.age = age`
with an annotated parameter in `__init__`, an annotated parameter receiving an
argument, or a `return` against a `-> T` annotation. `int` and `bool` fit a
`float` slot and `bool` fits an `int` slot; a member of a union (written
`Optional`/`Union`, `X | Y` or `X | None`) fits its union. Diagnostics go to stderr as `file:line:col: warning: message`, followed
by the source line and a caret, and name the declaration the type came from:

```
prog.py:7:4: warning: Person.age is int (from parameter 'age: int' at line 2), but str is assigned here [-Wannotation]
p1.age = "22"
   ^
```

`-w` turns all warnings off. `-Werror` makes warnings errors: they print as
`error:` in place of `warning:` and canopy exits 1 without writing the C file or the
binary. `-Wmixed` is an opt-in performance hint for an untyped variable, field or
return that holds mixed concrete types (for example `int` and `str`), which canopy
stores as a tagged value (`field Box.v holds int and str, so it is stored as a
tagged value and access is slower [-Wmixed]`).

Annotations are hints at run time, as in `python3`. A mismatched value warns and
widens only the affected slot to a tagged `Value` (an annotated variable or field;
a function whose return contradicts its annotation), or gives the annotated
parameter a specialised copy whose parameter is a `Value` while matching calls
keep the typed copy (methods and constructors widen that parameter for all calls).
Container element types are checked too: storing an element that contradicts a
`list[T]`, `dict[K, V]`, `tuple[...]` or `set[T]` annotation through `append`,
`insert`, `extend`, `+=`, a subscript store, `setdefault`/`update`, set `add`,
`update`/`|=`, or a literal or comprehension at the annotation warns at the store
site (caret under the stored value) and widens that container and its aliases, so
element reads are dynamic and behave like `python3`:

```
xs: list[int] = [1]
xs.append("a")
prog.py:2:11: warning: xs is declared list[int] at line 1, but str is appended here [-Wannotation]
```

An accepted program therefore behaves like `python3 file.py` and never raises a
`TypeError` merely because an annotation is wrong. A `mypy --strict`-clean program
has no mismatches and generates exactly the same C as before (all nine `bench/`
programs and every pre-existing `tests/run` program without imports produce byte-identical C). When a
container flows through an untyped function whose store canopy cannot attribute to
an annotation, canopy widens conservatively without a warning. `tuple[T, ...]`
annotations remain rejected by the compiler itself,
not because of this rule. The exact rule and deliberate gaps are in
`docs/DESIGN.md`, "Warnings".
