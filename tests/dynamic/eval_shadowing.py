# Step 1 differential test: user shadowing of eval/exec/compile and unreachable eval/exec gating
def eval(x):
    return x * 10

def use_local_shadows(exec):
    compile = exec + 5
    return compile * 2

def unreachable_eval_caller():
    return eval(999)

print("shadow_def:", eval(7))
print("shadow_local:", use_local_shadows(3))
