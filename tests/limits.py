#!/usr/bin/env python3
"""Run a child process under hard limits.  Standard library only.

Every program the test harness starts (CPython, the canopy compiler, the C compiler,
the compiled test binaries, mypy) goes through run_limited().  Limits, per child:

  * wall-clock time              -> label TIMEOUT
  * memory of the whole process group (polled every 10 ms)
                                 -> label MEMORY LIMIT
      macOS: the physical footprint (proc_pid_rusage, ri_phys_footprint), which counts
             compressed and swapped-out pages as well as resident ones
      Linux: resident set plus swapped-out pages (VmSwap)
      fallback (no libproc, no /proc): resident set from `ps`
  * captured output (stdout and stderr each) -> label OUTPUT LIMIT

When a limit is reached the whole process group is killed (the child runs in its own
session, so its children and grandchildren die with it).  The result has rc None and
`limit` set to the label; callers turn that into a test failure carrying the label.
Memory is polled, not set with RLIMIT_AS, because RLIMIT_AS is unreliable on macOS.  Resident size
alone is not a safe cap there: when memory runs short macOS compresses and swaps the pages of a
growing program, so its resident size stays small while its footprint keeps climbing (the
string-append incident: 1.4 GB resident at 34 GB footprint, and the machine swapped).  The cap is
therefore checked against the footprint.  A program can overshoot the cap by what it allocates
during one poll interval (10 ms) and no more.

    python3 tests/limits.py        # self-check: each limit really fires
"""
from __future__ import annotations

import os
import signal
import subprocess
import sys
import threading
import time
from typing import Callable, NamedTuple

TIMEOUT = "TIMEOUT"
MEMORY_LIMIT = "MEMORY LIMIT"
OUTPUT_LIMIT = "OUTPUT LIMIT"
LABELS = (TIMEOUT, MEMORY_LIMIT, OUTPUT_LIMIT)

DEFAULT_RSS = 2 * 1024 ** 3
DEFAULT_OUT = 16 * 1024 ** 2
POLL = 0.010


class Limited(NamedTuple):
    rc: int | None  # None: a limit was reached (see `limit`); negative: killed by a signal; -1000: could not start
    out: bytes
    err: bytes
    limit: str = ""
    peak_rss: int = 0  # highest value of the memory reader (see MEM_SOURCE); the name is historical


def _ps_group_rss(pgid: int) -> int:
    try:
        p = subprocess.run(["ps", "-A", "-o", "pgid=,rss="], capture_output=True, text=True, timeout=10,
                           stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired):
        return 0
    total = 0
    for line in p.stdout.splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[0] == str(pgid) and parts[1].isdigit():
            total += int(parts[1]) * 1024
    return total


def _make_group_readers() -> tuple[Callable[[int], int], Callable[[int], int], str]:
    """(resident_reader, memory_reader, what the memory reader counts).  Each takes a process group id and
    returns bytes summed over the members of the group.  The cap uses the memory reader."""
    if sys.platform == "darwin":
        try:
            import ctypes
            import ctypes.util
            lib = ctypes.CDLL(ctypes.util.find_library("proc") or "/usr/lib/libproc.dylib")
            lib.proc_listpids.argtypes = [ctypes.c_uint32, ctypes.c_uint32, ctypes.c_void_p, ctypes.c_int]
            lib.proc_listpids.restype = ctypes.c_int
            lib.proc_pidinfo.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_uint64, ctypes.c_void_p, ctypes.c_int]
            lib.proc_pidinfo.restype = ctypes.c_int
            lib.proc_pid_rusage.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_void_p]
            lib.proc_pid_rusage.restype = ctypes.c_int

            class TaskInfo(ctypes.Structure):  # struct proc_taskinfo
                _fields_ = ([("virtual_size", ctypes.c_uint64), ("resident_size", ctypes.c_uint64)]
                            + [(f"u{i}", ctypes.c_uint64) for i in range(4)]
                            + [(f"i{i}", ctypes.c_int32) for i in range(12)])

            class RUsageV2(ctypes.Structure):  # struct rusage_info_v2 (<sys/resource.h>), flavor RUSAGE_INFO_V2 = 2
                _fields_ = ([("ri_uuid", ctypes.c_uint8 * 16)]
                            + [(name, ctypes.c_uint64) for name in (
                                "ri_user_time", "ri_system_time", "ri_pkg_idle_wkups", "ri_interrupt_wkups",
                                "ri_pageins", "ri_wired_size", "ri_resident_size", "ri_phys_footprint",
                                "ri_proc_start_abstime", "ri_proc_exit_abstime", "ri_child_user_time",
                                "ri_child_system_time", "ri_child_pkg_idle_wkups", "ri_child_interrupt_wkups",
                                "ri_child_pageins", "ri_child_elapsed_abstime", "ri_diskio_bytesread",
                                "ri_diskio_byteswritten")])

            if ctypes.sizeof(RUsageV2) != 160:
                raise ValueError("rusage_info_v2 layout")

            def members(pgid: int) -> list[int]:
                buf = (ctypes.c_int32 * 4096)()
                n = lib.proc_listpids(2, pgid, buf, ctypes.sizeof(buf))  # PROC_PGRP_ONLY
                return [pid for pid in buf[:max(n, 0) // 4] if pid > 0]

            def resident(pid: int) -> int:
                ti = TaskInfo()
                if lib.proc_pidinfo(pid, 4, 0, ctypes.byref(ti), ctypes.sizeof(ti)) > 0:  # PROC_PIDTASKINFO
                    return int(ti.resident_size)
                return 0

            def footprint(pid: int) -> int:
                ru = RUsageV2()
                if lib.proc_pid_rusage(pid, 2, ctypes.byref(ru)) == 0:
                    return int(ru.ri_phys_footprint)
                return resident(pid)  # this one process only: resident size is better than nothing

            def mac_rss(pgid: int) -> int:
                return sum(resident(pid) for pid in members(pgid))

            def mac_footprint(pgid: int) -> int:
                return sum(footprint(pid) for pid in members(pgid))

            if mac_rss(os.getpgid(0)) > 0 and mac_footprint(os.getpgid(0)) > 0:  # probe: our own group
                return mac_rss, mac_footprint, "physical footprint (proc_pid_rusage ri_phys_footprint, counts compressed and swapped pages)"
        except (OSError, AttributeError, ValueError):
            pass
    elif sys.platform.startswith("linux") and os.path.isdir("/proc/self"):
        page = os.sysconf("SC_PAGE_SIZE")

        def linux_walk(pgid: int, with_swap: bool) -> int:
            total = 0
            for d in os.listdir("/proc"):
                if not d.isdigit():
                    continue
                try:
                    with open(f"/proc/{d}/stat") as f:
                        fields = f.read().rsplit(")", 1)[1].split()
                    if int(fields[2]) != pgid:
                        continue
                    with open(f"/proc/{d}/statm") as f:
                        total += int(f.read().split()[1]) * page
                    if with_swap:
                        with open(f"/proc/{d}/status") as f:
                            for line in f:
                                if line.startswith("VmSwap:"):
                                    total += int(line.split()[1]) * 1024
                                    break
                except (OSError, IndexError, ValueError):
                    pass
            return total

        return (lambda pgid: linux_walk(pgid, False), lambda pgid: linux_walk(pgid, True),
                "resident set plus swapped-out pages (/proc statm and VmSwap)")
    return _ps_group_rss, _ps_group_rss, "resident set only (ps); swapped or compressed pages are NOT counted"


group_rss, group_mem, MEM_SOURCE = _make_group_readers()


def _reader(pipe: object, buf: bytearray, cap: int, over: list[int]) -> None:
    try:
        while True:
            chunk = pipe.read1(65536)  # type: ignore[attr-defined]
            if not chunk:
                return
            if len(buf) + len(chunk) > cap:
                buf.extend(chunk[:max(0, cap - len(buf))])
                over.append(1)
                return
            buf.extend(chunk)
    except (OSError, ValueError):
        pass


def run_limited(argv: list[str], timeout: float, cwd: object = None, max_rss: int = DEFAULT_RSS,
                max_out: int = DEFAULT_OUT, measure: Callable[[int], int] | None = None) -> Limited:
    """Run argv with stdin at /dev/null.  Never raises for a reached limit.

    max_rss is the memory cap in bytes (the name is historical).  It is compared with measure(pgid), by default
    group_mem: the physical footprint on macOS, resident plus swapped pages on Linux.  The result's peak_rss is the
    highest value measure returned.  The process group is killed on every way out, an exception included."""
    read = measure or group_mem
    try:
        p = subprocess.Popen(argv, cwd=cwd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE, start_new_session=True)
    except OSError as exc:
        return Limited(-1000, b"", str(exc).encode())
    out, err, over = bytearray(), bytearray(), []
    threads = [threading.Thread(target=_reader, args=(p.stdout, out, max_out, over), daemon=True),
               threading.Thread(target=_reader, args=(p.stderr, err, max_out, over), daemon=True)]
    for t in threads:
        t.start()
    start = time.monotonic()
    limit = ""
    peak = 0
    try:
        while True:
            try:
                p.wait(timeout=POLL)
                break
            except subprocess.TimeoutExpired:
                pass
            if over:
                limit = OUTPUT_LIMIT
            elif time.monotonic() - start > timeout:
                limit = TIMEOUT
            else:
                mem = read(p.pid)
                peak = max(peak, mem)
                if mem > max_rss:
                    limit = MEMORY_LIMIT
            if limit:
                break
    finally:
        try:
            os.killpg(p.pid, signal.SIGKILL)  # also removes stragglers of a normal exit
        except (ProcessLookupError, PermissionError):
            pass
    p.wait()
    for t in threads:
        t.join(2.0)
    if over and not limit:
        limit = OUTPUT_LIMIT
    rc = None if limit else p.returncode
    return Limited(rc, bytes(out), bytes(err), limit, peak)


# ------------------------------------------------------------------ self-check

def _py(code: str) -> list[str]:
    return [sys.executable, "-I", "-c", code]


# A runaway program: fills pages of a repeated byte (highly compressible), page by page, forever in intent but
# bounded to 1 GiB by the program itself, so a broken limit costs at most 1 GiB and never the machine.
_FILL = (
    "import os\n"
    "page = os.sysconf('SC_PAGE_SIZE')\n"
    "pattern = b'a' * page\n"
    "keep = []\n"
    "print(os.getpid(), flush=True)\n"
    "for _ in range(64):\n"  # 64 x 16 MiB
    "    b = bytearray(16 << 20)\n"
    "    for off in range(0, len(b), page):\n"
    "        b[off:off + page] = pattern\n"
    "    keep.append(b)\n"
    "print('filled 1 GiB', flush=True)\n"
)

# macOS: 256 MiB of touched private pages, each 16 MiB block marked MADV_FREE_REUSABLE right after it is touched.
# They stay in the resident set but are not part of the footprint, so this program is what tells the two readers
# apart, and its footprint never rises above about 30 MiB.  (The opposite gap, the incident's, needs real memory
# pressure; the footprint reader covers it because it counts compressed and swapped pages.)
_GAP = (
    "import ctypes, mmap, time\n"
    "libc = ctypes.CDLL(None)\n"
    "libc.madvise.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_int]\n"
    "n = 16 << 20\n"
    "keep, rc = [], 0\n"
    "for _ in range(16):\n"
    "    m = mmap.mmap(-1, n, flags=mmap.MAP_PRIVATE | mmap.MAP_ANONYMOUS)\n"
    "    keep.append(m)\n"
    "    for off in range(0, n, mmap.PAGESIZE):\n"
    "        m[off] = 97\n"
    "    rc |= libc.madvise(ctypes.addressof(ctypes.c_char.from_buffer(m)), n, 7)\n"  # MADV_FREE_REUSABLE
    "print('ready', rc, flush=True)\n"
    "time.sleep(1.0)\n"
)


def check_limits() -> list[tuple[str, str]]:
    """Run one tiny program per limit; returns (name, error) with error '' when the limit behaves."""
    results: list[tuple[str, str]] = []

    def case(name: str, fn: Callable[[], str]) -> None:
        try:
            results.append((name, fn()))
        except Exception as exc:  # a broken self-check must fail, not crash the harness
            results.append((name, f"self-check raised {exc!r}"))

    def normal() -> str:
        r = run_limited(_py("print('hi')"), 20)
        return "" if (r.rc, r.out, r.limit) == (0, b"hi\n", "") else f"unexpected {r}"

    def timeout() -> str:
        t = time.monotonic()
        r = run_limited(_py("import time; time.sleep(60)"), 1.0)
        if r.limit != TIMEOUT or r.rc is not None:
            return f"expected TIMEOUT, got {r.limit!r} rc={r.rc}"
        return "" if time.monotonic() - t < 15 else "the time limit fired far too late"

    def memory() -> str:
        code = ("b = bytearray(1 << 30)\nb[::4096] = b'a' * len(b[::4096])\n"
                "import time; time.sleep(60)")
        t = time.monotonic()
        r = run_limited(_py(code), 30, max_rss=200 * 1024 ** 2)
        if r.limit != MEMORY_LIMIT or r.rc is not None:
            return f"expected MEMORY LIMIT, got {r.limit!r} rc={r.rc} peak={r.peak_rss >> 20} MiB"
        return "" if time.monotonic() - t < 25 else "the memory limit fired far too late"

    def runaway_fill() -> str:
        cap = 256 * 1024 ** 2
        t = time.monotonic()
        r = run_limited(_py(_FILL), 30, max_rss=cap)
        took = time.monotonic() - t
        if r.limit != MEMORY_LIMIT or r.rc is not None:
            return (f"expected MEMORY LIMIT, got {r.limit!r} rc={r.rc} peak={r.peak_rss >> 20} MiB "
                    f"out={r.out[-40:]!r}: the runaway program was not stopped")
        if took > 5:
            return f"the memory limit took {took:.1f} s to stop a program that fills pages at full speed"
        if r.peak_rss > 3 * cap:
            return f"the program was allowed to reach {r.peak_rss >> 20} MiB against a cap of {cap >> 20} MiB"
        pid = int(r.out.split()[0])
        try:
            os.killpg(pid, 0)
        except ProcessLookupError:
            return ""
        return f"process group {pid} is still alive after the memory limit"

    def footprint_not_rss() -> str:
        if sys.platform != "darwin":
            return ""  # the macOS-only gap between resident size and footprint
        cap = 64 * 1024 ** 2
        r = run_limited(_py(_GAP), 30, max_rss=cap)
        if not r.out.startswith(b"ready 0"):
            return f"could not set up the program (madvise refused?): rc={r.rc} out={r.out!r} err={r.err[-200:]!r}"
        if r.rc != 0 or r.limit or r.peak_rss >= cap:
            return (f"the default cap fired on a program whose footprint is small: limit={r.limit!r} rc={r.rc} "
                    f"peak={r.peak_rss >> 20} MiB; the cap must follow the footprint")
        c = run_limited(_py(_GAP), 30, max_rss=cap, measure=group_rss)
        if c.limit != MEMORY_LIMIT:
            return (f"the resident-size reader did not fire on the same program (limit={c.limit!r}, "
                    f"peak={c.peak_rss >> 20} MiB), so this program no longer tells the readers apart")
        return ""

    def output() -> str:
        code = "import sys\nwhile True: sys.stdout.write('x' * 100000)"
        r = run_limited(_py(code), 30, max_out=1 << 20)
        if r.limit != OUTPUT_LIMIT or r.rc is not None:
            return f"expected OUTPUT LIMIT, got {r.limit!r} rc={r.rc}"
        return "" if len(r.out) <= (1 << 20) else f"captured {len(r.out)} bytes, over the cap"

    def group_kill() -> str:
        code = ("import subprocess, time\n"
                "p = subprocess.Popen(['sleep', '60'])\nprint(p.pid, flush=True)\ntime.sleep(60)")
        r = run_limited(_py(code), 1.0)
        if r.limit != TIMEOUT:
            return f"expected TIMEOUT, got {r.limit!r}"
        pid = int(r.out.split()[0])
        for _ in range(40):
            try:
                os.kill(pid, 0)
            except ProcessLookupError:
                return ""
            time.sleep(0.05)
        return f"grandchild process {pid} survived the timeout: the process group was not killed"

    def group_sum() -> str:
        """The reader sums the whole group: a child's own child counts towards the cap."""
        child = ("import subprocess, sys\n"
                 "p = subprocess.Popen([sys.executable, '-I', '-c', \"b = bytearray(300 << 20)\\n"
                 "b[::4096] = b'a' * len(b[::4096])\\nimport time; time.sleep(30)\"])\n"
                 "p.wait()\n")
        r = run_limited(_py(child), 30, max_rss=200 * 1024 ** 2)
        if r.limit != MEMORY_LIMIT:
            return f"expected MEMORY LIMIT for memory held by a grandchild, got {r.limit!r} rc={r.rc}"
        return ""

    case("limits/normal exit is untouched", normal)
    case("limits/time limit kills and is labelled TIMEOUT", timeout)
    case("limits/memory limit kills and is labelled MEMORY LIMIT", memory)
    case("limits/a runaway filling compressible pages is stopped near the cap, nothing left alive", runaway_fill)
    case("limits/the memory cap follows the footprint, not resident size (macOS)", footprint_not_rss)
    case("limits/memory of a grandchild counts towards the cap", group_sum)
    case("limits/output limit kills and is labelled OUTPUT LIMIT", output)
    case("limits/a limit kills the whole process group", group_kill)
    return results


if __name__ == "__main__":
    bad = 0
    for name, error in check_limits():
        print(("ok   " if not error else "FAIL ") + name + (f": {error}" if error else ""))
        bad += bool(error)
    sys.exit(1 if bad else 0)
