# Step 2a differential test: exec() statements, control flow, try/except/finally, with, import
import sys

_ = sys.maxsize

d = {}
exec("""
a = b = 10
x, *mid, y = [1, 2, 3, 4, 5]
xs = [1, 2, 3]
alias = xs
xs += [4, 5]
xs *= 2
xs[1:4] = [99]
del xs[0]
alias_same = (alias is xs)

md = {'k': 1}
md |= {'m': 2}
ann_v: int = 42
ann_only: str

w_log = []
i = 0
while i < 3:
    w_log.append(i)
    i += 1
else:
    w_log.append('w_else')

f_log = []
for k in range(5):
    if k == 2:
        continue
    if k == 4:
        break
    f_log.append(k)
else:
    f_log.append('f_else')

f_log2 = []
for p, q in [(1, 2), (3, 4)]:
    f_log2.append(p + q)
else:
    f_log2.append('f2_else')

t_log = []
try:
    try:
        raise ValueError('boom')
    except (TypeError, ValueError) as e:
        t_log.append(('caught', str(e)))
    else:
        t_log.append('no_exc')
    finally:
        t_log.append('fin1')
except Exception:
    t_log.append('outer')

try:
    t_log.append('ok')
except Exception:
    t_log.append('bad')
else:
    t_log.append('else_ran')
finally:
    t_log.append('fin2')

try:
    raise RuntimeError('outer_e') from ValueError('cause_e')
except RuntimeError as re:
    t_log.append(('from', str(re), type(re.__cause__).__name__))

try:
    assert False, 'bad_assert'
except AssertionError as ae:
    t_log.append(('assert', str(ae)))

class CM:
    def __init__(self, tag, suppress=False):
        self.tag = tag
        self.suppress = suppress
        self.events = []
    def __enter__(self):
        self.events.append('enter:' + self.tag)
        return self
    def __exit__(self, tp, val, tb):
        self.events.append(('exit:' + self.tag, tp.__name__ if tp else None))
        return self.suppress

cm1 = CM('a')
cm2 = CM('b')
with (cm1 as c1, cm2 as c2):
    c1.events.append('body1')
    c2.events.append('body2')

cm3 = CM('c', True)
with cm3:
    cm3.events.append('before_err')
    raise KeyError('suppressed')

import sys as s
from sys import maxsize
imp_ok = (s.maxsize == maxsize and maxsize > 0)
""", d)

print("assign:", d["a"], d["b"], d["x"], d["mid"], d["y"], d["xs"], d["alias_same"], d["md"], d["ann_v"])
print("loops:", d["w_log"], d["f_log"], d["f_log2"])
print("try:", d["t_log"])
print("with:", d["cm1"].events, d["cm2"].events, d["cm3"].events)
print("import:", d["imp_ok"])
