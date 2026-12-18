import _signal
import signal

# Constants & IntEnum conversion in unmodified Lib/signal.py
print("consts:", int(signal.SIGINT), int(signal.SIGTERM), int(signal.SIG_DFL), int(signal.SIG_IGN), signal.NSIG)
print("enums:", signal.Signals.SIGINT.name, signal.Handlers.SIG_DFL.name, signal.Sigmasks.SIG_BLOCK.name)

# strsignal
print("str_int:", signal.strsignal(signal.SIGINT))
print("str_term:", signal.strsignal(signal.SIGTERM))
try:
    signal.strsignal(0)
except ValueError as e:
    print("str_zero:", str(e))

# valid_signals
vs = signal.valid_signals()
print("valid:", signal.SIGINT in vs, signal.SIGTERM in vs, len(vs))

# getsignal default state
print("get_int_default:", signal.getsignal(signal.SIGINT) == signal.default_int_handler)
print("get_term_default:", signal.getsignal(signal.SIGTERM) == signal.SIG_DFL)

# default_int_handler raises KeyboardInterrupt
try:
    signal.default_int_handler(int(signal.SIGINT), None)
except KeyboardInterrupt:
    print("default_int_ki: KeyboardInterrupt")

# Install, raise, and restore custom handler on SIGUSR1
seen: list[int] = []


def on_usr1(signum: int, frame: object) -> None:
    seen.append(signum)


prev = signal.signal(signal.SIGUSR1, on_usr1)
print("prev_dfl:", prev == signal.SIG_DFL)
print("cur_handler:", signal.getsignal(signal.SIGUSR1) == on_usr1)
signal.raise_signal(signal.SIGUSR1)
print("seen:", seen)

# Ignore SIGUSR1 and raise
prev2 = signal.signal(signal.SIGUSR1, signal.SIG_IGN)
print("prev2_cb:", prev2 == on_usr1)
signal.raise_signal(signal.SIGUSR1)
print("seen_after_ign:", seen)

# Restore default
prev3 = signal.signal(signal.SIGUSR1, signal.SIG_DFL)
print("prev3_ign:", prev3 == signal.SIG_IGN)
print("restored:", signal.getsignal(signal.SIGUSR1) == signal.SIG_DFL)

# raise_signal(SIGINT) triggers default_int_handler -> KeyboardInterrupt
try:
    signal.raise_signal(signal.SIGINT)
except KeyboardInterrupt:
    print("raise_sigint: KeyboardInterrupt")

# Invalid handler & invalid signal
try:
    signal.signal(signal.SIGUSR1, "bad")
except TypeError:
    print("bad_handler: TypeError")

try:
    signal.getsignal(9999)
except ValueError:
    print("bad_sig: ValueError")

# ItimerError is OSError subclass
print("itimer_oserror:", issubclass(signal.ItimerError, OSError))
print("getitimer:", signal.getitimer(signal.ITIMER_REAL))

# pthread_sigmask block/unblock roundtrip
old_mask = signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGUSR2})
cur_mask = signal.pthread_sigmask(signal.SIG_UNBLOCK, {signal.SIGUSR2})
print("mask_blocked:", signal.SIGUSR2 in cur_mask, signal.SIGUSR2 in old_mask)
