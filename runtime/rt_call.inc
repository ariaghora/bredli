/* canopy runtime: user-class dunder dispatch, keyword call binding (rt_call_kw),
 * attribute store/delete (rt_val_setattr/rt_val_delattr), and method call dispatch (rt_obj_call_method).
 * Plain ISO C11. Included by runtime/rt_obj.c after rt_inst.inc. */

/* ---------- special methods of user classes ---------- */

/* ---------- calls with keyword arguments ---------- */

static _Noreturn void kw_missing(const rt_func *fn, const bool *set)
{
    int64_t required = fn->nparams - fn->ndefaults, miss = 0;
    for (int64_t i = 0; i < required; i++) if (!set[i]) miss++;
    char b[24];
    size_t mark = g_sb.len;
    sb_puts(fn->name ? fn->name : "?");
    sb_puts("() missing ");
    sb_put(b, fmt_int(miss, b));
    sb_puts(miss == 1 ? " required positional argument: " : " required positional arguments: ");
    int64_t k = 0;
    for (int64_t i = 0; i < required; i++) {
        if (set[i]) continue;
        if (k > 0) sb_puts(miss == 2 ? " and " : k == miss - 1 ? ", and " : ", ");
        sb_putc('\'');
        sb_puts(fn->pnames ? fn->pnames[i] : "?");
        sb_putc('\'');
        k++;
    }
    rt_fail_str("TypeError", sb_take(mark));
}

rt_val call_func_kw(const rt_func *fn, rt_val *pos, int64_t npos, const char *const *kn, rt_val *kv, int64_t nkw)
{
    if (fn->sig) {
        int64_t n;
        rt_val sbuf[16];
        rt_val *full = bind_sig(fn, pos, npos, kn, kv, nkw, &n, sbuf, 16);
        return invoke_func(fn, full, n);
    }
    {
        rt_val native;
        if (rt_cls_ops && rt_cls_ops->native_kw(fn, pos, npos, kn, kv, nkw, &native)) return native;
    }
    if (fn->nparams < 0 || !fn->pnames) rt_fail_fmt("TypeError", "%s() takes no keyword arguments", fn->name ? fn->name : "?");
    int64_t n = fn->nparams;
    if (npos > n) arg_count_fail(fn, npos);
    rt_val fbuf[16];
    bool set_buf[32];
    rt_val *full = n <= 16 ? fbuf : rt_alloc((size_t)n * sizeof(rt_val));
    bool *set = n <= 32 ? set_buf : rt_alloc_atomic((size_t)n);
    if (n > 0) memset(set, 0, (size_t)n);
    for (int64_t i = 0; i < npos; i++) { full[i] = pos[i]; set[i] = true; }
    for (int64_t j = 0; j < nkw; j++) {
        int64_t idx = -1;
        for (int64_t i = 0; i < n; i++) if (strcmp(fn->pnames[i], kn[j]) == 0) { idx = i; break; }
        if (idx < 0) kw_unexpected(fn, kn[j], 0);
        if (set[idx]) rt_fail_fmt("TypeError", "%s() got multiple values for argument '%s'", fn->name ? fn->name : "?", kn[j]);
        full[idx] = kv[j];
        set[idx] = true;
    }
    int64_t required = n - fn->ndefaults;
    for (int64_t i = 0; i < n; i++) {
        if (set[i]) continue;
        if (i < required) kw_missing(fn, set);
        full[i] = fn->defaults[i - required];
    }
    return invoke_func(fn, full, n);
}

static rt_val type_construct_dict(rt_val *a, int64_t n);
static rt_val type_construct_sentinel_kw(rt_val *a, int64_t n, const char *const *kn, rt_val *kv, int64_t nkw);

rt_val rt_call_kw(rt_val f, rt_val *args, int64_t nargs, const char *const *kn, rt_val *kv, int64_t nkw)
{
    if (nkw == 0) return rt_val_call(f, args, nargs);
    switch (f.tag) {
    case RT_T_FUNC: return call_func_kw(f.v.fn, args, nargs, kn, kv, nkw);
    case RT_T_BOUND: {
        rt_val bout;
        if (bm_bound_call_kw(f.v.m->self, f.v.m->fn, args, nargs, kn, kv, nkw, &bout)) return bout;
        rt_val sbuf[16];
        rt_val *buf = nargs < 16 ? sbuf : rt_alloc((size_t)(nargs + 1) * sizeof(rt_val));
        buf[0] = f.v.m->self;
        for (int64_t i = 0; i < nargs; i++) buf[i + 1] = args[i];
        return rt_call_kw(f.v.m->fn, buf, nargs + 1, kn, kv, nkw);
    }
    case RT_T_CLASS: {
        rt_class *c = f.v.c;
        class_ready(c);
        rt_val init_fn;
        if (rt_cls_ops) {
            rt_val made;
            if (rt_cls_ops->construct_hook(c, args, nargs, kn, kv, nkw, &made)) return made;
        }
        if (c->is_exc && !rt_exc_inited) rt_exc_init();
        if (c == &rt_type_complex) return rt_complex_construct_kw(args, nargs, kn, kv, nkw);
        if (c == &rt_type_sentinel) return type_construct_sentinel_kw(args, nargs, kn, kv, nkw);
        if (c == &rt_type_dict || c == &rt_type_frozendict) {
            rt_val dv = type_construct_dict(args, nargs);
            for (int64_t i = 0; i < nkw; i++) {
                rt_str ks = { kn[i], (int64_t)strlen(kn[i]) };
                rt_dict_set(dv.v.d, rt_val_str(ks), kv[i]);
            }
            if (c == &rt_type_frozendict) dv.v.d->proxy = true;
            return dv;
        }
        bool has_init = !c->construct && mro_method(c, rt_wk(RT_WK_INIT), &init_fn);
        if (!has_init) rt_fail_fmt("TypeError", "%s() takes no arguments", c->name);
        rt_val self = c->is_exc ? exc_new_instance(c, args, nargs) : rt_cls_ops ? rt_cls_ops->alloc(c, args, nargs) : rt_val_obj(rt_obj_new(c, c->size));
        rt_enter();
        rt_val r = call_special_kw(self, c, init_fn, args, nargs, kn, kv, nkw);
        rt_leave();
        if (r.tag != RT_T_NONE) rt_fail_fmt("TypeError", "__init__() should return None, not '%s'", tag_name(r));
        return self;
    }
    case RT_T_OBJ: {
        rt_val fn;
        if (descr_live && descr_kind(f) == 3) return rt_call_kw(descr_static_fn(f), args, nargs, kn, kv, nkw);
        if (mro_method(f.v.o->cls, rt_wk(RT_WK_CALL), &fn)) {
            return call_special_kw(f, f.v.o->cls, fn, args, nargs, kn, kv, nkw);
        }
        rt_fail_fmt("TypeError", "'%s' object is not callable", tag_name(f));
    }
    default: rt_fail_fmt("TypeError", "'%s' object is not callable", tag_name(f));
    }
}

rt_class notimpl_cls = { .name = "NotImplementedType", .ready = RT_CLS_BUILTIN };
static rt_obj notimpl_obj = { &notimpl_cls, NULL };
rt_val rt_not_implemented(void) { return rt_val_obj(&notimpl_obj); }
rt_class ellipsis_cls = { .name = "ellipsis", .ready = RT_CLS_BUILTIN };
static rt_obj ellipsis_obj = { &ellipsis_cls, NULL };
rt_val rt_ellipsis(void) { return rt_val_obj(&ellipsis_obj); }

void rt_class_init(rt_class *c) { class_ready(c); }

/* The builtin types called through a class value (`key=int`, `f = float; f(x)`, `type(x)(y)`): CPython's argument counts, conversions and
 * errors. Called by name, int(s, base) and dict(a=1) are compile errors; keyword arguments through a value are one too. The one form that
 * is not modelled is type(name, bases, dict), which creates a class at run time (docs/GAPS.md). */
static _Noreturn void construct_too_many(const char *type, int64_t most, int64_t n)
{
    rt_fail_fmt("TypeError", "%s expected at most %lld argument%s, got %lld", type, (long long)most, most == 1 ? "" : "s", (long long)n);
}

static rt_val type_construct_int(rt_val *a, int64_t n)
{
    if (n == 0) return rt_val_int(0);
    if (n == 1) return rt_val_to_int(a[0]);
    if (n > 2) construct_too_many("int", 2, n);
    rt_val bv = a[1];
    if (bv.tag == RT_T_OBJ) {
        rt_val idx;
        if (obj_dunder_nm(bv, rt_wk(RT_WK_INDEX), NULL, 0, &idx) && (idx.tag == RT_T_INT || idx.tag == RT_T_BOOL || idx.tag == RT_T_BIG)) bv = idx;
        else if (rt_cls_ops && rt_cls_ops->pl_unwrap_tag(&bv, RT_T_INT)) { /* unwrapped int subclass */ }
    }
    if (bv.tag == RT_T_BIG) rt_fail("ValueError", "int() base must be >= 2 and <= 36, or 0");
    if (bv.tag != RT_T_INT && bv.tag != RT_T_BOOL) rt_fail_fmt("TypeError", "'%s' object cannot be interpreted as an integer", tag_name(a[1]));
    int64_t base = bv.tag == RT_T_BOOL ? (bv.v.b ? 1 : 0) : bv.v.i;
    if ((base != 0 && base < 2) || base > 36) rt_fail("ValueError", "int() base must be >= 2 and <= 36, or 0");
    if (a[0].tag == RT_T_STR) return rt_str_to_pint_base(*a[0].v.s, (int)base, 0);
    if (RT_BYTESLIKE_P(a[0])) {
        rt_str bs = { (const char *)a[0].v.by->p, a[0].v.by->len };
        return rt_str_to_pint_base(bs, (int)base, 1);
    }
    if (a[0].tag == RT_T_OBJ && rt_cls_ops) {
        rt_val su = a[0];
        if (rt_cls_ops->pl_unwrap_tag(&su, RT_T_STR)) return rt_str_to_pint_base(*su.v.s, (int)base, 0);
        if (rt_cls_ops->pl_unwrap_tag(&su, RT_T_BYTES) || rt_cls_ops->pl_unwrap_tag(&su, RT_T_BYTEARRAY)) {
            rt_str bs = { (const char *)su.v.by->p, su.v.by->len };
            return rt_str_to_pint_base(bs, (int)base, 1);
        }
    }
    rt_fail("TypeError", "int() can't convert non-string with explicit base");
}

static rt_val type_construct_float(rt_val *a, int64_t n)
{
    if (n > 1) construct_too_many("float", 1, n);
    return n == 0 ? rt_val_float(0.0) : rt_val_to_float(a[0]);
}

static rt_val type_construct_str(rt_val *a, int64_t n)
{
    if (n == 0) return cstr_val("");
    if (n == 1) return rt_val_str(rt_val_to_str(a[0]));
    if (n > 3) construct_too_many("str", 3, n);
    /* str(object, encoding, errors) decodes a bytes-like object; any other object ends in a TypeError */
    if (a[1].tag != RT_T_STR) rt_fail_fmt("TypeError", "str() argument 'encoding' must be str, not %s", tag_name(a[1]));
    if (n == 3 && a[2].tag != RT_T_STR) rt_fail_fmt("TypeError", "str() argument 'errors' must be str, not %s", tag_name(a[2]));
    if (RT_BYTESLIKE_P(a[0])) return rt_bytes_ops->decode_val(a[0], a + 1, n - 1);
    if (a[0].tag == RT_T_STR) rt_fail("TypeError", "decoding str is not supported");
    rt_fail_fmt("TypeError", "decoding to str: need a bytes-like object, %s found", tag_name(a[0]));
}

static rt_val type_construct_bool(rt_val *a, int64_t n)
{
    if (n > 1) construct_too_many("bool", 1, n);
    return n == 0 ? rt_val_bool(0) : rt_val_bool(rt_val_truthy(a[0]));
}

static rt_val type_construct_list(rt_val *a, int64_t n)
{
    if (n > 1) construct_too_many("list", 1, n);
    return n == 0 ? rt_val_list(rt_list_new()) : rt_val_to_list(a[0]);
}

static rt_val type_construct_tuple(rt_val *a, int64_t n)
{
    if (n > 1) construct_too_many("tuple", 1, n);
    return n == 0 ? rt_val_tuple(rt_tuple_new(0)) : rt_val_to_tuple(a[0]);
}

static rt_val type_construct_set(rt_val *a, int64_t n)
{
    if (n > 1) construct_too_many("set", 1, n);
    return n == 0 ? rt_set_empty(0) : rt_set_from(a[0], 0);
}

static rt_val type_construct_frozenset(rt_val *a, int64_t n)
{
    if (n > 1) construct_too_many("frozenset", 1, n);
    return n == 0 ? rt_set_empty(1) : rt_set_from(a[0], 1);
}

static rt_val type_construct_dict(rt_val *a, int64_t n)
{
    if (n > 1) construct_too_many("dict", 1, n);
    rt_dict *d = rt_dict_new();
    if (n == 1) dict_update_from(d, a[0]);
    return rt_val_dict(d);
}

static rt_val type_construct_none(rt_val *a, int64_t n)
{
    (void)a;
    if (n != 0) rt_fail("TypeError", "NoneType takes no arguments");
    return rt_val_none();
}

static rt_val type_construct_type(rt_val *a, int64_t n)
{
    if (n == 1) return rt_val_type(a[0]);
    if (n == 3) return cls_type_call(a, n);
    rt_fail("TypeError", "type() takes 1 or 3 arguments");
}

static rt_val type_construct_range(rt_val *a, int64_t n)
{
    if (n < 1) rt_fail("TypeError", "range expected at least 1 argument, got 0");
    if (n > 3) construct_too_many("range", 3, n);
    rt_pint v[3] = { rt_pi(0), rt_pi(0), rt_pi(1) };
    for (int64_t i = 0; i < n; i++) v[i] = rt_range_arg(a[i]);          /* an int of any size, a bool or an int subclass; anything else is the TypeError */
    if (n == 1) return rt_val_rangep(rt_pi(0), v[0], rt_pi(1));
    return rt_val_rangep(v[0], v[1], v[2]);
}

static rt_val type_construct_function(rt_val *a, int64_t n)
{
    if (n == 0) rt_fail("TypeError", "function() missing required argument 'code' (pos 1)");
    if (n == 1) rt_fail("TypeError", "function() missing required argument 'globals' (pos 2)");
    if (n > 6) construct_too_many("function", 6, n);
    rt_fail_fmt("TypeError", "function() argument 'code' must be code, not %s", tag_name(a[0]));     /* canopy has no code objects */
}

static rt_val type_construct_method(rt_val *a, int64_t n)
{
    if (n != 2) rt_fail_fmt("TypeError", "method expected 2 arguments, got %lld", (long long)n);
    bool callable = a[0].tag == RT_T_FUNC || a[0].tag == RT_T_BOUND || a[0].tag == RT_T_CLASS;
    rt_val ignore;
    if (a[0].tag == RT_T_OBJ && mro_method(a[0].v.o->cls, rt_name_c("__call__"), &ignore)) callable = true;
    if (!callable) rt_fail("TypeError", "first argument must be callable");
    if (a[1].tag == RT_T_NONE) rt_fail("TypeError", "instance must not be None");
    return rt_bound_new(a[1], a[0]);
}

static rt_val type_construct_view(rt_val *a, int64_t n)
{
    (void)a;
    (void)n;
    rt_fail("TypeError", "cannot create 'dict_keys' instances");
}

rt_class rt_type_int = { .name = "int", .construct = type_construct_int, .ready = RT_CLS_BUILTIN };
static rt_class *const bool_bases[] = { &rt_type_int };
rt_class rt_type_bool = { .name = "bool", .construct = type_construct_bool, .bases = bool_bases, .nbases = 1, .ready = RT_CLS_BUILTIN };
rt_class rt_type_float = { .name = "float", .construct = type_construct_float, .ready = RT_CLS_BUILTIN };
rt_class rt_type_str = { .name = "str", .construct = type_construct_str, .ready = RT_CLS_BUILTIN };
rt_class rt_type_list = { .name = "list", .construct = type_construct_list, .ready = RT_CLS_BUILTIN };
rt_class rt_type_dict = { .name = "dict", .construct = type_construct_dict, .ready = RT_CLS_BUILTIN };
rt_class rt_type_tuple = { .name = "tuple", .construct = type_construct_tuple, .ready = RT_CLS_BUILTIN };
rt_class rt_type_set = { .name = "set", .construct = type_construct_set, .ready = RT_CLS_BUILTIN };
rt_class rt_type_frozenset = { .name = "frozenset", .construct = type_construct_frozenset, .ready = RT_CLS_BUILTIN };
rt_class rt_type_NoneType = { .name = "NoneType", .construct = type_construct_none, .ready = RT_CLS_BUILTIN };
static rt_slot func_type_slots[] = {
    { "__get__", { RT_T_FUNC, { .fn = &func_fn_get } }, 1, 0, NULL },
};
rt_class rt_type_function = { .name = "function", .slots = func_type_slots, .nslots = 1, .construct = type_construct_function, .ready = RT_CLS_BUILTIN };
rt_class rt_type_method = { .name = "method", .construct = type_construct_method, .ready = RT_CLS_BUILTIN };
rt_class rt_type_type = { .name = "type", .construct = type_construct_type, .ready = RT_CLS_BUILTIN };
rt_class rt_type_range = { .name = "range", .construct = type_construct_range, .ready = RT_CLS_BUILTIN };
rt_class rt_type_view = { .name = "dict_keys", .construct = type_construct_view, .ready = RT_CLS_BUILTIN };
rt_class rt_type_view_values = { .name = "dict_values", .construct = type_construct_view, .ready = RT_CLS_BUILTIN };
rt_class rt_type_view_items = { .name = "dict_items", .construct = type_construct_view, .ready = RT_CLS_BUILTIN };

static rt_val type_construct_frozendict(rt_val *a, int64_t n)
{
    rt_val dv = type_construct_dict(a, n);
    dv.v.d->proxy = true;
    return dv;
}
rt_class rt_type_frozendict = { .name = "frozendict", .construct = type_construct_frozendict, .ready = RT_CLS_BUILTIN };
static rt_val type_construct_complex(rt_val *a, int64_t n) {
    return rt_complex_construct(a, n);
}
rt_class rt_type_complex = { .name = "complex", .construct = type_construct_complex, .ready = RT_CLS_BUILTIN };
static rt_val type_construct_super(rt_val *a, int64_t n) {
    if (n == 2) return rt_super_new_v(a[0], a[1]);
    rt_fail("NotImplementedError", "dynamic super() call through a value is not supported");
}
rt_class rt_type_super = { .name = "super", .construct = type_construct_super, .ready = RT_CLS_BUILTIN };
static rt_val type_construct_slice(rt_val *a, int64_t n) {
    if (n < 1 || n > 3) rt_fail_fmt("TypeError", "slice expected %s, got %lld", n < 1 ? "at least 1 argument" : "at most 3 arguments", (long long)n);
    rt_val start = rt_val_none(), stop = rt_val_none(), step = rt_val_none();
    if (n == 1) { stop = a[0]; }
    else { start = a[0]; stop = a[1]; if (n == 3) step = a[2]; }
    rt_obj *o = rt_obj_new(&rt_type_slice, sizeof(rt_obj));
    rt_val ov = rt_val_obj(o);
    rt_raw_setattr(ov, rt_name_c("start"), start);
    rt_raw_setattr(ov, rt_name_c("stop"), stop);
    rt_raw_setattr(ov, rt_name_c("step"), step);
    return ov;
}
static rt_val slice_repr_fn(rt_val *a, int64_t n) {
    (void)n;
    rt_val s0, s1, s2;
    if (!rt_slice_unpack(a[0], &s0, &s1, &s2)) return cstr_val("slice(None, None, None)");
    rt_str r = { "slice(", 6 };
    rt_str sep = { ", ", 2 };
    rt_str end = { ")", 1 };
    r = rt_str_concat(r, rt_val_repr(s0));
    r = rt_str_concat(r, sep);
    r = rt_str_concat(r, rt_val_repr(s1));
    r = rt_str_concat(r, sep);
    r = rt_str_concat(r, rt_val_repr(s2));
    r = rt_str_concat(r, end);
    return rt_val_str(r);
}
static rt_val slice_eq_fn(rt_val *a, int64_t n) {
    if (n != 2) return rt_not_implemented();
    rt_val a0, a1, a2, b0, b1, b2;
    if (!rt_slice_unpack(a[0], &a0, &a1, &a2) || !rt_slice_unpack(a[1], &b0, &b1, &b2)) return rt_not_implemented();
    return rt_val_bool(rt_val_eq(a0, b0) && rt_val_eq(a1, b1) && rt_val_eq(a2, b2));
}
static rt_val slice_hash_fn(rt_val *a, int64_t n) {
    (void)n;
    rt_val s[3];
    if (!rt_slice_unpack(a[0], &s[0], &s[1], &s[2])) return rt_val_int(0);
    return rt_val_int(rt_val_hash(rt_val_tuple(rt_tuple_from(3, s))));
}
static int64_t slice_idx_int(rt_val v, const char *err_msg, int *clamped) {
    if (clamped) *clamped = 0;
    if (v.tag == RT_T_INT) return v.v.i;
    if (v.tag == RT_T_BOOL) return v.v.b ? 1 : 0;
    if (v.tag == RT_T_BIG) {
        if (clamped) *clamped = v.v.bg->neg ? -1 : 1;
        return v.v.bg->neg ? INT64_MIN : INT64_MAX;
    }
    if (v.tag == RT_T_OBJ) {
        rt_val idx;
        if (obj_dunder_nm(v, rt_wk(RT_WK_INDEX), NULL, 0, &idx)) {
            if (idx.tag == RT_T_INT) return idx.v.i;
            if (idx.tag == RT_T_BOOL) return idx.v.b ? 1 : 0;
            if (idx.tag == RT_T_BIG) {
                if (clamped) *clamped = idx.v.bg->neg ? -1 : 1;
                return idx.v.bg->neg ? INT64_MIN : INT64_MAX;
            }
            rt_fail_fmt("TypeError", "__index__ returned non-int (type %s)", tag_name(idx));
        }
    }
    rt_fail("TypeError", err_msg);
}
static rt_val slice_indices_fn(rt_val *a, int64_t n) {
    if (n != 2) rt_fail_fmt("TypeError", "slice.indices() takes exactly one argument (%lld given)", (long long)(n - 1));
    int lclamp = 0;
    int64_t length = slice_idx_int(a[1], "'slice.indices' argument cannot be interpreted as an integer", &lclamp);
    if (lclamp < 0 || length < 0) rt_fail("ValueError", "length should not be negative");
    rt_val vs0, vs1, vs2;
    if (!rt_slice_unpack(a[0], &vs0, &vs1, &vs2)) rt_fail("TypeError", "descriptor 'indices' requires a 'slice' object");
    int step_clamp = 0;
    int64_t step = 1;
    if (vs2.tag != RT_T_NONE) {
        step = slice_idx_int(vs2, "slice indices must be integers or None or have an __index__ method", &step_clamp);
        if (step_clamp == 0 && step == 0) rt_fail("ValueError", "slice step cannot be zero");
    }
    bool neg = step_clamp < 0 || (step_clamp == 0 && step < 0);
    int64_t defstart = neg ? length - 1 : 0;
    int64_t defstop = neg ? -1 : length;
    int64_t start, stop;
    if (vs0.tag == RT_T_NONE) {
        start = defstart;
    } else {
        int sc = 0;
        start = slice_idx_int(vs0, "slice indices must be integers or None or have an __index__ method", &sc);
        if (sc < 0) start = neg ? -1 : 0;
        else if (sc > 0) start = neg ? length - 1 : length;
        else {
            if (start < 0) { start += length; if (start < 0) start = neg ? -1 : 0; }
            else if (start >= length) start = neg ? length - 1 : length;
        }
    }
    if (vs1.tag == RT_T_NONE) {
        stop = defstop;
    } else {
        int ec = 0;
        stop = slice_idx_int(vs1, "slice indices must be integers or None or have an __index__ method", &ec);
        if (ec < 0) stop = neg ? -1 : 0;
        else if (ec > 0) stop = neg ? length - 1 : length;
        else {
            if (stop < 0) { stop += length; if (stop < 0) stop = neg ? -1 : 0; }
            else if (stop >= length) stop = neg ? length - 1 : length;
        }
    }
    rt_val res[3] = { rt_val_int(start), rt_val_int(stop), step_clamp != 0 ? vs2 : rt_val_int(step) };
    return rt_val_tuple(rt_tuple_from(3, res));
}
static rt_func slice_f_repr = { .fn = slice_repr_fn, .name = "slice.__repr__", .nparams = -1 };
static rt_func slice_f_eq = { .fn = slice_eq_fn, .name = "slice.__eq__", .nparams = -1 };
static rt_func slice_f_hash = { .fn = slice_hash_fn, .name = "slice.__hash__", .nparams = -1 };
static rt_func slice_f_indices = { .fn = slice_indices_fn, .name = "slice.indices", .nparams = -1 };
static rt_slot slice_slots[] = {
    { "__repr__", { RT_T_FUNC, { .fn = &slice_f_repr } }, 1, 0, NULL },
    { "__eq__",   { RT_T_FUNC, { .fn = &slice_f_eq } },   1, 0, NULL },
    { "__hash__", { RT_T_FUNC, { .fn = &slice_f_hash } }, 1, 0, NULL },
    { "indices",  { RT_T_FUNC, { .fn = &slice_f_indices } }, 1, 0, NULL },
};
rt_class rt_type_slice = { .name = "slice", .slots = slice_slots, .nslots = 4, .construct = type_construct_slice, .ready = RT_CLS_BUILTIN };
rt_val rt_slice_new(rt_val start, rt_val stop, rt_val step) {
    rt_val a[3] = { start, stop, step };
    return type_construct_slice(a, 3);
}
bool rt_slice_unpack(rt_val v, rt_val *start, rt_val *stop, rt_val *step) {
    if (v.tag != RT_T_OBJ || v.v.o->cls != &rt_type_slice) return false;
    if (!rt_obj_extra_get(v.v.o, rt_name_c("start"), start)) *start = rt_val_none();
    if (!rt_obj_extra_get(v.v.o, rt_name_c("stop"), stop)) *stop = rt_val_none();
    if (!rt_obj_extra_get(v.v.o, rt_name_c("step"), step)) *step = rt_val_none();
    return true;
}
static rt_val sentinel_repr_fn(rt_val *a, int64_t n) {
    (void)n;
    rt_val r;
    if (a[0].tag == RT_T_OBJ && rt_obj_extra_get(a[0].v.o, rt_name_c("_repr"), &r) && r.tag == RT_T_STR) return r;
    return cstr_val("<sentinel>");
}
static rt_val sentinel_copy_fn(rt_val *a, int64_t n) { (void)n; return a[0]; }
static rt_val sentinel_deepcopy_fn(rt_val *a, int64_t n) { (void)n; return a[0]; }
static rt_val sentinel_reduce_fn(rt_val *a, int64_t n) {
    (void)n;
    rt_val r;
    if (a[0].tag == RT_T_OBJ && rt_obj_extra_get(a[0].v.o, rt_name_c("__name__"), &r) && r.tag == RT_T_STR) return r;
    return cstr_val("<sentinel>");
}
static rt_func sentinel_f_repr = { .fn = sentinel_repr_fn, .name = "sentinel.__repr__", .nparams = -1 };
static rt_func sentinel_f_copy = { .fn = sentinel_copy_fn, .name = "sentinel.__copy__", .nparams = -1 };
static rt_func sentinel_f_deepcopy = { .fn = sentinel_deepcopy_fn, .name = "sentinel.__deepcopy__", .nparams = -1 };
static rt_func sentinel_f_reduce = { .fn = sentinel_reduce_fn, .name = "sentinel.__reduce__", .nparams = -1 };
static rt_slot sentinel_slots[] = {
    { "__repr__", { RT_T_FUNC, { .fn = &sentinel_f_repr } }, 1, 0, NULL },
    { "__copy__", { RT_T_FUNC, { .fn = &sentinel_f_copy } }, 1, 0, NULL },
    { "__deepcopy__", { RT_T_FUNC, { .fn = &sentinel_f_deepcopy } }, 1, 0, NULL },
    { "__reduce__", { RT_T_FUNC, { .fn = &sentinel_f_reduce } }, 1, 0, NULL },
};
static rt_val type_construct_sentinel(rt_val *a, int64_t n) {
    return type_construct_sentinel_kw(a, n, NULL, NULL, 0);
}
static rt_val type_construct_sentinel_kw(rt_val *a, int64_t n, const char *const *kn, rt_val *kv, int64_t nkw) {
    if (n != 1) rt_fail_fmt("TypeError", "sentinel() takes exactly 1 positional argument (%lld given)", (long long)n);
    if (a[0].tag != RT_T_STR) rt_fail_fmt("TypeError", "sentinel() argument 1 must be str, not %s", tag_name(a[0]));
    rt_val repr_v = rt_val_none();
    for (int64_t i = 0; i < nkw; i++) {
        if (strcmp(kn[i], "repr") == 0) repr_v = kv[i];
        else rt_fail_fmt("TypeError", "sentinel() got an unexpected keyword argument '%s'", kn[i]);
    }
    if (repr_v.tag != RT_T_NONE && repr_v.tag != RT_T_STR)
        rt_fail_fmt("TypeError", "sentinel() argument 'repr' must be str or None, not %s", tag_name(repr_v));
    rt_obj *o = rt_obj_new(&rt_type_sentinel, sizeof(rt_obj));
    rt_val ov = rt_val_obj(o);
    rt_raw_setattr(ov, rt_name_c("__name__"), a[0]);
    rt_raw_setattr(ov, rt_name_c("_repr"), repr_v.tag == RT_T_STR ? repr_v : a[0]);
    return ov;
}
rt_class rt_type_sentinel = { .name = "sentinel", .slots = sentinel_slots, .nslots = 4, .construct = type_construct_sentinel, .ready = RT_CLS_BUILTIN };
rt_class rt_type_union = { .name = "UnionType", .qual = "types.UnionType", .ready = RT_CLS_BUILTIN };

static rt_val code_replace(rt_val *a, int64_t n)
{
    /* rt_sig: nposonly=1 (self), varkw=1 -> a[0]=self, a[1]=kwargs dict */
    (void)n;
    if (a[0].tag != RT_T_OBJ || a[0].v.o->cls != &rt_type_code)
        rt_fail("TypeError", "descriptor 'replace' requires a 'code' object");
    rt_obj *src = a[0].v.o;
    rt_obj *dst = rt_obj_new(&rt_type_code, sizeof(rt_obj));
    const ntab *t = (const ntab *)src->extra;
    if (t) {
        if (t->dict) {
            for (int64_t i = 0; i < t->dict->nent; i++) {
                rt_val k = t->dict->ent[i].key;
                if (k.tag == RT_T_STR) ntab_put((ntab **)&dst->extra, rt_name_intern(*k.v.s), t->dict->ent[i].value);
            }
        } else {
            for (int64_t i = 0; i < t->cap; i++) {
                if (t->ent[i].name && t->ent[i].name != &ntab_tomb)
                    ntab_put((ntab **)&dst->extra, t->ent[i].name, t->ent[i].v);
            }
        }
    }
    if (a[1].tag == RT_T_DICT) {
        rt_dict *kw = a[1].v.d;
        for (int64_t i = 0; i < kw->nent; i++) {
            rt_val k = kw->ent[i].key;
            if (k.tag == RT_T_DUMMY) continue;
            if (k.tag != RT_T_STR) rt_fail("TypeError", "keywords must be strings");
            ntab_put((ntab **)&dst->extra, rt_name_intern(*k.v.s), kw->ent[i].value);
        }
    }
    return rt_val_obj(dst);
}

static const char *const code_replace_pnames[] = { "self" };
static const rt_sig code_replace_sig = { .nposonly = 1, .nkwonly = 0, .varargs = 0, .varkw = 1 };
rt_func rt_code_fn_replace = {
    .fn = code_replace, .name = "code.replace", .nparams = 1, .pnames = code_replace_pnames, .sig = &code_replace_sig
};
static rt_slot code_slots[] = {
    { "replace", { RT_T_FUNC, { .fn = &rt_code_fn_replace } }, 1, 0, NULL },
};
rt_class rt_type_code = { .name = "code", .slots = code_slots, .nslots = 1, .ready = RT_CLS_BUILTIN };
rt_class rt_type_getset_descriptor = { .name = "getset_descriptor", .ready = RT_CLS_BUILTIN };
rt_class rt_type_member_descriptor = { .name = "member_descriptor", .ready = RT_CLS_BUILTIN };

rt_val rt_val_type(rt_val v)
{
    switch (v.tag) {
    case RT_T_INT: return rt_val_class(&rt_type_int);
    case RT_T_FLOAT: return rt_val_class(&rt_type_float);
    case RT_T_COMPLEX: return rt_val_class(&rt_type_complex);
    case RT_T_BOOL: return rt_val_class(&rt_type_bool);
    case RT_T_NONE: return rt_val_class(&rt_type_NoneType);
    case RT_T_STR: return rt_val_class(&rt_type_str);
    case RT_T_LIST: return rt_val_class(&rt_type_list);
    case RT_T_DICT: return rt_val_class(&rt_type_dict);
    case RT_T_TUPLE: return rt_val_class(&rt_type_tuple);
    case RT_T_SET: return rt_val_class(v.v.st->frozen ? &rt_type_frozenset : &rt_type_set);
    case RT_T_OBJ: return rt_val_class(v.v.o->cls);
    case RT_T_CLASS: return rt_val_class(cls_meta(v.v.c));
    case RT_T_FUNC: return rt_val_class(&rt_type_function);
    case RT_T_BOUND: return rt_val_class(&rt_type_method);
    case RT_T_RANGE: return rt_val_class(&rt_type_range);
    case RT_T_BYTES: return rt_val_class(&rt_type_bytes);
    case RT_T_BYTEARRAY: return rt_val_class(&rt_type_bytearray);
    case RT_T_MEMVIEW: return rt_val_class(&rt_type_memoryview);
    default: return rt_val_class(v.v.w->kind == RT_VIEW_VALUES ? &rt_type_view_values : v.v.w->kind == RT_VIEW_ITEMS ? &rt_type_view_items : &rt_type_view);
    }
}

rt_bool rt_issubclass(rt_val c, rt_val spec)
{
    if (c.tag != RT_T_CLASS) rt_fail("TypeError", "issubclass() arg 1 must be a class");
    if (spec.tag == RT_T_CLASS) {
        bool hooked;
        if (rt_cls_ops && rt_cls_ops->check_hook(spec.v.c, "__subclasscheck__", c, &hooked)) return hooked;
        return rt_class_is_subclass(c.v.c, spec.v.c);
    }
    if (spec.tag == RT_T_TUPLE) {
        for (int64_t i = 0; i < spec.v.t->len; i++) if (rt_issubclass(c, spec.v.t->items[i])) return true;
        return false;
    }
    if (spec.tag == RT_T_OBJ && spec.v.o->cls == &rt_type_union) {
        rt_val args = rt_val_getattr(spec, rt_name_c("__args__"));
        if (args.tag == RT_T_TUPLE) {
            for (int64_t i = 0; i < args.v.t->len; i++) {
                if (args.v.t->items[i].tag != RT_T_CLASS)
                    rt_fail("TypeError", "issubclass() arg 2 cannot be a parameterized generic");
            }
            for (int64_t i = 0; i < args.v.t->len; i++) if (rt_issubclass(c, args.v.t->items[i])) return true;
            return false;
        }
    }
    rt_fail("TypeError", "issubclass() arg 2 must be a class, a tuple of classes, or a union");
}

/* `a is b` between values that are not None literals. Objects, classes, functions, lists, dicts, sets, ranges, dict views and bound methods
 * are compared by their allocation, and a bool or None is a singleton: those answers are CPython's. An int, float, str or tuple has no
 * allocation of its own here (a Value holds it by value), so the answer is the one CPython gives when the same object is read twice:
 * True when the two are equal (a float compares by bit pattern, so a NaN is itself and 0.0 is not -0.0; a tuple is itself or the empty
 * tuple). CPython answers False for two equal but distinct objects (`int('1000') is int('1000')`); that case cannot be told from the
 * same object here (docs/GAPS.md). The checker refuses `a is b` between two such operands whose types it knows. */
rt_bool rt_val_is(rt_val a, rt_val b)
{
    if (a.tag != b.tag) return false;
    switch (a.tag) {
    case RT_T_NONE: return true;
    case RT_T_BOOL: case RT_T_INT: return a.v.i == b.v.i;
    case RT_T_FLOAT: return memcmp(&a.v.f, &b.v.f, sizeof a.v.f) == 0;
    case RT_T_STR: return a.v.s == b.v.s || (a.v.s->len == b.v.s->len && (a.v.s->len == 0 || memcmp(a.v.s->p, b.v.s->p, (size_t)a.v.s->len) == 0));
    case RT_T_TUPLE: return a.v.t == b.v.t || (a.v.t->len == 0 && b.v.t->len == 0);
    case RT_T_OBJ: return a.v.o == b.v.o;
    case RT_T_CLASS: return a.v.c == b.v.c;
    case RT_T_LIST: return a.v.l == b.v.l;
    case RT_T_DICT: return a.v.d == b.v.d;
    case RT_T_SET: return a.v.st == b.v.st;
    case RT_T_FUNC: return a.v.fn == b.v.fn;
    case RT_T_RANGE: return a.v.r == b.v.r;
    case RT_T_BYTES: case RT_T_BYTEARRAY: case RT_T_MEMVIEW: return a.v.by == b.v.by;
    case RT_T_COMPLEX: return a.v.cx == b.v.cx;
    case RT_T_VIEW: return a.v.w == b.v.w;
    case RT_T_BOUND: return a.v.m == b.v.m;
    default: return false;
    }
}
rt_bool rt_is_not_impl_obj(rt_val v) { return v.tag == RT_T_OBJ && v.v.o == &notimpl_obj; }
rt_bool rt_is_ellipsis(rt_val v) { return v.tag == RT_T_OBJ && v.v.o == &ellipsis_obj; }

rt_bool rt_obj_special(rt_val o, const char *name, rt_val *args, int64_t nargs, rt_val *out) { return obj_dunder(o, name, args, nargs, out); }
rt_bool rt_obj_special_nm(rt_val o, const rt_name *name, rt_val *args, int64_t nargs, rt_val *out) { return obj_dunder_nm(o, name, args, nargs, out); }

static bool binop_try_nm(rt_val self, const rt_name *m, rt_val other, rt_val *out)
{
    rt_val fn;
    rt_class *c = self.tag == RT_T_OBJ ? self.v.o->cls : (self.tag == RT_T_CLASS && cls_live ? cls_meta(self.v.c) : NULL);
    if (!c || (self.tag == RT_T_CLASS && c == &rt_type_type) || !mro_method(c, m, &fn)) return false;
    rt_val r = call_self(fn, self, &other, 1);
    if (is_not_impl(r)) return false;
    *out = r;
    return true;
}

rt_bool rt_obj_binop(const char *m, const char *rm, rt_val a, rt_val b, rt_val *out)
{
    return rt_obj_binop_nm(rt_name_c(m), rt_name_c(rm), a, b, out);
}

rt_bool rt_obj_binop_nm(const rt_name *m, const rt_name *rm, rt_val a, rt_val b, rt_val *out)
{
    rt_class *ca = a.tag == RT_T_OBJ ? a.v.o->cls : (a.tag == RT_T_CLASS && cls_live ? cls_meta(a.v.c) : NULL);
    rt_class *cb = b.tag == RT_T_OBJ ? b.v.o->cls : (b.tag == RT_T_CLASS && cls_live ? cls_meta(b.v.c) : NULL);
    bool same = ca && cb && ca == cb;
    bool b_first = ca && cb && !same && rt_class_is_subclass(cb, ca);
    if (b_first && binop_try_nm(b, rm, a, out)) return true;
    if (binop_try_nm(a, m, b, out)) return true;
    if (!b_first && !same && binop_try_nm(b, rm, a, out)) return true;
    return false;
}

rt_bool rt_obj_cmp(const char *m, const char *rm, rt_val a, rt_val b, rt_val *out)
{
    return rt_obj_cmp_nm(rt_name_c(m), rt_name_c(rm), a, b, out);
}

rt_bool rt_obj_cmp_nm(const rt_name *m, const rt_name *rm, rt_val a, rt_val b, rt_val *out)
{
    bool b_first = a.tag == RT_T_OBJ && b.tag == RT_T_OBJ && a.v.o->cls != b.v.o->cls && rt_class_is_subclass(b.v.o->cls, a.v.o->cls);
    if (b_first && binop_try_nm(b, rm, a, out)) return true;
    if (binop_try_nm(a, m, b, out)) return true;
    if (!b_first && binop_try_nm(b, rm, a, out)) return true;
    return false;
}

rt_bool rt_obj_truthy(rt_val o)
{
    rt_val r;
    if (obj_dunder_nm(o, rt_wk(RT_WK_BOOL), NULL, 0, &r)) {
        if (r.tag != RT_T_BOOL) rt_fail_fmt("TypeError", "__bool__ should return bool, returned %s", tag_name(r));
        return r.v.i != 0;
    }
    if (obj_dunder_nm(o, rt_wk(RT_WK_LEN), NULL, 0, &r)) {
        if (r.tag != RT_T_INT && r.tag != RT_T_BOOL) rt_fail_fmt("TypeError", "'%s' object cannot be interpreted as an integer", tag_name(r));
        if (r.v.i < 0) rt_fail("ValueError", "__len__() should return >= 0");
        return r.v.i != 0;
    }
    return true;
}

rt_int rt_obj_len(rt_val o)
{
    rt_val r;
    if (!obj_dunder_nm(o, rt_wk(RT_WK_LEN), NULL, 0, &r)) rt_fail_fmt("TypeError", "object of type '%s' has no len()", tag_name(o));
    if (r.tag != RT_T_INT && r.tag != RT_T_BOOL) rt_fail_fmt("TypeError", "'%s' object cannot be interpreted as an integer", tag_name(r));
    if (r.v.i < 0) rt_fail("ValueError", "__len__() should return >= 0");
    return r.v.i;
}

rt_val rt_obj_getitem(rt_val o, rt_val i)
{
    rt_val r;
    if (!obj_dunder_nm(o, rt_wk(RT_WK_GETITEM), &i, 1, &r)) rt_fail_fmt("TypeError", "'%s' object is not subscriptable", tag_name(o));
    return r;
}

void rt_obj_setitem(rt_val o, rt_val i, rt_val v)
{
    rt_val args[2] = { i, v }, r;
    if (!obj_dunder_nm(o, rt_wk(RT_WK_SETITEM), args, 2, &r)) rt_fail_fmt("TypeError", "'%s' object does not support item assignment", tag_name(o));
}

void rt_obj_delitem(rt_val o, rt_val i)
{
    rt_val r;
    if (!obj_dunder_nm(o, rt_wk(RT_WK_DELITEM), &i, 1, &r)) rt_fail_fmt("TypeError", "'%s' object doesn't support item deletion", tag_name(o));
}

rt_bool rt_obj_contains(rt_val o, rt_val item)
{
    rt_val r;
    if (obj_dunder_nm(o, rt_wk(RT_WK_CONTAINS), &item, 1, &r)) return rt_val_truthy(r);
    rt_val fn;
    rt_class *c = o.tag == RT_T_CLASS ? cls_meta(o.v.c) : o.v.o->cls;
    if ((o.tag == RT_T_CLASS && c == &rt_type_type) || (!mro_method(c, rt_wk(RT_WK_ITER), &fn) && !(o.tag == RT_T_OBJ && mro_method(c, rt_wk(RT_WK_GETITEM), &fn))))
        rt_fail_fmt("TypeError", "argument of type '%s' is not iterable", tag_name(o));
    rt_iter it = rt_obj_iter(o);
    rt_val x;
    while (rt_iter_next(&it, &x)) if (rt_val_eq(x, item)) return true;
    return false;
}

int64_t rt_obj_hash(rt_val o, const char **bad)
{
    rt_class *c = o.v.o->cls;
    class_ready(c);
    const rt_name *hash_name = rt_wk(RT_WK_HASH), *eq_name = rt_wk(RT_WK_EQ);
    if (rt_cls_ops && rt_cls_ops->pl_base_kind(c)) return rt_cls_ops->pl_obj_hash(o, bad);     /* an instance of a class that derives from a builtin type: the __hash__ of a class of the program, else the builtin's */
    uint32_t slot = mro_cache_slot(c, hash_name, MRO_MODE_HASH);
    mro_cache_ent *ce = &mro_cache[slot];
    uint8_t hres;
    rt_val hfn = rt_val_none();
    if (ce->epoch == mro_epoch && ce->cls == c && ce->name == hash_name && ce->mode == MRO_MODE_HASH) {
        hres = ce->res;
        hfn = ce->val;
    } else {
        hres = MRO_HASH_IDENTITY;
        for (int32_t k = 0; k < c->nmro; k++) {
            rt_class *m = c->mro[k];
            if (m == &rt_type_object) break;
            bool has_hash = false, has_eq = false;
            for (int32_t i = 0; i < m->nslots; i++) {
                if (!m->slots[i].set) continue;
                if (m->slots[i].id == hash_name) { hfn = m->slots[i].fn; has_hash = true; }
                else if (m->slots[i].id == eq_name) has_eq = true;
            }
            if (m->extra) {
                const ntab_ent *he = ntab_find((const ntab *)m->extra, hash_name);
                if (he) { hfn = he->v; has_hash = true; }
                if (!has_hash && ntab_find((const ntab *)m->extra, eq_name)) has_eq = true;
            }
            if (has_hash) {
                hres = (hfn.tag == RT_T_NONE) ? MRO_HASH_UNHASHABLE : MRO_HASH_CUSTOM;
                break;
            }
            if (has_eq) { hres = MRO_HASH_UNHASHABLE; break; }
        }
        ce = &mro_cache[slot];
        ce->epoch = mro_epoch;
        ce->cls = c;
        ce->name = hash_name;
        ce->val = hfn;
        ce->mode = MRO_MODE_HASH;
        ce->res = hres;
    }
    if (hres == MRO_HASH_UNHASHABLE) { *bad = c->name; return 0; }
    if (hres == MRO_HASH_CUSTOM) {
        rt_val r = call_special(o, c, hfn, NULL, 0);
        if (r.tag == RT_T_BIG) { int64_t h = rt_big_hash(r); return h == -1 ? -2 : h; }
        if (r.tag != RT_T_INT && r.tag != RT_T_BOOL) rt_fail("TypeError", "__hash__ method should return an integer");
        return r.v.i == -1 ? -2 : r.v.i;
    }
    int64_t h = mix64((uint64_t)(uintptr_t)o.v.o);
    return h == -1 ? -2 : h;
}

typedef struct { rt_obj base; rt_val seq; int64_t idx; } rt_seq_iter;
static rt_val seq_iter_self(rt_val *a, int64_t n) { (void)n; return a[0]; }
static rt_val seq_iter_next(rt_val *a, int64_t n)
{
    (void)n;
    rt_seq_iter *si = (rt_seq_iter *)a[0].v.o;
    rt_val idx = rt_val_int(si->idx);
    rt_try t;
    rt_try_push(&t);
    if (RT_SETJMP(t.jb) == 0) {
        rt_val r = rt_obj_getitem(si->seq, idx);
        rt_try_pop(&t);
        si->idx++;
        return r;
    }
    rt_val exc = rt_try_caught(&t);
    if (rt_exc_match(exc, &rt_exc_IndexError) || rt_exc_match(exc, &rt_exc_StopIteration))
        rt_fail("StopIteration", "");
    rt_raise_val(exc);
}
static rt_func seq_iter_f_iter = { .fn = seq_iter_self, .name = "iterator.__iter__", .nparams = -1 };
static rt_func seq_iter_f_next = { .fn = seq_iter_next, .name = "iterator.__next__", .nparams = -1 };
static rt_slot seq_iter_slots[] = {
    { "__iter__", { RT_T_FUNC, { .fn = &seq_iter_f_iter } }, 1, 0, NULL },
    { "__next__", { RT_T_FUNC, { .fn = &seq_iter_f_next } }, 1, 0, NULL },
};
static rt_class seq_iter_cls = { .name = "iterator", .slots = seq_iter_slots, .nslots = 2, .size = sizeof(rt_seq_iter), .ready = RT_CLS_BUILTIN };

rt_iter rt_obj_iter(rt_val o)
{
    rt_val r;
    {
        rt_iter pit;
        if (o.tag == RT_T_OBJ && rt_cls_ops && rt_cls_ops->pl_iter(o, &pit)) return pit;   /* the payload of an instance of a class that derives from a builtin type */
    }
    if (!obj_dunder_nm(o, rt_wk(RT_WK_ITER), NULL, 0, &r)) {
        rt_val gfn;
        if (o.tag == RT_T_OBJ && mro_method(o.v.o->cls, rt_wk(RT_WK_GETITEM), &gfn)) {
            rt_seq_iter *si = (rt_seq_iter *)rt_obj_new(&seq_iter_cls, sizeof(rt_seq_iter));
            si->seq = o;
            si->idx = 0;
            rt_iter it;
            memset(&it, 0, sizeof it);
            it.kind = RT_IT_OBJ;
            it.u.o = &si->base;
            return it;
        }
        if (rt_unpack_mode) rt_fail_fmt("TypeError", "cannot unpack non-iterable %s object", tag_name(o));
        rt_fail_fmt("TypeError", "'%s' object is not iterable", tag_name(o));
    }
    if (r.tag != RT_T_OBJ) return rt_val_iter(r);
    rt_val fn;
    if (!mro_method(r.v.o->cls, rt_wk(RT_WK_NEXT), &fn)) rt_fail_fmt("TypeError", "iter() returned non-iterator of type '%s'", tag_name(r));
    rt_iter it;
    memset(&it, 0, sizeof it);
    it.kind = RT_IT_OBJ;
    it.u.o = r.v.o;
    return it;
}

rt_bool rt_obj_iter_next(rt_iter *it, rt_val *out)
{
    rt_val self = rt_val_obj(it->u.o), fn;
    if (!mro_method(it->u.o->cls, rt_wk(RT_WK_NEXT), &fn)) rt_fail_fmt("TypeError", "iter() returned non-iterator of type '%s'", it->u.o->cls->name);
    rt_try t;
    rt_try_push(&t);
    if (RT_SETJMP(t.jb) == 0) {
        rt_val r = call_self(fn, self, NULL, 0);
        rt_try_pop(&t);
        *out = r;
        return true;
    }
    rt_val exc = rt_try_caught(&t);
    if (rt_exc_match(exc, &rt_exc_StopIteration)) {
        it->kind = RT_IT_DONE;
        return false;
    }
    rt_raise_val(exc);
}


rt_val rt_val_getattr_default(rt_val o, const rt_name *name, rt_val dflt)
{
    rt_val out;
    return attr_lookup(o, name, &out) ? out : dflt;
}

rt_bool rt_val_hasattr(rt_val o, const rt_name *name) { return attr_lookup(o, name, NULL); }

/* setattr / delattr of a value that has no __dict__ (v == NULL: a delete), the failures of CPython's generic setattr: the getset attributes
 * (int.real, memoryview.nbytes ...) are "not writable", a name found on the type (a method, a dunder) is "read-only", the member
 * attributes of a range say "readonly attribute", `__class__` is a TypeError, any other name has no attribute and no __dict__. The names
 * come from runtime/rt_attrnames.inc (tools/gen_attr_names.py). A bool says 'int' for the getset ones, as CPython does. */
static int an_index(rt_val v)
{
    switch (v.tag) {
    case RT_T_INT: case RT_T_BOOL: case RT_T_BIG: return AN_INT;
    case RT_T_FLOAT: return AN_FLOAT;
    case RT_T_COMPLEX: return AN_COMPLEX;
    case RT_T_STR: return AN_STR;
    case RT_T_BYTES: return AN_BYTES;
    case RT_T_BYTEARRAY: return AN_BYTEARRAY;
    case RT_T_LIST: return AN_LIST;
    case RT_T_TUPLE: return AN_TUPLE;
    case RT_T_DICT: return AN_DICT;
    case RT_T_SET: return v.v.st->frozen ? AN_FROZENSET : AN_SET;
    case RT_T_NONE: return AN_NONE;
    case RT_T_RANGE: return AN_RANGE;
    case RT_T_MEMVIEW: return AN_MEMVIEW;
    case RT_T_VIEW: return v.v.w->kind == RT_VIEW_KEYS ? AN_KEYS : v.v.w->kind == RT_VIEW_VALUES ? AN_VALUES : AN_ITEMS;
    case RT_T_OBJ: return v.v.o == &ellipsis_obj ? AN_ELLIPSIS : v.v.o == &notimpl_obj ? AN_NOTIMPL : -1;
    default: return -1;
    }
}

static _Noreturn void no_dict_fail(rt_val recv, const rt_name *n, const rt_val *v)
{
    const char *nm = n->s.p;
    int ai = an_index(recv);
    if (ai >= 0) {
        const an_type *t = &an_types[ai];
        if (t->getset && name_in(nm, t->getset)) rt_fail_fmt("AttributeError", "attribute '%s' of '%s' objects is not writable", nm, t->getset_owner);
        if (t->member && name_in(nm, t->member)) rt_fail("AttributeError", "readonly attribute");
        if (strcmp(nm, "__class__") == 0) {
            if (!v) rt_fail("TypeError", "can't delete __class__ attribute");
            if (v->tag != RT_T_CLASS) {
                const char *vt = tag_name(*v);
                rt_fail_fmt("TypeError", "__class__ must be set to a class, not '%s' object", vt);
            }
            rt_fail("TypeError", "__class__ assignment only supported for mutable types or ModuleType subclasses");
        }
        if (name_in(nm, t->names) || name_in(nm, an_object)) rt_fail_fmt("AttributeError", "'%s' object attribute '%s' is read-only", tag_name(recv), nm);
    }
    rt_fail_fmt("AttributeError", "'%s' object has no attribute '%s' and no __dict__ for setting new attributes", tag_name(recv), nm);
}

void rt_val_setattr(rt_val o, const rt_name *name, rt_val v)
{
    if (cls_live) {
        rt_val fn;
        if (o.tag == RT_T_OBJ && (class_ready(o.v.o->cls), cls_has_setattr(o.v.o->cls)) && mro_method(o.v.o->cls, rt_wk(RT_WK_SETATTR), &fn)) {
            rt_val args[2] = { rt_val_str(name->s), v };
            call_self(fn, o, args, 2);
            return;
        }
        if (o.tag == RT_T_CLASS) {
            rt_class *m = cls_meta(o.v.c);
            if (m != &rt_type_type && mro_method(m, rt_wk(RT_WK_SETATTR), &fn)) {
                rt_val args[2] = { rt_val_str(name->s), v };
                call_self(fn, o, args, 2);
                return;
            }
        }
    }
    rt_raw_setattr(o, name, v);
}

void rt_raw_setattr(rt_val o, const rt_name *name, rt_val v)
{
    switch (o.tag) {
    case RT_T_OBJ: {
        rt_obj *ob = o.v.o;
        if (ob == &ellipsis_obj || ob == &notimpl_obj) no_dict_fail(o, name, &v);
        if (descr_live && descr_set(ob, name, v)) return;
        if (cls_live) {
            rt_val d, set_fn;
            if (class_find(ob->cls, name, &d) && d.tag == RT_T_OBJ && mro_method(d.v.o->cls, rt_wk(RT_WK_SET), &set_fn)) {
                rt_val args[2] = { o, v };
                call_self(set_fn, d, args, 2);
                return;
            }
        }
        rt_field *f = rt_class_field(ob->cls, name);
        if (f) {
            *field_ref(ob, f) = v;
            field_set_present(ob, f, 1);
            if (descr_live && descr_kind(o) != 0) rt_mro_cache_invalidate();
            return;
        }
        if (name->wk == RT_WK_CLASS) {
            if (v.tag != RT_T_CLASS) rt_fail_fmt("TypeError", "__class__ must be set to a class, not '%s' object", tag_name(v));
            if (!obj_class_swap(ob, v.v.c)) rt_fail_fmt("TypeError", "__class__ assignment: '%s' object layout differs from '%s'", ob->cls->name, v.v.c->name);
            if (ob->cls->ready & RT_CLS_HAS_DEL) {
                rt_gc_set_finalizer_runner(rt_obj_run_finalizer);
                rt_gc_register_finalizer_unique(ob);
            }
            return;
        }
        if (name->wk == RT_WK_DICT) {
            if (v.tag != RT_T_DICT) rt_fail_fmt("TypeError", "__dict__ must be set to a dictionary, not a '%s'", tag_name(v));
            if (rt_cls_ops && rt_cls_ops->slots_deny(ob->cls, name)) no_dict_fail(o, name, &v);
            obj_dict_assign(ob, v.v.d);
            return;
        }
        if (rt_cls_ops && rt_cls_ops->slots_deny(ob->cls, name)) no_dict_fail(o, name, &v);
        ntab_put((ntab **)&ob->extra, name, v);
        return;
    }
    case RT_T_CLASS: {
        rt_class *c = o.v.c;
        rt_slot *s = rt_class_slot(c, name);
        if (s) {
            s->fn = v; s->set = 1;
            rt_mro_cache_invalidate();
            if (name->wk == RT_WK_DEL) { c->ready |= RT_CLS_HAS_DEL; rt_gc_mark_subclasses_del(c); }
            if (name->wk == RT_WK_GETATTRIBUTE) { c->ready |= RT_CLS_HAS_GETATTRIBUTE; getattribute_mutated = 1; }
            if (name->wk == RT_WK_GETATTR) { c->ready |= RT_CLS_HAS_GETATTR; getattr_mutated = 1; }
            if (name->wk == RT_WK_SETATTR) { c->ready |= RT_CLS_HAS_SETATTR; setattr_mutated = 1; }
            return;
        }
        rt_cattr *a = rt_class_cattr(c, name);
        if (a) { a->value = v; a->present = 1; rt_mro_cache_invalidate(); return; }
        if ((name->wk == RT_WK_NAME || name->wk == RT_WK_QUALNAME) && v.tag != RT_T_STR) {
            const char *vt = tag_name(v);            /* a local, not a nested call in the variadic call: TinyCC 0.9.27 (AArch64) crashes on that shape */
            rt_fail_fmt("TypeError", "can only assign string to %s.%s, not '%s'", c->name, name->s.p, vt);
        }
        if (name->wk == RT_WK_NAME) { c->name = rt_name_intern(*v.v.s)->s.p; rt_mro_cache_invalidate(); return; }
        if (name->wk == RT_WK_QUALNAME) { c->qual = rt_name_intern(*v.v.s)->s.p; rt_mro_cache_invalidate(); return; }
        if (name->wk == RT_WK_DICT) rt_fail("AttributeError", "attribute '__dict__' of 'type' objects is not writable");
        if (name->wk == RT_WK_CLASS) {
            if (v.tag != RT_T_CLASS) rt_fail_fmt("TypeError", "__class__ must be set to a class, not '%s' object", tag_name(v));
            if (!cls_is_meta(v.v.c)) rt_fail("TypeError", "__class__ assignment only supported for mutable types or ModuleType subclasses");
            c->meta = v.v.c == &rt_type_type ? NULL : v.v.c;
            rt_mro_cache_invalidate();
            return;
        }
        if (name->wk == RT_WK_BASES) {
            if (v.tag != RT_T_TUPLE) rt_fail_fmt("TypeError", "can only assign tuple to %s.__bases__, not %s", c->name, tag_name(v));
            int32_t nb = (int32_t)v.v.t->len;
            rt_class **bs = nb > 0 ? rt_alloc((size_t)nb * sizeof *bs) : NULL;
            int32_t out_nb = 0;
            for (int32_t i = 0; i < nb; i++) {
                rt_val b = v.v.t->items[i];
                if (b.tag != RT_T_CLASS) rt_fail("TypeError", "__bases__ items must be classes");
                if (b.v.c == &object_cls) continue;
                bs[out_nb++] = b.v.c;
            }
            c->bases = out_nb > 0 ? bs : NULL;
            c->nbases = out_nb;
            c->mro = NULL;
            c->nmro = 0;
            c->ready &= ~(RT_CLS_READY | RT_CLS_HAS_FIELDS | RT_CLS_PL_READY | RT_CLS_HAS_GETATTRIBUTE | RT_CLS_HAS_GETATTR | RT_CLS_HAS_SETATTR | (0xFF << 8));
            class_ready(c);
            rt_mro_cache_invalidate();
            return;
        }
        ntab_put((ntab **)&c->extra, name, v);
        rt_mro_cache_invalidate();
        if (name->wk == RT_WK_DEL) { c->ready |= RT_CLS_HAS_DEL; rt_gc_mark_subclasses_del(c); }
        if (name->wk == RT_WK_GETATTRIBUTE) { c->ready |= RT_CLS_HAS_GETATTRIBUTE; getattribute_mutated = 1; }
        if (name->wk == RT_WK_GETATTR) { c->ready |= RT_CLS_HAS_GETATTR; getattr_mutated = 1; }
        if (name->wk == RT_WK_SETATTR) { c->ready |= RT_CLS_HAS_SETATTR; setattr_mutated = 1; }
        return;
    }
    case RT_T_FUNC:
        if (name->wk == RT_WK_DICT) {
            if (v.tag != RT_T_DICT) rt_fail_fmt("TypeError", "__dict__ must be set to a dictionary, not a '%s'", tag_name(v));
            ntab **tp = func_attrs(o.v.fn, true);
            if (!*tp) { *tp = rt_alloc_kind(sizeof **tp, RT_GCK_NTAB); rt_gc_wb(tp); }
            (*tp)->dict = v.v.d;
            rt_gc_wb(*tp);
            (*tp)->ent = NULL;
            (*tp)->cap = (*tp)->used = (*tp)->live = 0;
            return;
        }
        ntab_put(func_attrs(o.v.fn, true), name, v);
        if (name->wk == RT_WK_DEFAULTS) {
            if (v.tag == RT_T_NONE) { o.v.fn->ndefaults = 0; o.v.fn->defaults = NULL; }
            else if (v.tag == RT_T_TUPLE) { o.v.fn->ndefaults = v.v.t->len; o.v.fn->defaults = v.v.t->items; rt_gc_wb(o.v.fn); }
        } else if (name->wk == RT_WK_NAME && v.tag == RT_T_STR) {
            o.v.fn->name = v.v.s->p;
            rt_gc_wb(o.v.fn);
        } else if (name->wk == RT_WK_CODE && v.tag == RT_T_OBJ && v.v.o->cls == &rt_type_code) {
            const ntab_ent *fe = ntab_find((const ntab *)v.v.o->extra, rt_name_c("co_flags"));
            if (fe && fe->v.tag == RT_T_INT) o.v.fn->co_flags = (int32_t)fe->v.v.i;
        }
        return;
    default: no_dict_fail(o, name, &v);
    }
}



void rt_val_delattr(rt_val o, const rt_name *name)
{
    if (cls_live) {
        rt_val fn;
        if (o.tag == RT_T_OBJ && mro_method(o.v.o->cls, rt_wk(RT_WK_DELATTR), &fn)) {
            rt_val arg = rt_val_str(name->s);
            call_self(fn, o, &arg, 1);
            return;
        }
        if (o.tag == RT_T_CLASS) {
            rt_class *m = cls_meta(o.v.c);
            if (m != &rt_type_type && mro_method(m, rt_wk(RT_WK_DELATTR), &fn)) {
                rt_val arg = rt_val_str(name->s);
                call_self(fn, o, &arg, 1);
                return;
            }
        }
    }
    rt_raw_delattr(o, name);
}

void rt_raw_delattr(rt_val o, const rt_name *name)
{
    switch (o.tag) {
    case RT_T_OBJ: {
        rt_obj *ob = o.v.o;
        if (ob == &ellipsis_obj || ob == &notimpl_obj) no_dict_fail(o, name, NULL);
        if (descr_live && descr_del(ob, name)) return;
        if (cls_live) {
            rt_val d, del_fn;
            if (class_find(ob->cls, name, &d) && d.tag == RT_T_OBJ && mro_method(d.v.o->cls, rt_wk(RT_WK_DELETE), &del_fn)) {
                call_self(del_fn, d, &o, 1);
                return;
            }
        }
        if (o.v.o->extra && ntab_del((ntab *)ob->extra, name)) return;
        rt_field *f = rt_class_field(ob->cls, name);
        if (f && field_present(ob, f)) {
            if (f->present_offset < 0) rt_fail_fmt("NotImplementedError", "field '%s' of %s has no present flag, so it cannot be deleted", name->s.p, ob->cls->name);
            field_set_present(ob, f, 0);
            return;
        }
        rt_attr_fail_obj(ob->cls, name->s.p);
    }
    case RT_T_CLASS: {
        rt_class *c = o.v.c;
        rt_slot *s = rt_class_slot(c, name);
        if (s && s->set) { s->set = 0; s->fn = rt_val_none(); rt_mro_cache_invalidate(); return; }
        rt_cattr *a = rt_class_cattr(c, name);
        if (a && a->present) { a->present = 0; rt_mro_cache_invalidate(); return; }
        if (c->extra && ntab_del((ntab *)c->extra, name)) { rt_mro_cache_invalidate(); return; }
        rt_attr_fail_class(c, name->s.p);
    }
    case RT_T_FUNC: {
        ntab **t = func_attrs(o.v.fn, false);
        if (t && *t && ntab_del(*t, name)) return;
        attr_fail(o, name);
    }
    default: no_dict_fail(o, name, NULL);
    }
}

/* ---------- method calls on instances (and classes, functions) by name ---------- */

rt_val rt_obj_call_method(rt_val recv, const rt_name *n, rt_val *args, int64_t nargs)
{
    if (recv.tag == RT_T_OBJ && recv.v.o->cls != &rt_super_cls && !(class_ready(recv.v.o->cls), cls_has_getattribute(recv.v.o->cls))) {
        rt_val f;
        bool bind;
        if (obj_find(recv, n, &f, &bind)) {
            if (bind && f.tag == RT_T_FUNC) return (f.v.fn->has_env & RT_FUNC_NOBIND) ? call_func(f.v.fn, args, nargs) : call_self(f, recv, args, nargs);
            if (bind) f = bind_func(recv, f);
            return rt_val_call(f, args, nargs);
        }
    }
    rt_val f;
    if (!attr_lookup(recv, n, &f)) attr_fail(recv, n);
    return rt_val_call(f, args, nargs);
}

