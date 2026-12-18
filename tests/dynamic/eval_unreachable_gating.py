# Step 1 differential test: unreachable functions referencing builtin eval/exec/compile compile without linking rt_core_eval
def dead_helper():
    a = eval("1 + 2")
    exec("b = 3")
    c = compile("4", "<dead>", "eval")
    return a, c

print("ok:", 1 + 2)
