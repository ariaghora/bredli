/* canopy runtime: native core `atexit` (C in CPython: Modules/atexitmodule.c). Included by rt.c after rt_core_thread.inc.
 *
 * Implements register(func, *args, **kwargs), unregister(func), _clear(), _ncallbacks(), and _run_exitfuncs() (called in LIFO order
 * during rt_finish()). All callback records live in a GC-managed list scanned as a runtime root. */

static rt_list *atexit_cbs;
static void rt_atexit_run(void);

static rt_val atexit_register(rt_val *a, int64_t n)
{
    /* Called through rt_sig with 1 positional + varargs + varkw: a[0]=func, a[1]=args tuple, a[2]=kwargs dict. */
    (void)n;
    rt_val fn = a[0];
    if (!rt_val_truthy(rt_f3_callable(&fn, 1))) rt_fail("TypeError", "the first argument must be callable");
    if (!atexit_cbs) {
        atexit_cbs = rt_list_new();
        rt_gc_add_root(&atexit_cbs, sizeof atexit_cbs);
        rt_atexit_run_hook = rt_atexit_run;
    }
    rt_tuple *ent = rt_tuple_new(3);
    ent->items[0] = fn;
    ent->items[1] = a[1];
    ent->items[2] = a[2];
    rt_list_append(atexit_cbs, rt_val_tuple(ent));
    return fn;
}

static rt_val atexit_unregister(rt_val *a, int64_t n)
{
    if (n != 1) rt_fail_fmt("TypeError", "unregister() takes exactly one argument (%lld given)", (long long)n);
    if (!atexit_cbs || atexit_cbs->len == 0) return rt_val_none();
    rt_list *kept = rt_list_new();
    for (int64_t i = 0; i < atexit_cbs->len; i++) {
        rt_val ent = rt_list_item(atexit_cbs, i);
        if (!rt_val_eq(rt_val_tuple_ptr(ent)->items[0], a[0])) rt_list_append(kept, ent);
    }
    atexit_cbs = kept;
    return rt_val_none();
}

static rt_val atexit_clear(rt_val *a, int64_t n)
{
    (void)a;
    if (n != 0) rt_fail_fmt("TypeError", "_clear() takes no arguments (%lld given)", (long long)n);
    atexit_cbs = NULL;
    return rt_val_none();
}

static rt_val atexit_ncallbacks(rt_val *a, int64_t n)
{
    (void)a;
    if (n != 0) rt_fail_fmt("TypeError", "_ncallbacks() takes no arguments (%lld given)", (long long)n);
    return rt_val_int(atexit_cbs ? atexit_cbs->len : 0);
}

static void rt_atexit_run(void)
{
    while (atexit_cbs && atexit_cbs->len > 0) {
        rt_val ent = rt_list_item(atexit_cbs, atexit_cbs->len - 1);
        atexit_cbs->len--;
        rt_val fn = rt_val_tuple_ptr(ent)->items[0];
        rt_val pos_t = rt_val_tuple_ptr(ent)->items[1];
        rt_val kw_d = rt_val_tuple_ptr(ent)->items[2];
        rt_list *pos = rt_list_new();
        if (rt_val_is_tuple(pos_t)) {
            for (int64_t i = 0; i < rt_val_tuple_ptr(pos_t)->len; i++) rt_list_append(pos, rt_val_tuple_ptr(pos_t)->items[i]);
        }
        rt_try t;
        rt_try_push(&t);
        if (RT_SETJMP(t.jb) == 0) {
            (void)rt_call_ex(fn, pos, rt_val_is_dict(kw_d) ? rt_val_dict_ptr(kw_d) : NULL);
            rt_try_pop(&t);
        } else {
            (void)rt_try_caught(&t);
        }
    }
}

static rt_val atexit_run_exitfuncs(rt_val *a, int64_t n)
{
    (void)a;
    if (n != 0) rt_fail_fmt("TypeError", "_run_exitfuncs() takes no arguments (%lld given)", (long long)n);
    rt_atexit_run();
    return rt_val_none();
}

static const char *const atexit_reg_pnames[] = { "func" };
static const rt_sig atexit_reg_sig = { .nposonly = 1, .nkwonly = 0, .varargs = 1, .varkw = 1 };
static rt_func atexitf_register = {
    .fn = atexit_register, .name = "register", .nparams = 1, .ndefaults = 0, .defaults = NULL,
    .pnames = atexit_reg_pnames, .sig = &atexit_reg_sig,
};

SYS_FUNC(atexitf_unregister, atexit_unregister, "unregister");
SYS_FUNC(atexitf_clear, atexit_clear, "_clear");
SYS_FUNC(atexitf_ncallbacks, atexit_ncallbacks, "_ncallbacks");
SYS_FUNC(atexitf_run, atexit_run_exitfuncs, "_run_exitfuncs");

static void nm_build_atexit(rt_obj *m)
{
    nm_set(m, "register", sys_func_val(&atexitf_register));
    nm_set(m, "unregister", sys_func_val(&atexitf_unregister));
    nm_set(m, "_clear", sys_func_val(&atexitf_clear));
    nm_set(m, "_ncallbacks", sys_func_val(&atexitf_ncallbacks));
    nm_set(m, "_run_exitfuncs", sys_func_val(&atexitf_run));
}

void rt_reg_mod_atexit(void) { rt_native_register("atexit", nm_build_atexit); }
