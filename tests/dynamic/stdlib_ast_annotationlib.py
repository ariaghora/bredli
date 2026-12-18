import ast
import annotationlib
import inspect

# 1. ast.parse + ast.dump across Python 3.15 constructs & exact locations
SAMPLES = [
    "x = 1 + 2 * 3",
    "x and y and z",
    "(x and y) and z",
    "(x + y) + z",
    "import os, sys as s",
    "from .pkg import a as b, c",
    "def f(a, /, b: int = 1, *args, c: str = 'x', **kw) -> bool:\n    return a == b\n",
    "def g[T, *Ts, **P](x: T) -> T:\n    return x\n",
    "@dec\nclass C[T](Base, metaclass=Meta):\n    x: int = 1\n    (y): int = 2\n",
    "type Alias[T] = list[T]",
    "async def af(xs):\n    async with cm() as v:\n        async for x in xs:\n            await go(x)\n",
    "match v:\n    case -1 | 0:\n        pass\n    case [a, *rest] if a > 0:\n        pass\n    case {'k': x, **r}:\n        pass\n    case Point(x, y=z):\n        pass\n",
    "try:\n    f()\nexcept* ValueError as e:\n    pass\n",
    "[x * 2 for x in range(5) if x % 2 == 0]",
    "{k: v for k, v in items}",
    "f'hello {name!r:>10}'",
    "f'{x=}'",
    "t'hi {who!s:.3}'",
    "u'legacy'",
    "lambda a, b=2: a + b",
    "(y := 10) if cond else 0",
]

for src in SAMPLES:
    tree = ast.parse(src)
    print("DUMP:", ast.dump(tree))
    st = tree.body[0]
    print("LOC:", st.lineno, st.col_offset, st.end_lineno, st.end_col_offset)

# 2. ast.dump options
t0 = ast.parse("a = 1 + 2")
print("DUMP_ATTR:", ast.dump(t0, include_attributes=True))
print("DUMP_EMPTY:", ast.dump(t0, show_empty=True))
print("DUMP_INDENT:\n" + ast.dump(t0, indent=2))

# 3. ast.literal_eval
for lit in ["42", "-3.5", "True", "None", "'abc'", "b'xy'", "(1, [2, {3: 4}], {5})", "1 + 2j"]:
    v = ast.literal_eval(lit)
    print("LIT:", type(v).__name__, repr(v))

# 4. ast.walk, ast.NodeVisitor, ast.NodeTransformer, fix_missing_locations, copy_location, compare
tree = ast.parse("def add(a, b):\n    return a + b\n")
kinds = sorted(set(type(n).__name__ for n in ast.walk(tree)))
print("WALK_KINDS:", kinds)

class NameCollector(ast.NodeVisitor):
    def __init__(self):
        self.names = []
    def visit_Name(self, node):
        self.names.append((node.id, type(node.ctx).__name__))

nc = NameCollector()
nc.visit(tree)
print("VISITOR:", nc.names)

class BumpConsts(ast.NodeTransformer):
    def visit_Constant(self, node):
        if isinstance(node.value, int):
            return ast.copy_location(ast.Constant(node.value + 10), node)
        return node

t_num = ast.parse("1 + 2", mode="eval")
t_bumped = ast.fix_missing_locations(BumpConsts().visit(t_num))
print("TRANSFORM_EVAL:", eval(compile(t_bumped, "<t>", "eval")))
print("COMPARE_EQ:", ast.compare(ast.parse("x = 1"), ast.parse("x = 1")))
print("COMPARE_NE:", ast.compare(ast.parse("x = 1"), ast.parse("x = 2")))

# 5. ast.unparse
for src in [
    "def add(a, b):\n    return a + b\n",
    "x = [i * i for i in range(4) if i > 0]",
    "class Foo(Bar):\n    val: int = 3\n",
]:
    print("UNPARSE:", ast.unparse(ast.parse(src)))

# 6. Unmodified Lib/annotationlib.py
print("ANN_FORMATS:", [f.name for f in annotationlib.Format])
print("ANN_TYPE_REPR:", annotationlib.type_repr(int), annotationlib.type_repr(list[str]), annotationlib.type_repr(int | None))
print("ANN_TO_STR:", annotationlib.annotations_to_string({"a": int, "b": list[str]}))
fr = annotationlib.ForwardRef("list[int]")
print("ANN_FWD:", repr(fr), fr.evaluate())

# 7. Unmodified Lib/inspect.py
def sample_fn(a, b=1):
    return a + b

class SampleCls:
    val = 99
    def method(self):
        return self.val

print("INSP_FLAGS:", inspect.isfunction(sample_fn), inspect.isclass(SampleCls), inspect.ismodule(inspect))
print("INSP_MRO:", [c.__name__ for c in inspect.getmro(bool)])
print("INSP_CLEAN:", repr(inspect.cleandoc("    line1\n    line2\n")))
print("INSP_ROUTINE:", inspect.isroutine(sample_fn), inspect.isroutine(SampleCls))
