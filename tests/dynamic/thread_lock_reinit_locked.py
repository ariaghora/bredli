# Differential test for _thread.lock._at_fork_reinit(), RLock._at_fork_reinit(), and RLock.locked()
import _thread
import threading

lk = _thread.allocate_lock()
print("lk_init:", lk.locked())
lk.acquire()
print("lk_acq:", lk.locked())
print("lk_reinit:", lk._at_fork_reinit())
print("lk_after:", lk.locked())
lk.acquire()
lk.release()
print("lk_rel:", lk.locked())

rlk = _thread.RLock()
print("rlk_init:", rlk.locked())
rlk.acquire()
print("rlk_acq1:", rlk.locked())
rlk.acquire()
print("rlk_acq2:", rlk.locked())
rlk.release()
print("rlk_rel1:", rlk.locked())
print("rlk_reinit:", rlk._at_fork_reinit())
print("rlk_after:", rlk.locked())

tlk = threading.RLock()
with tlk:
    print("tlk_in:", tlk.locked())
print("tlk_out:", tlk.locked())
