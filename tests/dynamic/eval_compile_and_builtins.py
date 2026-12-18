# Step 2a differential test: compile(), code objects, modes, default module globals, builtins module
import types
import builtins

g_num = 10
g_ann: int = 7

def compiled_add(a, b):
    return a + b

class CompiledBox:
    def __init__(self, v):
        self.v = v
    def double(self):
        return self.v * 2

print("mod_glob:", eval("g_num + g_ann + compiled_add(3, 4) + CompiledBox(5).double()"))
exec("g_num = 99\ng_ann = 13\ng_created = g_num + g_ann")
print("after_exec:", g_num, g_ann, eval("g_created"))

co_eval = compile("a * b + 1", "calc.py", "eval")
print("code_obj:", isinstance(co_eval, types.CodeType), co_eval.co_filename, co_eval.co_name, co_eval.co_qualname)
print("reuse:", eval(co_eval, {"a": 3, "b": 4}), eval(co_eval, {"a": 10, "b": 2}))

co_exec = compile(b"res = x + 5\n", "mod.py", "exec")
ns_e = {"x": 7}
exec(co_exec, ns_e)
print("exec_code:", ns_e["res"], eval(co_exec, {"x": 1}))

co_single = compile("6 * 7", "<stdin>", "single")
exec(co_single)

print("builtins_mod:", builtins.eval("2 + 3"), builtins.compile("1", "x.py", "eval").co_filename)
fn_ev = eval
print("first_class:", fn_ev("10 + 20"))
print("kw_eval:", eval("a + 1", globals={"a": 5}))
d_kw = {}
exec("v = 77", globals=d_kw)
print("kw_exec:", d_kw["v"])
print("eval_bytes:", eval(b"  100 + 23  "))
