/* Native core `_bisect` (C in CPython: Modules/_bisectmodule.c). Included by rt.c after rt_core_builtins.inc.
 * bisect_left, bisect_right, insort_left, insort_right (a, x, lo=0, hi=None, *, key=None), written after _bisectmodule.c: `lo` is a Py_ssize_t,
 * `hi` an optional one (None and -1 mean len(a)), the list is read through its sequence protocol (a[mid]), `key` is applied to the items of
 * the list and, for insort, to x once; insort inserts with list.insert (any other receiver gets a `.insert(index, x)` method call).
 * The arguments are bound by bsx_bind, which follows `_PyArg_UnpackKeywords` of Argument Clinic (CPython's own texts, not the texts of a Python
 * function). Error texts are those of python3 3.15.3. */

static const char *const bsx_names[5] = { "a", "x", "lo", "hi", "key" };

static rt_val *bsx_bind(const rt_func *fn, rt_val *pos, int64_t npos, const char *const *kn, rt_val *kv, int64_t nkw, int64_t *out_n)
{
    const char *name = fn->name;
    if (npos > 4) rt_fail_fmt("TypeError", "%s() takes at most 4 positional arguments (%lld given)", name, (long long)npos);
    rt_val *full = rt_alloc(5 * sizeof(rt_val));
    int64_t used = 0;
    for (int i = 0; i < 5; i++) {
        full[i] = rt_val_none();
        full[i] = rt_val_dummy();
        if (i < npos) {
            full[i] = pos[i];
            continue;
        }
        for (int64_t j = 0; j < nkw; j++) {
            if (strcmp(kn[j], bsx_names[i]) == 0) {
                full[i] = kv[j];
                used++;
                break;
            }
        }
        if (i < 2 && rt_val_is_dummy(full[i])) rt_fail_fmt("TypeError", "%s() missing required argument '%s' (pos %d)", name, bsx_names[i], i + 1);
    }
    if (used < nkw) {
        for (int i = 0; i < npos; i++) {
            for (int64_t j = 0; j < nkw; j++) {
                if (strcmp(kn[j], bsx_names[i]) == 0) {
                    rt_fail_fmt("TypeError", "argument for %s() given by name ('%s') and position (%d)", name, kn[j], i + 1);
                }
            }
        }
        for (int64_t j = 0; j < nkw; j++) {
            bool known = false;
            for (int i = 0; i < 5; i++) if (strcmp(kn[j], bsx_names[i]) == 0) known = true;
            if (!known) rt_fail_fmt("TypeError", "%s() got an unexpected keyword argument '%s'", name, kn[j]);
        }
    }
    *out_n = 5;
    return full;
}

static bool bsx_absent(rt_val v) { return rt_val_is_dummy(v) || rt_val_is_none(v); }

/* `lo` (is_hi 0: the Py_ssize_t converter) and `hi` (is_hi 1: _Py_convert_optional_to_ssize_t, None gives -1) */
static int64_t bsx_ssize(rt_val v, int is_hi)
{
    rt_val out;
    if (rt_val_is_obj(v) && rt_obj_special(v, "__index__", NULL, 0, &out)) {
        if (!rt_val_is_int(out) && !rt_val_is_bool(out) && !rt_val_is_big(out)) rt_fail_fmt("TypeError", "__index__ returned non-int (type %s)", tag_name(out));
        v = out;
    }
    { rt_int _i; if (rt_big_to_i64(v, &_i)) return _i; }
    if (rt_val_is_big(v)) rt_fail("OverflowError", is_hi ? "cannot fit 'int' into an index-sized integer" : "Python int too large to convert to C ssize_t");
    if (!rt_val_is_int(v) && !rt_val_is_bool(v)) {
        if (is_hi) rt_fail_fmt("TypeError", "argument should be integer or None, not '%s'", tag_name(v));
        rt_fail_fmt("TypeError", "'%s' object cannot be interpreted as an integer", tag_name(v));
    }
    return rt_val_i48(v);
}

static void bsx_args(rt_val *a, int64_t *lo, int64_t *hi)
{
    *lo = rt_val_is_dummy(a[2]) ? 0 : bsx_ssize(a[2], 0);
    *hi = bsx_absent(a[3]) ? -1 : bsx_ssize(a[3], 1);
}

/* the types that have a sq_item slot in CPython (PySequence_GetItem: a mapping gives `dict is not a sequence`, any other type `does not support indexing`) */
static bool bsx_has_item(rt_val v)
{
    switch (rt_val_tag(v)) {
    case RT_T_LIST: case RT_T_TUPLE: case RT_T_STR: case RT_T_RANGE: case RT_T_BYTES: case RT_T_BYTEARRAY: case RT_T_MEMVIEW: case RT_T_OBJ: return true;
    default: return false;
    }
}

static int64_t bsx_search(rt_val list, rt_val item, int64_t lo, int64_t hi, rt_val key, bool right)
{
    if (lo < 0) rt_fail("ValueError", "lo cannot be negative");
    if (hi == -1) {
        if (rt_val_is_dict(list)) rt_fail("TypeError", "dict is not a sequence");
        hi = rt_val_len(list);
    }
    bool has_key = !bsx_absent(key);
    while (lo < hi) {
        if (!bsx_has_item(list)) {
            if (rt_val_is_dict(list)) rt_fail("TypeError", "dict is not a sequence");
            rt_fail_fmt("TypeError", "'%s' object does not support indexing", tag_name(list));
        }
        int64_t mid = (int64_t)(((uint64_t)lo + (uint64_t)hi) / 2);
        rt_val litem = rt_val_getitem(list, rt_val_int(mid));
        if (has_key) litem = rt_val_call(key, &litem, 1);
        if (right) {
            if (rt_val_lt(item, litem)) hi = mid;
            else lo = mid + 1;
        } else {
            if (rt_val_lt(litem, item)) lo = mid + 1;
            else hi = mid;
        }
    }
    return lo;
}

static rt_val bsx_bisect(rt_val *a, bool right)
{
    int64_t lo, hi;
    bsx_args(a, &lo, &hi);
    return rt_val_int(bsx_search(a[0], a[1], lo, hi, a[4], right));
}

static rt_val bsx_insort(rt_val *a, bool right)
{
    int64_t lo, hi;
    bsx_args(a, &lo, &hi);
    rt_val probe = a[1];
    if (!bsx_absent(a[4])) {
        rt_val x = a[1];
        probe = rt_val_call(a[4], &x, 1);
    }
    int64_t index = bsx_search(a[0], probe, lo, hi, a[4], right);
    rt_val args[2] = { rt_val_int(index), a[1] };
    switch (rt_val_tag(a[0])) {
    case RT_T_LIST: case RT_T_OBJ: case RT_T_BYTEARRAY:
        rt_val_call_method(a[0], "insert", args, 2);
        break;
    default:
        rt_attr_err_suffix_hook = sg_fallback_suffix;
        rt_fail_fmt("AttributeError", "'%s' object has no attribute 'insert'", tag_name(a[0]));
    }
    return rt_val_none();
}

static rt_val bsx_bisect_left(rt_val *a, int64_t n) { (void)n; return bsx_bisect(a, false); }
static rt_val bsx_bisect_right(rt_val *a, int64_t n) { (void)n; return bsx_bisect(a, true); }
static rt_val bsx_insort_left(rt_val *a, int64_t n) { (void)n; return bsx_insort(a, false); }
static rt_val bsx_insort_right(rt_val *a, int64_t n) { (void)n; return bsx_insort(a, true); }

static const uint8_t bsx_kwdef[1] = { 1 };
static const rt_sig bsx_sig = { .nposonly = 0, .nkwonly = 1, .varargs = 0, .varkw = 0, .kwhasdef = bsx_kwdef, .bind = bsx_bind };
#define BSX_FUNC(var, cfn, qual) static rt_func var = { .fn = cfn, .name = qual, .nparams = -1, .sig = &bsx_sig }
BSX_FUNC(bsxf_bisect_left, bsx_bisect_left, "bisect_left");
BSX_FUNC(bsxf_bisect_right, bsx_bisect_right, "bisect_right");
BSX_FUNC(bsxf_insort_left, bsx_insort_left, "insort_left");
BSX_FUNC(bsxf_insort_right, bsx_insort_right, "insort_right");

static void nm_build__bisect(rt_obj *m)
{
    nm_set(m, "bisect_left", sys_func_val(&bsxf_bisect_left));
    nm_set(m, "bisect_right", sys_func_val(&bsxf_bisect_right));
    nm_set(m, "insort_left", sys_func_val(&bsxf_insort_left));
    nm_set(m, "insort_right", sys_func_val(&bsxf_insort_right));
}

void rt_reg_mod__bisect(void) { rt_native_register("_bisect", nm_build__bisect); }
