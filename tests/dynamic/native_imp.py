import _imp
import sys

# Import lock semantics
print("lock0:", _imp.lock_held())
_imp.acquire_lock()
print("lock1:", _imp.lock_held())
_imp.acquire_lock()
print("lock2:", _imp.lock_held())
_imp.release_lock()
print("lock1b:", _imp.lock_held())
_imp.release_lock()
print("lock0b:", _imp.lock_held())
try:
    _imp.release_lock()
except RuntimeError as e:
    print("unlock_err:", str(e))

# is_builtin parity
for nm in ("sys", "builtins", "_imp", "_string", "_signal", "_opcode", "errno", "time", "not_a_builtin_mod"):
    print("is_builtin:", nm, _imp.is_builtin(nm))

# Frozen queries on nonexistent modules
print("is_frozen:", _imp.is_frozen("nonexistent_mod"))
print("find_frozen:", _imp.find_frozen("nonexistent_mod"))
print("init_frozen:", _imp.init_frozen("nonexistent_mod"))
try:
    _imp.is_frozen_package("nonexistent_mod")
except ImportError as e:
    print("is_frozen_package_err:", str(e))
try:
    _imp.get_frozen_object("nonexistent_mod")
except ImportError as e:
    print("get_frozen_object_err:", str(e))

# extension_suffixes & constants
sufs = _imp.extension_suffixes()
print("suffixes_ok:", isinstance(sufs, list), ".so" in sufs, len(sufs) >= 1)
print("check_hash:", _imp.check_hash_based_pycs)
print("magic_token:", _imp.pyc_magic_number_token)

# source_hash (SipHash-1-3)
for key, data in [
    (0, b""),
    (0, b"abc"),
    (1, b"hello world"),
    (42, b"hello"),
    (0x0102030405060708, b"0123456789abcdef"),
    (123456789, bytearray(b"canopy sympy test")),
]:
    print("hash:", key, _imp.source_hash(key, data).hex())

try:
    _imp.source_hash(1 << 80, b"x")
except OverflowError:
    print("hash_overflow: OverflowError")

# exec_builtin
print("exec_builtin:", _imp.exec_builtin(sys))
