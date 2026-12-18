import _ast
import copy

# 1. Flags
print("flags:", hex(_ast.PyCF_ONLY_AST), hex(_ast.PyCF_TYPE_COMMENTS),
      hex(_ast.PyCF_ALLOW_TOP_LEVEL_AWAIT), hex(_ast.PyCF_OPTIMIZED_AST))

# 2. Hierarchy and _is_abstract
print("abstract:", hasattr(_ast.AST, "_is_abstract"), _ast.stmt._is_abstract, _ast.expr._is_abstract,
      hasattr(_ast.Module, "_is_abstract"), hasattr(_ast.Name, "_is_abstract"), hasattr(_ast.Load, "_is_abstract"))
print("issubclass:", issubclass(_ast.Module, _ast.mod), issubclass(_ast.mod, _ast.AST),
      issubclass(_ast.Name, _ast.expr), issubclass(_ast.Add, _ast.operator),
      issubclass(_ast.Load, _ast.expr_context), issubclass(_ast.TemplateStr, _ast.expr),
      issubclass(_ast.Interpolation, _ast.expr))

# 3. _fields, _attributes, __match_args__, _field_types
print("Name fields:", _ast.Name._fields, _ast.Name._attributes, _ast.Name.__match_args__)
print("Name field_types:", sorted((k, repr(v)) for k, v in _ast.Name._field_types.items()))
print("Module fields:", _ast.Module._fields, _ast.Module._attributes)
print("Module field_types:", sorted((k, repr(v)) for k, v in _ast.Module._field_types.items()))
print("FunctionDef fields:", _ast.FunctionDef._fields, _ast.FunctionDef._attributes)

# 4. Defaults: list -> [], expr_context -> Load(), optional -> class default None (not in __dict__)
m = _ast.Module()
print("Module defaults:", m.body, m.type_ignores, "body" in m.__dict__, "type_ignores" in m.__dict__)

n = _ast.Name(id="foo")
print("Name defaults:", n.id, type(n.ctx).__name__, "ctx" in n.__dict__)
print("Load distinct:", _ast.Load() is _ast.Load())

c = _ast.Constant(42)
print("Constant:", c.value, c.kind, "kind" in c.__dict__, "value" in c.__dict__)

# 5. Positional, keyword, attributes, __replace__, __reduce__, deepcopy
b = _ast.BinOp(_ast.Name("x"), _ast.Add(), _ast.Constant(1), lineno=3, col_offset=4, end_lineno=3, end_col_offset=9)
print("BinOp:", b.left.id, type(b.op).__name__, b.right.value, b.lineno, b.col_offset, b.end_lineno, b.end_col_offset)
b2 = copy.replace(b, op=_ast.Sub())
print("replace:", type(b2.op).__name__, b2.left.id, b2.right.value, b2.lineno, type(b.op).__name__)
reduce_name = "__" + "reduce__"
red = getattr(c, reduce_name)()
print("reduce:", red[0].__name__, red[1], red[2])
dc = copy.deepcopy(b)
dc.left.id = "y"
print("deepcopy:", dc.left.id, b.left.id, type(dc.op).__name__, dc.right.value)

# 6. Error handling in __init__
for label, fn in [
    ("too_many_pos", lambda: _ast.Name("a", _ast.Load(), "extra")),
    ("dup_kw", lambda: _ast.Name("a", id="b")),
    ("bad_kw", lambda: _ast.Name("a", nope=1)),
    ("missing_req", lambda: _ast.Name()),
    ("missing_binop", lambda: _ast.BinOp(_ast.Name("a"), _ast.Add())),
]:
    try:
        fn()
        print(label, "NO ERROR")
    except TypeError as e:
        print(label, "TypeError")

# 7. Subclassing _ast.AST and concrete/abstract nodes
class CustomNode(_ast.AST):
    _fields = ("x", "y")

cn = CustomNode(10, y=20)
print("CustomNode:", isinstance(cn, _ast.AST), cn.x, cn.y)

class CustomExpr(_ast.expr):
    _fields = ("tag",)

ce = CustomExpr("hi", lineno=1, col_offset=0)
print("CustomExpr:", isinstance(ce, _ast.expr), ce.tag, ce.lineno, ce.col_offset)

# 8. compile(..., PyCF_ONLY_AST) for exec, eval, single, func_type + compile(ast_node)
t_exec = compile("x = 1 + 2\ny = x * 3\n", "<str>", "exec", _ast.PyCF_ONLY_AST)
print("compile exec:", type(t_exec).__name__, len(t_exec.body), type(t_exec.body[0]).__name__)

t_eval = compile("2 ** 10 + 1", "<str>", "eval", _ast.PyCF_ONLY_AST)
print("compile eval:", type(t_eval).__name__, type(t_eval.body).__name__)

t_single = compile("a = 7", "<str>", "single", _ast.PyCF_ONLY_AST)
print("compile single:", type(t_single).__name__, len(t_single.body))

t_ft = compile("(int, str) -> bool", "<str>", "func_type", _ast.PyCF_ONLY_AST)
print("compile func_type:", type(t_ft).__name__, [a.id for a in t_ft.argtypes], t_ft.returns.id)

# Round-trip compile(ast_node) -> eval / exec
print("eval ast:", eval(compile(t_eval, "<ast>", "eval")))
ns = {}
exec(compile(t_exec, "<ast>", "exec"), ns)
print("exec ast:", ns["x"], ns["y"])
