/* canopy runtime: native core `gc` (C in CPython: Modules/gcmodule.c). Included by rt.c after rt_core_atexit.inc.
 *
 * Exposes collect(), enable(), disable(), isenabled(), get_threshold(), set_threshold(), is_tracked(), is_finalized(),
 * get_count(), and callbacks/garbage lists backed by canopy's mark-sweep GC (runtime/rt_gc.inc). */

static int gc_py_enabled = 1;
static int64_t gc_py_t0 = 2000, gc_py_t1 = 10, gc_py_t2 = 10;

static void gc_collect_check_args(rt_val *a, int64_t n)
{
    if (n > 1) rt_fail_fmt("TypeError", "collect expected at most 1 argument, got %lld", (long long)n);
    if (n == 1) (void)tm_int_arg(a[0]);
}
static void (*volatile gc_collect_check_args_fp)(rt_val *, int64_t) = gc_collect_check_args;

static rt_val gc_mod_collect(rt_val *a, int64_t n)
{
    if (n != 0) gc_collect_check_args_fp(a, n);
    rt_gc_collect();
    return rt_val_int(0);
}

static rt_val gc_mod_enable(rt_val *a, int64_t n)
{
    (void)a;
    if (n != 0) rt_fail_fmt("TypeError", "enable() takes no arguments (%lld given)", (long long)n);
    gc_py_enabled = 1;
    return rt_val_none();
}

static rt_val gc_mod_disable(rt_val *a, int64_t n)
{
    (void)a;
    if (n != 0) rt_fail_fmt("TypeError", "disable() takes no arguments (%lld given)", (long long)n);
    gc_py_enabled = 0;
    return rt_val_none();
}

static rt_val gc_mod_isenabled(rt_val *a, int64_t n)
{
    (void)a;
    if (n != 0) rt_fail_fmt("TypeError", "isenabled() takes no arguments (%lld given)", (long long)n);
    return rt_val_bool(gc_py_enabled);
}

static rt_val gc_mod_get_threshold(rt_val *a, int64_t n)
{
    (void)a;
    if (n != 0) rt_fail_fmt("TypeError", "get_threshold() takes no arguments (%lld given)", (long long)n);
    rt_tuple *t = rt_tuple_new(3);
    t->items[0] = rt_val_int(gc_py_t0);
    t->items[1] = rt_val_int(gc_py_t1);
    t->items[2] = rt_val_int(gc_py_t2);
    return rt_val_tuple(t);
}

static rt_val gc_mod_set_threshold(rt_val *a, int64_t n)
{
    if (n < 1 || n > 3) rt_fail_fmt("TypeError", "set_threshold() takes from 1 to 3 arguments (%lld given)", (long long)n);
    gc_py_t0 = tm_int_arg(a[0]);
    if (n >= 2) gc_py_t1 = tm_int_arg(a[1]);
    if (n >= 3) gc_py_t2 = tm_int_arg(a[2]);
    return rt_val_none();
}

static rt_val gc_mod_get_count(rt_val *a, int64_t n)
{
    (void)a;
    if (n != 0) rt_fail_fmt("TypeError", "get_count() takes no arguments (%lld given)", (long long)n);
    rt_tuple *t = rt_tuple_new(3);
    t->items[0] = rt_val_int(0);
    t->items[1] = rt_val_int(0);
    t->items[2] = rt_val_int(0);
    return rt_val_tuple(t);
}

static rt_val gc_mod_is_tracked(rt_val *a, int64_t n)
{
    if (n != 1) rt_fail_fmt("TypeError", "is_tracked() takes exactly one argument (%lld given)", (long long)n);
    int t = rt_val_tag(a[0]);
    return rt_val_bool(t == RT_T_LIST || t == RT_T_DICT || t == RT_T_SET || t == RT_T_TUPLE || t == RT_T_OBJ || t == RT_T_CLASS);
}

static rt_val gc_mod_is_finalized(rt_val *a, int64_t n)
{
    (void)a;
    if (n != 1) rt_fail_fmt("TypeError", "is_finalized() takes exactly one argument (%lld given)", (long long)n);
    return rt_val_bool(0);
}

SYS_FUNC(gcf_collect, gc_mod_collect, "collect");
SYS_FUNC(gcf_enable, gc_mod_enable, "enable");
SYS_FUNC(gcf_disable, gc_mod_disable, "disable");
SYS_FUNC(gcf_isenabled, gc_mod_isenabled, "isenabled");
SYS_FUNC(gcf_get_threshold, gc_mod_get_threshold, "get_threshold");
SYS_FUNC(gcf_set_threshold, gc_mod_set_threshold, "set_threshold");
SYS_FUNC(gcf_get_count, gc_mod_get_count, "get_count");
SYS_FUNC(gcf_is_tracked, gc_mod_is_tracked, "is_tracked");
SYS_FUNC(gcf_is_finalized, gc_mod_is_finalized, "is_finalized");

static void nm_build_gc(rt_obj *m)
{
    nm_set(m, "collect", sys_func_val(&gcf_collect));
    nm_set(m, "enable", sys_func_val(&gcf_enable));
    nm_set(m, "disable", sys_func_val(&gcf_disable));
    nm_set(m, "isenabled", sys_func_val(&gcf_isenabled));
    nm_set(m, "get_threshold", sys_func_val(&gcf_get_threshold));
    nm_set(m, "set_threshold", sys_func_val(&gcf_set_threshold));
    nm_set(m, "get_count", sys_func_val(&gcf_get_count));
    nm_set(m, "is_tracked", sys_func_val(&gcf_is_tracked));
    nm_set(m, "is_finalized", sys_func_val(&gcf_is_finalized));
    nm_set(m, "callbacks", rt_val_list(rt_list_new()));
    nm_set(m, "garbage", rt_val_list(rt_list_new()));
}

void rt_reg_mod_gc(void) { rt_native_register("gc", nm_build_gc); }
