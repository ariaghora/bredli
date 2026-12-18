# Differential test: generators (yield / yield from) defined inside exec/compile
# and driven from both compiled code and evaluated code.
import types

ns = {}
exec("""
def countdown(n):
    while n > 0:
        yield n
        n -= 1
    return 'done'

def echo():
    total = 0
    while True:
        val = yield total
        if val is None:
            return total
        total += val

def with_cleanup(log):
    try:
        log.append('start')
        try:
            yield 1
            yield 2
        except ValueError as e:
            log.append(f'caught:{e}')
            yield 99
        finally:
            log.append('inner_fin')
    finally:
        log.append('outer_fin')

def sub_gen(xs):
    for x in xs:
        got = yield x * 10
        if got is not None:
            yield got
    return len(xs) * 100

def delegator(xs):
    r = yield from sub_gen(xs)
    yield f'returned:{r}'
    return r + 1

def expr_yield():
    a = (yield 'ask_a') + (yield 'ask_b') * 10
    return a

def break_cont_fin():
    log = []
    for i in range(5):
        try:
            yield i
            if i == 1:
                continue
            if i == 3:
                break
            log.append(f'body:{i}')
        finally:
            log.append(f'fin:{i}')
    else:
        log.append('else')
    return log

def gen_with_cm(log):
    class CM:
        def __enter__(self):
            log.append('enter')
            return 'RES'
        def __exit__(self, tp, val, tb):
            log.append(('exit', tp.__name__ if tp else None))
            return False
    with CM() as r:
        yield r
        yield 'second'

def make_closure_gen(mult):
    base = 10
    def gen(n):
        nonlocal base
        for i in range(n):
            yield base + i * mult
            base += 1
    return gen
""", ns)

# 1. Basic iteration + StopIteration.value
g1 = ns["countdown"](3)
print("is_gen:", isinstance(g1, types.GeneratorType))
vals = []
try:
    while True:
        vals.append(next(g1))
except StopIteration as e:
    print("countdown:", vals, "ret:", e.value)

# 2. Bidirectional send() + return value
g2 = ns["echo"]()
print("echo:", next(g2), g2.send(5), g2.send(7))
try:
    g2.send(None)
except StopIteration as e:
    print("echo_ret:", e.value)

# 3. throw() and close() with nested try/except/finally cleanup
log_t = []
gt = ns["with_cleanup"](log_t)
print("throw:", next(gt), gt.throw(ValueError("oops")))
try:
    next(gt)
except StopIteration:
    pass
print("throw_log:", log_t)

log_c = []
gc = ns["with_cleanup"](log_c)
print("close:", next(gc))
gc.close()
print("close_log:", log_c)

# 4. yield from delegation with send() and return value
gd = ns["delegator"]([1, 2])
print("yf:", next(gd), gd.send("hi"), next(gd), next(gd))
try:
    next(gd)
except StopIteration as e:
    print("yf_ret:", e.value)

# 5. yield inside compound expression
ge = ns["expr_yield"]()
print("expr_y:", next(ge), ge.send(3))
try:
    ge.send(4)
except StopIteration as e:
    print("expr_y_ret:", e.value)

# 6. break/continue across try/finally inside generator
gbc = ns["break_cont_fin"]()
ys_bc = []
try:
    while True:
        ys_bc.append(next(gbc))
except StopIteration as e:
    print("bc_fin:", ys_bc, e.value)

# 7. with context manager cleanup on close()
log_cm = []
gcm = ns["gen_with_cm"](log_cm)
print("cm:", next(gcm))
gcm.close()
print("cm_log:", log_cm)

# 8. Closure + nonlocal inside generator
cg = ns["make_closure_gen"](5)
print("closure_gen:", list(cg(3)), list(cg(2)))

# 9. Compiled code using exec-defined generator in for/sum/list
print("compiled_for:", [x * 2 for x in ns["countdown"](4)])
print("compiled_sum:", sum(ns["countdown"](5)))

# 10. yield outside function is SyntaxError
try:
    compile("yield 1", "<g>", "exec")
    print("UNEXPECTED_OK")
except SyntaxError:
    print("yield_top SyntaxError: OK")
