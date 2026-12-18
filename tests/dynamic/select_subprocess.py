# Differential test for native `select` + `_posixsubprocess` and unmodified CPython 3.15.3 `Lib/selectors.py` + `Lib/subprocess.py`.
import os
import select
import selectors
import subprocess

# 1. select constants & error type
print("PIPE_BUF:", select.PIPE_BUF >= 512)
print("error is OSError:", select.error == OSError)
print("POLL flags:", select.POLLIN > 0, select.POLLOUT > 0, select.POLLERR > 0, select.POLLHUP > 0)

# 2. select.select on pipe
r_fd, w_fd = os.pipe()
try:
    r0, w0, x0 = select.select([r_fd], [w_fd], [], 0.0)
    print("select empty:", len(r0), len(w0), len(x0))
    os.write(w_fd, b"ping")
    r1, w1, x1 = select.select([r_fd], [], [], 1.0)
    print("select ready:", r1 == [r_fd], len(w1), len(x1))
    print("pipe read:", os.read(r_fd, 16))
finally:
    os.close(r_fd)
    os.close(w_fd)

# select error handling
for label, fn in [
    ("neg fd", lambda: select.select([-1], [], [], 0.0)),
    ("neg timeout", lambda: select.select([], [], [], -1.0)),
]:
    try:
        fn()
        print(label, "NO_ERR")
    except Exception as e:
        print(label, type(e).__name__)

# 3. select.poll + selectors.PollSelector + selectors.SelectSelector
r_fd, w_fd = os.pipe()
try:
    poller = select.poll()
    poller.register(r_fd, select.POLLIN)
    print("poll empty:", poller.poll(0))
    os.write(w_fd, b"abc")
    ev = poller.poll(1000)
    print("poll ready:", len(ev) == 1, ev[0][0] == r_fd, (ev[0][1] & select.POLLIN) != 0)
    poller.modify(r_fd, select.POLLOUT)
    poller.unregister(r_fd)
    try:
        poller.unregister(r_fd)
        print("unreg miss NO_ERR")
    except KeyError:
        print("unreg miss KeyError")
    try:
        poller.modify(r_fd, select.POLLIN)
        print("mod miss NO_ERR")
    except FileNotFoundError:
        print("mod miss FileNotFoundError")

    with selectors.SelectSelector() as ssel:
        ssel.register(r_fd, selectors.EVENT_READ, "tag")
        ready = ssel.select(timeout=1.0)
        print("SelectSelector:", len(ready) == 1, ready[0][0].data, (ready[0][1] & selectors.EVENT_READ) != 0)
    with selectors.PollSelector() as psel:
        psel.register(r_fd, selectors.EVENT_READ, "ptag")
        ready2 = psel.select(timeout=1.0)
        print("PollSelector:", len(ready2) == 1, ready2[0][0].data, (ready2[0][1] & selectors.EVENT_READ) != 0)
    print("drain:", os.read(r_fd, 16))
finally:
    os.close(r_fd)
    os.close(w_fd)

# 4. Unmodified Lib/subprocess.py
res1 = subprocess.run(["/bin/echo", "hi"], capture_output=True, text=True)
print("echo:", res1.returncode, repr(res1.stdout), repr(res1.stderr))

res2 = subprocess.run(["/bin/cat"], input="hello pipe\nline2\n", capture_output=True, text=True)
print("cat:", res2.returncode, repr(res2.stdout), repr(res2.stderr))

res3 = subprocess.run(["/bin/sh", "-c", "echo out; echo err >&2; exit 7"], capture_output=True, text=True)
print("sh:", res3.returncode, repr(res3.stdout), repr(res3.stderr))

res4 = subprocess.run(["/bin/sh", "-c", 'echo "$MY_VAR"'], env={"MY_VAR": "wave4a"}, capture_output=True, text=True)
print("env:", res4.returncode, repr(res4.stdout))

res5 = subprocess.run(["/bin/pwd"], cwd="/tmp", capture_output=True, text=True)
print("cwd:", res5.returncode, res5.stdout.strip().endswith("/tmp"))

print("check_output:", repr(subprocess.check_output(["/bin/echo", "checked"], text=True)))

try:
    subprocess.run(["/usr/bin/false"], check=True)
    print("false check NO_ERR")
except subprocess.CalledProcessError as e:
    print("CalledProcessError:", e.returncode)

try:
    subprocess.run(["/nonexistent_binary_wave4a_xyz"])
    print("missing bin NO_ERR")
except FileNotFoundError:
    print("missing bin FileNotFoundError")

p = subprocess.Popen(["/bin/cat"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
out, err = p.communicate("popen data")
print("popen:", p.returncode, repr(out), err)
