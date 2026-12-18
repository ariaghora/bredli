# Stdlib blockers: decimal, fractions, tempfile, and module-level del of imported modules.
import math
import os
import sys
import decimal
import fractions
import tempfile

# Module-level del of imported modules (matching _pydecimal.py's `del sys`)
_pi_ok = math.floor(math.pi) == 3
_argv_ok = len(sys.argv) >= 1
del math
del sys
print("del_ok:", _pi_ok, _argv_ok)

# decimal
d1 = decimal.Decimal("1.25")
d2 = decimal.Decimal("2.50")
print("dec_add:", d1 + d2)
print("dec_mul:", d1 * d2)
print("dec_div:", decimal.Decimal("10") / decimal.Decimal("4"))

# fractions
f1 = fractions.Fraction(1, 3)
f2 = fractions.Fraction(1, 6)
print("frac_add:", f1 + f2)
print("frac_dec:", fractions.Fraction(decimal.Decimal("0.75")))
print("frac_flt:", fractions.Fraction(0.5))

# tempfile + os.O_NOFOLLOW
print("o_nofollow:", hasattr(os, "O_NOFOLLOW"), isinstance(os.O_NOFOLLOW, int))
print("prefix:", tempfile.gettempprefix())
with tempfile.TemporaryDirectory() as td:
    fd, path = tempfile.mkstemp(dir=td, prefix="w3a_", suffix=".txt")
    os.write(fd, b"hello")
    os.close(fd)
    with open(path, "rb") as fp:
        print("tmp_read:", fp.read())
