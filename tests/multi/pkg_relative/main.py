print("main start")
import pkg.inner.deep
import pkg.sub
from pkg import sub, helper
from pkg.inner import deep as d

print(pkg.NAME, pkg.sub.run(), sub.run(), helper(5))
print(pkg.inner.deep.go(), d.go())
