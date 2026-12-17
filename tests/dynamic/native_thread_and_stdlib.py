import _collections
import _thread
import atexit
import gc
import heapq
import reprlib

# _thread locks, RLock, _local, get_ident
lk = _thread.allocate_lock()
print('lock:', lk.locked(), lk.acquire(), lk.locked(), lk.acquire(False), lk.release(), lk.locked())
with lk:
    print('with lock:', lk.locked())
print('after with lock:', lk.locked())
try:
    lk.release()
except RuntimeError:
    print('double release RuntimeError ok')

rl = _thread.RLock()
with rl:
    with rl:
        print('rlock owned:', rl._is_owned())
print('rlock released:', rl._is_owned())

loc = _thread._local()
loc.x = 42
print('local:', loc.x, type(_thread.get_ident()).__name__, _thread.TIMEOUT_MAX, _thread.error is RuntimeError)

# reprlib
print('reprlib list:', reprlib.repr([1, 2, 3, 4, 5, 6, 7, 8, 9]))
print('reprlib dict:', reprlib.repr({'a': 1, 'b': 2, 'c': 3, 'd': 4, 'e': 5}))

# heapq
h = [5, 1, 4, 2, 3]
heapq.heapify(h)
heapq.heappush(h, 0)
print('heapq:', [heapq.heappop(h) for _ in range(len(h))], heapq.nlargest(2, [10, 4, 20, 7]))

# _collections: deque, defaultdict, _count_elements
dq = _collections.deque([1, 2, 3], maxlen=4)
dq.append(4)
dq.append(5)
dq.appendleft(0)
print('dq:', repr(dq), len(dq), dq.maxlen, dq[0], dq[-1], list(reversed(dq)))
dq.rotate(1)
print('rot1:', repr(dq))
dq.rotate(-2)
print('rot-2:', repr(dq))
print('pops:', dq.pop(), dq.popleft(), repr(dq), dq.count(3), dq.index(4))
dq2 = _collections.deque([1, 2])
dq2.extend([3, 4])
dq2.extendleft([0])
dq2.insert(2, 99)
dq2.remove(99)
dq2.reverse()
print('dq2:', repr(dq2), dq2 == _collections.deque([4, 3, 2, 1, 0]))

# deque maxlen overflow & wrap-around across maxlen=0, 1, 3 (< cap=8), and 8 (== cap=8)
for ml in [0, 1, 3, 8]:
    d_init = _collections.deque(range(1, 20), maxlen=ml)
    d_app = _collections.deque(maxlen=ml)
    for x in range(10, 150, 10):
        d_app.append(x)
    d_appl = _collections.deque(maxlen=ml)
    for x in range(10, 150, 10):
        d_appl.appendleft(x)
    d_ext = _collections.deque([1, 2], maxlen=ml)
    d_ext.extend(range(3, 18))
    d_ext.rotate(2)
    d_ext.rotate(-5)
    d_extl = _collections.deque([1, 2], maxlen=ml)
    d_extl.extendleft(range(3, 18))
    popped = []
    if len(d_ext) > 0:
        popped.append(d_ext.pop())
    if len(d_ext) > 0:
        popped.append(d_ext.popleft())
    d_ext.append(999)
    d_ext.appendleft(-1)
    print('ml', ml, repr(d_init), list(d_init), repr(d_app), repr(d_appl), repr(d_ext), popped, repr(d_extl))

dd = _collections.defaultdict(list, a=[1])
dd['b'].append(2)
dd['b'].append(3)
print('dd:', repr(dd), dd['a'], dd['b'], dd.default_factory)
dd_int = _collections.defaultdict(int)
dd_int['k'] += 5
print('dd_int:', dd_int['k'], dd_int['missing'])

counts = {}
_collections._count_elements(counts, ['x', 'y', 'x', 'z', 'x'])
print('counts:', counts)

# gc & atexit
print('gc:', gc.isenabled(), gc.get_threshold(), gc.collect())

def bye(msg):
    print('atexit:', msg)

atexit.register(bye, 'first')
atexit.register(bye, 'second')
print('atexit ncb:', atexit._ncallbacks())
