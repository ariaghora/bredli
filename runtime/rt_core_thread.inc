/* canopy runtime: single-threaded native core `_thread` (C in CPython: Modules/_threadmodule.c). Included by rt.c after rt_core_time.inc.
 *
 * Supplies the single-threaded primitives CPython 3.15's reprlib, collections, functools, weakref, and pathlib need:
 *   allocate_lock, allocate, LockType, lock, RLock, get_ident, get_native_id, _get_main_thread_ident, _count,
 *   error (= RuntimeError), _local, TIMEOUT_MAX, stack_size, exit, exit_thread, daemon_threads_allowed.
 * Spawning OS threads (start_new_thread / start_new / start_joinable_thread) is not supported in single-threaded canopy and raises
 * NotImplementedError (docs/GAPS.md). */

#define THR_TIMEOUT_MAX 9223372036.0
#define THR_MAIN_IDENT 1

typedef struct rt_lock_obj {
    rt_obj hdr;
    int locked;
} rt_lock_obj;

typedef struct rt_rlock_obj {
    rt_obj hdr;
    int64_t count;
} rt_rlock_obj;

static rt_class thr_lock_class;
static rt_class thr_rlock_class;
rt_class rt_nc_thread_local;
static int thr_classes_ready;

static void thr_check_acquire_args(rt_val blocking_v, rt_val timeout_v, int *blocking_out, double *timeout_out)
{
    int blocking = rt_val_truthy(blocking_v) ? 1 : 0;
    double timeout = -1.0;
    if (rt_val_is_int(timeout_v) || rt_val_is_bool(timeout_v)) timeout = (double)rt_val_i48(timeout_v);
    else if (rt_val_is_float(timeout_v)) timeout = rt_val_flt(timeout_v);
    else if (rt_val_is_big(timeout_v)) timeout = rt_big_to_double(timeout_v);
    else rt_fail_fmt("TypeError", "must be real number, not %s", tag_name(timeout_v));
    if (isnan(timeout)) rt_fail("ValueError", "timeout value must be positive");
    if (!blocking && timeout != -1.0) rt_fail("ValueError", "can't specify a timeout for a non-blocking call");
    if (timeout < 0.0 && timeout != -1.0) rt_fail("ValueError", "timeout value must be positive");
    if (timeout > THR_TIMEOUT_MAX) rt_fail("OverflowError", "timeout value is too large");
    *blocking_out = blocking;
    *timeout_out = timeout;
}

/* ---------- LockType / lock ---------- */

static rt_lock_obj *lock_self(rt_val *a, int64_t n, const char *meth)
{
    if (n < 1 || !rt_val_is_obj(a[0]) || !rt_class_is_subclass(rt_val_obj_ptr(a[0])->cls, &thr_lock_class))
        rt_fail_fmt("TypeError", "descriptor '%s' requires a '_thread.lock' object", meth);
    return (rt_lock_obj *)rt_val_obj_ptr(a[0]);
}

static rt_val lock_acquire(rt_val *a, int64_t n)
{
    rt_lock_obj *lk = lock_self(a, n, "acquire");
    int blocking;
    double timeout;
    thr_check_acquire_args(a[1], a[2], &blocking, &timeout);
    if (!lk->locked) {
        lk->locked = 1;
        return rt_val_bool(1);
    }
    if (!blocking) return rt_val_bool(0);
    if (timeout >= 0.0) {
        if (timeout > 0.0) {
            rt_val sarg = rt_val_float(timeout);
            (void)tm_sleep(&sarg, 1);
        }
        return rt_val_bool(0);
    }
    rt_fail("RuntimeError", "cannot acquire already-locked _thread.lock in single-threaded canopy");
}

static rt_val lock_release(rt_val *a, int64_t n)
{
    rt_lock_obj *lk = lock_self(a, n, "release");
    if (n != 1) rt_fail_fmt("TypeError", "release() takes no arguments (%lld given)", (long long)(n - 1));
    if (!lk->locked) rt_fail("RuntimeError", "release unlocked lock");
    lk->locked = 0;
    return rt_val_none();
}

static rt_val lock_locked(rt_val *a, int64_t n)
{
    rt_lock_obj *lk = lock_self(a, n, "locked");
    if (n != 1) rt_fail_fmt("TypeError", "locked() takes no arguments (%lld given)", (long long)(n - 1));
    return rt_val_bool(lk->locked);
}

static rt_val lock_enter(rt_val *a, int64_t n)
{
    rt_val args[3] = { a[0], rt_val_bool(1), rt_val_float(-1.0) };
    (void)n;
    return lock_acquire(args, 3);
}

static rt_val lock_exit(rt_val *a, int64_t n)
{
    (void)n;
    return lock_release(a, 1);
}

static rt_val lock_repr(rt_val *a, int64_t n)
{
    rt_lock_obj *lk = lock_self(a, n, "__repr__");
    char buf[96];
    int len = snprintf(buf, sizeof buf, "<%s _thread.lock object at %p>", lk->locked ? "locked" : "unlocked", (void *)lk);
    return rt_val_str(make_str(buf, (size_t)len));
}

static rt_val lock_at_fork_reinit(rt_val *a, int64_t n)
{
    rt_lock_obj *lk = lock_self(a, n, "_at_fork_reinit");
    if (n != 1) rt_fail_fmt("TypeError", "_at_fork_reinit() takes no arguments (%lld given)", (long long)(n - 1));
    lk->locked = 0;
    return rt_val_none();
}

/* ---------- RLock ---------- */

static rt_rlock_obj *rlock_self(rt_val *a, int64_t n, const char *meth)
{
    if (n < 1 || !rt_val_is_obj(a[0]) || !rt_class_is_subclass(rt_val_obj_ptr(a[0])->cls, &thr_rlock_class))
        rt_fail_fmt("TypeError", "descriptor '%s' requires a '_thread.RLock' object", meth);
    return (rt_rlock_obj *)rt_val_obj_ptr(a[0]);
}

static rt_val rlock_init(rt_val *a, int64_t n)
{
    rt_rlock_obj *rk = rlock_self(a, n, "__init__");
    if (n != 1) rt_fail_fmt("TypeError", "RLock() takes no arguments (%lld given)", (long long)(n - 1));
    rk->count = 0;
    return rt_val_none();
}

static rt_val rlock_acquire(rt_val *a, int64_t n)
{
    rt_rlock_obj *rk = rlock_self(a, n, "acquire");
    int blocking;
    double timeout;
    thr_check_acquire_args(a[1], a[2], &blocking, &timeout);
    rk->count++;
    return rt_val_bool(1);
}

static rt_val rlock_release(rt_val *a, int64_t n)
{
    rt_rlock_obj *rk = rlock_self(a, n, "release");
    if (n != 1) rt_fail_fmt("TypeError", "release() takes no arguments (%lld given)", (long long)(n - 1));
    if (rk->count <= 0) rt_fail("RuntimeError", "cannot release un-acquired lock");
    rk->count--;
    return rt_val_none();
}

static rt_val rlock_is_owned(rt_val *a, int64_t n)
{
    rt_rlock_obj *rk = rlock_self(a, n, "_is_owned");
    if (n != 1) rt_fail_fmt("TypeError", "_is_owned() takes no arguments (%lld given)", (long long)(n - 1));
    return rt_val_bool(rk->count > 0);
}

static rt_val rlock_release_save(rt_val *a, int64_t n)
{
    rt_rlock_obj *rk = rlock_self(a, n, "_release_save");
    if (rk->count <= 0) rt_fail("RuntimeError", "cannot release un-acquired lock");
    rt_tuple *t = rt_tuple_new(2);
    t->items[0] = rt_val_int(rk->count);
    t->items[1] = rt_val_int(THR_MAIN_IDENT);
    rk->count = 0;
    return rt_val_tuple(t);
}

static rt_val rlock_acquire_restore(rt_val *a, int64_t n)
{
    rt_rlock_obj *rk = rlock_self(a, n, "_acquire_restore");
    if (n != 2 || !rt_val_is_tuple(a[1]) || rt_val_tuple_ptr(a[1])->len != 2) rt_fail("TypeError", "expected a 2-tuple");
    rk->count = tm_int_arg(rt_val_tuple_ptr(a[1])->items[0]);
    return rt_val_none();
}

static rt_val rlock_enter(rt_val *a, int64_t n)
{
    rt_rlock_obj *rk = rlock_self(a, n, "__enter__");
    (void)n;
    rk->count++;
    return rt_val_bool(1);
}

static rt_val rlock_exit(rt_val *a, int64_t n)
{
    (void)n;
    return rlock_release(a, 1);
}

static rt_val rlock_repr(rt_val *a, int64_t n)
{
    rt_rlock_obj *rk = rlock_self(a, n, "__repr__");
    char buf[128];
    int len = snprintf(buf, sizeof buf, "<%s _thread.RLock object owner=%d count=%lld at %p>",
        rk->count > 0 ? "locked" : "unlocked", rk->count > 0 ? THR_MAIN_IDENT : 0, (long long)rk->count, (void *)rk);
    return rt_val_str(make_str(buf, (size_t)len));
}

static rt_val rlock_at_fork_reinit(rt_val *a, int64_t n)
{
    rt_rlock_obj *rk = rlock_self(a, n, "_at_fork_reinit");
    if (n != 1) rt_fail_fmt("TypeError", "_at_fork_reinit() takes no arguments (%lld given)", (long long)(n - 1));
    rk->count = 0;
    return rt_val_none();
}

static rt_val rlock_locked(rt_val *a, int64_t n)
{
    rt_rlock_obj *rk = rlock_self(a, n, "locked");
    if (n != 1) rt_fail_fmt("TypeError", "locked() takes no arguments (%lld given)", (long long)(n - 1));
    return rt_val_bool(rk->count > 0);
}

/* ---------- Module functions ---------- */

static void thr_init_classes(void);

static rt_val thr_allocate_lock(rt_val *a, int64_t n)
{
    (void)a;
    if (n != 0) rt_fail_fmt("TypeError", "allocate_lock() takes no arguments (%lld given)", (long long)n);
    thr_init_classes();
    rt_lock_obj *lk = (rt_lock_obj *)rt_obj_new(&thr_lock_class, sizeof *lk);
    lk->locked = 0;
    return rt_val_obj(&lk->hdr);
}

static rt_val thr_get_ident(rt_val *a, int64_t n)
{
    (void)a;
    if (n != 0) rt_fail_fmt("TypeError", "get_ident() takes no arguments (%lld given)", (long long)n);
    return rt_val_int(THR_MAIN_IDENT);
}

static rt_val thr_count(rt_val *a, int64_t n)
{
    (void)a;
    if (n != 0) rt_fail_fmt("TypeError", "_count() takes no arguments (%lld given)", (long long)n);
    return rt_val_int(0);
}

static rt_val thr_stack_size(rt_val *a, int64_t n)
{
    if (n > 1) rt_fail_fmt("TypeError", "stack_size expected at most 1 argument, got %lld", (long long)n);
    if (n == 1) {
        int64_t sz = tm_int_arg(a[0]);
        if (sz < 0) rt_fail("ValueError", "size must be 0 or a positive value");
    }
    return rt_val_int(0);
}

static rt_val thr_exit(rt_val *a, int64_t n)
{
    (void)a;
    if (n != 0) rt_fail_fmt("TypeError", "exit() takes no arguments (%lld given)", (long long)n);
    rt_fail("SystemExit", "");
}

static rt_val thr_start_unsupported(rt_val *a, int64_t n)
{
    (void)a;
    (void)n;
    rt_fail("NotImplementedError", "canopy is single-threaded: spawning OS threads via _thread.start_new_thread() is not supported");
}

static rt_val thr_interrupt_main(rt_val *a, int64_t n)
{
    (void)a;
    (void)n;
    rt_fail("KeyboardInterrupt", "");
}

static const char *const lock_acq_pnames[] = { "self", "blocking", "timeout" };
static rt_val lock_acq_defaults[2];
static rt_func thrf_lock_acq = { .fn = lock_acquire, .name = "lock.acquire", .nparams = 3, .ndefaults = 2, .defaults = lock_acq_defaults, .pnames = lock_acq_pnames };
static rt_func thrf_rlock_acq = { .fn = rlock_acquire, .name = "RLock.acquire", .nparams = 3, .ndefaults = 2, .defaults = lock_acq_defaults, .pnames = lock_acq_pnames };

SYS_FUNC(thrf_lock_rel, lock_release, "lock.release");
SYS_FUNC(thrf_lock_locked, lock_locked, "lock.locked");
SYS_FUNC(thrf_lock_enter, lock_enter, "lock.__enter__");
SYS_FUNC(thrf_lock_exit, lock_exit, "lock.__exit__");
SYS_FUNC(thrf_lock_repr, lock_repr, "lock.__repr__");
SYS_FUNC(thrf_lock_reinit, lock_at_fork_reinit, "lock._at_fork_reinit");

SYS_FUNC(thrf_rlock_init, rlock_init, "RLock.__init__");
SYS_FUNC(thrf_rlock_rel, rlock_release, "RLock.release");
SYS_FUNC(thrf_rlock_owned, rlock_is_owned, "RLock._is_owned");
SYS_FUNC(thrf_rlock_relsave, rlock_release_save, "RLock._release_save");
SYS_FUNC(thrf_rlock_acqrest, rlock_acquire_restore, "RLock._acquire_restore");
SYS_FUNC(thrf_rlock_enter, rlock_enter, "RLock.__enter__");
SYS_FUNC(thrf_rlock_exit, rlock_exit, "RLock.__exit__");
SYS_FUNC(thrf_rlock_repr, rlock_repr, "RLock.__repr__");
SYS_FUNC(thrf_rlock_reinit, rlock_at_fork_reinit, "RLock._at_fork_reinit");
SYS_FUNC(thrf_rlock_locked, rlock_locked, "RLock.locked");

SYS_FUNC(thrf_alloc_lock, thr_allocate_lock, "allocate_lock");
SYS_FUNC(thrf_get_ident, thr_get_ident, "get_ident");
SYS_FUNC(thrf_count, thr_count, "_count");
SYS_FUNC(thrf_stack_size, thr_stack_size, "stack_size");
SYS_FUNC(thrf_exit, thr_exit, "exit");
SYS_FUNC(thrf_start_unsup, thr_start_unsupported, "start_new_thread");
SYS_FUNC(thrf_interrupt, thr_interrupt_main, "interrupt_main");

static rt_slot thr_lock_slots[] = {
    IOS("acquire", thrf_lock_acq), IOS("acquire_lock", thrf_lock_acq),
    IOS("release", thrf_lock_rel), IOS("release_lock", thrf_lock_rel),
    IOS("locked", thrf_lock_locked), IOS("locked_lock", thrf_lock_locked),
    IOS("__enter__", thrf_lock_enter), IOS("__exit__", thrf_lock_exit), IOS("__repr__", thrf_lock_repr),
    IOS("_at_fork_reinit", thrf_lock_reinit),
};

static rt_slot thr_rlock_slots[] = {
    IOS("__init__", thrf_rlock_init), IOS("acquire", thrf_rlock_acq), IOS("release", thrf_rlock_rel),
    IOS("locked", thrf_rlock_locked),
    IOS("_is_owned", thrf_rlock_owned), IOS("_release_save", thrf_rlock_relsave), IOS("_acquire_restore", thrf_rlock_acqrest),
    IOS("__enter__", thrf_rlock_enter), IOS("__exit__", thrf_rlock_exit), IOS("__repr__", thrf_rlock_repr),
    IOS("_at_fork_reinit", thrf_rlock_reinit),
};

static rt_class thr_lock_class = {
    .name = "lock",
    .slots = thr_lock_slots,
    .nslots = (int32_t)(sizeof thr_lock_slots / sizeof thr_lock_slots[0]),
    .size = sizeof(rt_lock_obj),
};

static rt_class thr_rlock_class = {
    .name = "RLock",
    .slots = thr_rlock_slots,
    .nslots = (int32_t)(sizeof thr_rlock_slots / sizeof thr_rlock_slots[0]),
    .size = sizeof(rt_rlock_obj),
};

rt_class rt_nc_thread_local = { .name = "_local", .size = sizeof(rt_obj) };

static rt_class thr_ehargs_class;

static rt_val thr_ehargs_init(rt_val *a, int64_t n)
{
    if (n != 2) rt_fail_fmt("TypeError", "_ExceptHookArgs() takes 1 argument (%lld given)", (long long)(n - 1));
    if (!rt_val_is_obj(a[0]) || !rt_class_is_subclass(rt_val_obj_ptr(a[0])->cls, &thr_ehargs_class))
        rt_fail("TypeError", "descriptor '__init__' requires a '_thread._ExceptHookArgs' object");
    rt_iter it = rt_val_iter(a[1]);
    rt_val item, vals[4];
    int64_t cnt = 0;
    while (rt_iter_next(&it, &item)) {
        if (cnt < 4) vals[cnt] = item;
        cnt++;
    }
    if (cnt != 4) rt_fail_fmt("TypeError", "_thread._ExceptHookArgs() takes a 4-sequence (%lld-sequence given)", (long long)cnt);
    rt_pobj *po = (rt_pobj *)rt_val_obj_ptr(a[0]);
    po->payload = rt_val_tuple(rt_tuple_from(4, vals));
    rt_obj_extra_put(rt_val_obj_ptr(a[0]), rt_name_c("exc_type"), vals[0]);
    rt_obj_extra_put(rt_val_obj_ptr(a[0]), rt_name_c("exc_value"), vals[1]);
    rt_obj_extra_put(rt_val_obj_ptr(a[0]), rt_name_c("exc_traceback"), vals[2]);
    rt_obj_extra_put(rt_val_obj_ptr(a[0]), rt_name_c("thread"), vals[3]);
    return rt_val_none();
}

static rt_val thr_ehargs_repr(rt_val *a, int64_t n)
{
    if (n < 1 || !rt_val_is_obj(a[0]) || !rt_class_is_subclass(rt_val_obj_ptr(a[0])->cls, &thr_ehargs_class))
        rt_fail("TypeError", "descriptor '__repr__' requires a '_thread._ExceptHookArgs' object");
    rt_pobj *po = (rt_pobj *)rt_val_obj_ptr(a[0]);
    rt_tuple *t = rt_val_is_tuple(po->payload) ? rt_val_tuple_ptr(po->payload) : NULL;
    const char *labels[4] = { "exc_type=", ", exc_value=", ", exc_traceback=", ", thread=" };
    size_t mark = g_sb.len;
    sb_puts("_thread._ExceptHookArgs(");
    for (int i = 0; i < 4; i++) {
        sb_puts(labels[i]);
        rt_val v = (t && i < t->len) ? t->items[i] : rt_val_none();
        rt_str r = rt_val_repr(v);
        sb_put(r.p, (size_t)r.len);
    }
    sb_putc(')');
    return rt_val_str(sb_take(mark));
}

static rt_val thr_excepthook(rt_val *a, int64_t n)
{
    if (n != 1) rt_fail_fmt("TypeError", "_excepthook() takes exactly 1 argument (%lld given)", (long long)n);
    rt_val et = rt_val_getattr(a[0], rt_name_c("exc_type"));
    if (rt_val_is_class(et) && rt_class_is_subclass(rt_val_class_ptr(et), &rt_exc_SystemExit)) return rt_val_none();
    rt_val ev = rt_val_getattr(a[0], rt_name_c("exc_value"));
    rt_str es = rt_val_to_str(ev);
    const char *ename = rt_val_is_class(et) ? rt_val_class_ptr(et)->name : "Exception";
    fprintf(stderr, "Exception in thread:\n%s: %.*s\n", ename, (int)es.len, es.p);
    return rt_val_none();
}

SYS_FUNC(thrf_ehargs_init, thr_ehargs_init, "_ExceptHookArgs.__init__");
SYS_FUNC(thrf_ehargs_repr, thr_ehargs_repr, "_ExceptHookArgs.__repr__");
SYS_FUNC(thrf_excepthook, thr_excepthook, "_excepthook");

static rt_slot thr_ehargs_slots[] = {
    IOS("__init__", thrf_ehargs_init),
    IOS("__repr__", thrf_ehargs_repr),
};
static rt_class *thr_ehargs_bases[1] = { &rt_type_tuple };
static rt_class thr_ehargs_class = {
    .name = "_ExceptHookArgs",
    .slots = thr_ehargs_slots,
    .nslots = 2,
    .size = sizeof(rt_pobj),
    .bases = thr_ehargs_bases,
    .nbases = 1,
};

typedef struct {
    rt_obj hdr;
    int64_t ident;
    int done;
} rt_thr_handle_obj;

static rt_class thr_handle_class;

static rt_thr_handle_obj *thr_handle_self(rt_val *a, int64_t n, const char *meth)
{
    if (n < 1 || !rt_val_is_obj(a[0]) || !rt_class_is_subclass(rt_val_obj_ptr(a[0])->cls, &thr_handle_class))
        rt_fail_fmt("TypeError", "descriptor '%s' requires a '_thread._ThreadHandle' object", meth);
    return (rt_thr_handle_obj *)rt_val_obj_ptr(a[0]);
}

static rt_val thr_handle_is_done(rt_val *a, int64_t n)
{
    rt_thr_handle_obj *h = thr_handle_self(a, n, "is_done");
    if (n != 1) rt_fail_fmt("TypeError", "is_done() takes no arguments (%lld given)", (long long)(n - 1));
    return rt_val_bool(h->done != 0);
}

static rt_val thr_handle_set_done(rt_val *a, int64_t n)
{
    rt_thr_handle_obj *h = thr_handle_self(a, n, "_set_done");
    if (n != 1) rt_fail_fmt("TypeError", "_set_done() takes no arguments (%lld given)", (long long)(n - 1));
    h->done = 1;
    return rt_val_none();
}

static rt_val thr_handle_join(rt_val *a, int64_t n)
{
    (void)thr_handle_self(a, n, "join");
    if (n > 2) rt_fail_fmt("TypeError", "join() takes at most 1 argument (%lld given)", (long long)(n - 1));
    return rt_val_none();
}

static rt_val thr_make_handle(rt_val *a, int64_t n)
{
    if (n != 1) rt_fail_fmt("TypeError", "_make_thread_handle() takes exactly 1 argument (%lld given)", (long long)n);
    rt_thr_handle_obj *h = (rt_thr_handle_obj *)rt_obj_new(&thr_handle_class, sizeof *h);
    h->ident = rt_val_as_int(a[0]);
    h->done = 0;
    ntab_put((ntab **)&h->hdr.extra, rt_name_c("ident"), rt_val_int(h->ident));
    return rt_val_obj(&h->hdr);
}

static rt_val thr_shutdown_fn(rt_val *a, int64_t n)
{
    (void)a;
    if (n != 0) rt_fail_fmt("TypeError", "_shutdown() takes no arguments (%lld given)", (long long)n);
    return rt_val_none();
}

static rt_val thr_is_main_interp(rt_val *a, int64_t n)
{
    (void)a;
    if (n != 0) rt_fail_fmt("TypeError", "_is_main_interpreter() takes no arguments (%lld given)", (long long)n);
    return rt_val_bool(1);
}

SYS_FUNC(thrf_handle_is_done, thr_handle_is_done, "_ThreadHandle.is_done");
SYS_FUNC(thrf_handle_set_done, thr_handle_set_done, "_ThreadHandle._set_done");
SYS_FUNC(thrf_handle_join, thr_handle_join, "_ThreadHandle.join");
SYS_FUNC(thrf_make_handle, thr_make_handle, "_make_thread_handle");
SYS_FUNC(thrf_shutdown, thr_shutdown_fn, "_shutdown");
SYS_FUNC(thrf_is_main_interp, thr_is_main_interp, "_is_main_interpreter");

static rt_slot thr_handle_slots[] = {
    IOS("is_done", thrf_handle_is_done),
    IOS("_set_done", thrf_handle_set_done),
    IOS("join", thrf_handle_join),
};
static rt_class thr_handle_class = {
    .name = "_ThreadHandle",
    .slots = thr_handle_slots,
    .nslots = 3,
    .size = sizeof(rt_thr_handle_obj),
};

static void thr_init_classes(void)
{
    if (thr_classes_ready) return;
    thr_classes_ready = 1;
    lock_acq_defaults[0] = rt_val_bool(1);
    lock_acq_defaults[1] = rt_val_float(-1.0);
    thr_lock_class.ready |= RT_CLS_GC_EXACT;
    thr_rlock_class.ready |= RT_CLS_GC_EXACT;
    rt_class_init(&thr_lock_class);
    rt_class_init(&thr_rlock_class);
    rt_class_init(&rt_nc_thread_local);
    rt_class_init(&thr_handle_class);
    rt_cls_enable();
    rt_class_init(&thr_ehargs_class);
    ntab_put((ntab **)&thr_ehargs_class.extra, rt_name_c("n_fields"), rt_val_int(4));
    ntab_put((ntab **)&thr_ehargs_class.extra, rt_name_c("n_sequence_fields"), rt_val_int(4));
    ntab_put((ntab **)&thr_ehargs_class.extra, rt_name_c("n_unnamed_fields"), rt_val_int(0));
    rt_gc_class_wb(&thr_ehargs_class);
}

static void nm_build_thread(rt_obj *m)
{
    thr_init_classes();
    nm_set(m, "error", rt_val_class(&rt_exc_RuntimeError));
    nm_set(m, "LockType", rt_val_class(&thr_lock_class));
    nm_set(m, "lock", rt_val_class(&thr_lock_class));
    nm_set(m, "RLock", rt_val_class(&thr_rlock_class));
    nm_set(m, "_local", rt_val_class(&rt_nc_thread_local));
    nm_set(m, "TIMEOUT_MAX", rt_val_float(THR_TIMEOUT_MAX));
    nm_set(m, "daemon_threads_allowed", rt_val_bool(1));
    nm_set(m, "allocate_lock", sys_func_val(&thrf_alloc_lock));
    nm_set(m, "allocate", sys_func_val(&thrf_alloc_lock));
    nm_set(m, "get_ident", sys_func_val(&thrf_get_ident));
    nm_set(m, "get_native_id", sys_func_val(&thrf_get_ident));
    nm_set(m, "_get_main_thread_ident", sys_func_val(&thrf_get_ident));
    nm_set(m, "_count", sys_func_val(&thrf_count));
    nm_set(m, "stack_size", sys_func_val(&thrf_stack_size));
    nm_set(m, "exit", sys_func_val(&thrf_exit));
    nm_set(m, "exit_thread", sys_func_val(&thrf_exit));
    nm_set(m, "start_new_thread", sys_func_val(&thrf_start_unsup));
    nm_set(m, "start_new", sys_func_val(&thrf_start_unsup));
    nm_set(m, "start_joinable_thread", sys_func_val(&thrf_start_unsup));
    nm_set(m, "interrupt_main", sys_func_val(&thrf_interrupt));
    nm_set(m, "_excepthook", sys_func_val(&thrf_excepthook));
    nm_set(m, "_ExceptHookArgs", rt_val_class(&thr_ehargs_class));
    nm_set(m, "_shutdown", sys_func_val(&thrf_shutdown));
    nm_set(m, "_is_main_interpreter", sys_func_val(&thrf_is_main_interp));
    nm_set(m, "_ThreadHandle", rt_val_class(&thr_handle_class));
    nm_set(m, "_make_thread_handle", sys_func_val(&thrf_make_handle));
}

void rt_reg_mod__thread(void) { rt_native_register("_thread", nm_build_thread); }
