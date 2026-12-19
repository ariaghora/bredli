/* Native core `itertools` (C in CPython: Modules/itertoolsmodule.c). Included by rt.c after rt_core_random.inc.
 * Every iterator is a class value of the native-class kind: an instance of rt_it_obj with the slots __init__, __iter__ (returns self) and __next__
 * (raises StopIteration when done), so `for`, list(), sum() and the other consumers drive them through rt_obj_iter.
 * Here: count, repeat, accumulate, chain (+ chain.from_iterable), compress, filterfalse, islice, starmap, takewhile, dropwhile, cycle.
 * Not written yet (docs/GAPS.md): groupby, tee, zip_longest, product, permutations, combinations, combinations_with_replacement, pairwise, batched. */

typedef struct rt_it_obj {
    rt_obj base;
    rt_iter it, it2;            /* the source iterators */
    rt_val a, b, c;             /* per class: see each _init */
    int64_t n, m, k, cnt;
    rt_val *buf;                /* cycle: the saved items */
    rt_iter *its;               /* map: the iterators of the iterables */
    int ready, flag, flag2;
} rt_it_obj;

static rt_class itc_count, itc_repeat, itc_accumulate, itc_chain, itc_compress, itc_filterfalse, itc_islice, itc_starmap, itc_takewhile,
    itc_dropwhile, itc_cycle;

static rt_it_obj *itl_self(rt_val *a, int64_t n, rt_class *cls, const char *meth)
{
    if (n < 1 || !rt_val_is_obj(a[0]) || !rt_class_is_subclass(rt_val_obj_ptr(a[0])->cls, cls)) {
        rt_fail_fmt("TypeError", "descriptor '%s' requires a '%s' object", meth, cls->name);
    }
    return (rt_it_obj *)rt_val_obj_ptr(a[0]);
}

static rt_val itl_iter(rt_val *a, int64_t n)
{
    if (n != 1 || !rt_val_is_obj(a[0])) rt_fail("TypeError", "__iter__() takes no arguments");
    return a[0];
}

static _Noreturn void itl_stop(void) { rt_fail("StopIteration", ""); }

static bool itl_is_int(rt_val v) { return rt_val_is_int(v) || rt_val_is_bool(v); }
static bool itl_is_number(rt_val v) { return rt_val_is_int(v) || rt_val_is_bool(v) || rt_val_is_float(v) || rt_val_is_big(v); }

static rt_val itl_repr(const char *name, rt_val x, const rt_val *y)
{
    rt_str rx = rt_val_repr(x);
    rt_str ry = { 0 };
    if (y) ry = rt_val_repr(*y);
    size_t mark = g_sb.len;
    sb_puts(name);
    sb_putc('(');
    sb_put(rx.p, (size_t)rx.len);
    if (y) {
        sb_puts(", ");
        sb_put(ry.p, (size_t)ry.len);
    }
    sb_putc(')');
    return rt_val_str(sb_take(mark));
}

/* ---------- count(start=0, step=1) ---------- */

static rt_val count_init(rt_val *a, int64_t n)
{
    rt_it_obj *s = itl_self(a, n, &itc_count, "__init__");
    if (!itl_is_number(a[1]) || !itl_is_number(a[2])) rt_fail("TypeError", "a number is required");
    s->a = a[1];
    s->b = a[2];
    s->ready = 1;
    return rt_val_none();
}

static rt_val count_next(rt_val *a, int64_t n)
{
    rt_it_obj *s = itl_self(a, n, &itc_count, "__next__");
    if (!s->ready) itl_stop();
    rt_val r = s->a;
    s->a = rt_val_add(s->a, s->b);
    return r;
}

static rt_val count_repr(rt_val *a, int64_t n)
{
    rt_it_obj *s = itl_self(a, n, &itc_count, "__repr__");
    bool unit = rt_val_is_int(s->b) && rt_val_i48(s->b) == 1;
    return itl_repr("count", s->a, unit ? NULL : &s->b);
}

/* ---------- repeat(object, times=<absent>) ---------- */

static rt_val repeat_init(rt_val *a, int64_t n)
{
    rt_it_obj *s = itl_self(a, n, &itc_repeat, "__init__");
    s->a = a[1];
    s->flag = 0;
    if (!rt_val_is_dummy(a[2])) {
        if (!itl_is_int(a[2])) rt_fail_fmt("TypeError", "'%s' object cannot be interpreted as an integer", tag_name(a[2]));
        s->flag = 1;
        s->n = rt_val_i48(a[2]) > 0 ? rt_val_i48(a[2]) : 0;
    }
    s->ready = 1;
    return rt_val_none();
}

static rt_val repeat_next(rt_val *a, int64_t n)
{
    rt_it_obj *s = itl_self(a, n, &itc_repeat, "__next__");
    if (!s->ready) itl_stop();
    if (s->flag) {
        if (s->n <= 0) itl_stop();
        s->n--;
    }
    return s->a;
}

static rt_val repeat_repr(rt_val *a, int64_t n)
{
    rt_it_obj *s = itl_self(a, n, &itc_repeat, "__repr__");
    rt_val times = rt_val_int(s->n);
    return itl_repr("repeat", s->a, s->flag ? &times : NULL);
}

/* ---------- accumulate(iterable, func=None, *, initial=None) ---------- */
/* a = func (None: addition), b = the running total, c = initial; flag: a total exists, flag2: initial is still to be returned */

static rt_val accumulate_init(rt_val *a, int64_t n)
{
    rt_it_obj *s = itl_self(a, n, &itc_accumulate, "__init__");
    s->it = rt_val_iter(a[1]);
    s->a = rt_val_is_dummy(a[2]) ? rt_val_none() : a[2];
    s->c = a[3];
    s->flag = 0;
    s->flag2 = !rt_val_is_dummy(a[3]) && !rt_val_is_none(a[3]);
    s->ready = 1;
    return rt_val_none();
}

static rt_val accumulate_next(rt_val *a, int64_t n)
{
    rt_it_obj *s = itl_self(a, n, &itc_accumulate, "__next__");
    if (!s->ready) itl_stop();
    if (s->flag2) {
        s->flag2 = 0;
        s->b = s->c;
        s->flag = 1;
        return s->b;
    }
    rt_val v;
    if (!rt_iter_next(&s->it, &v)) {
        s->ready = 0;
        itl_stop();
    }
    if (!s->flag) {
        s->b = v;
        s->flag = 1;
        return v;
    }
    if (rt_val_is_none(s->a)) {
        s->b = rt_val_add(s->b, v);
    } else {
        rt_val args[2] = { s->b, v };
        s->b = rt_val_call(s->a, args, 2);
    }
    return s->b;
}

/* ---------- chain(*iterables), chain.from_iterable(iterable) ---------- */
/* it = the iterator over the iterables, it2 = the active one (flag: there is one) */

static rt_val chain_init(rt_val *a, int64_t n)
{
    rt_it_obj *s = itl_self(a, n, &itc_chain, "__init__");
    rt_tuple *t = rt_tuple_new(n - 1);
    for (int64_t i = 1; i < n; i++) t->items[i - 1] = a[i];
    s->it = rt_tuple_iter(t);
    s->flag = 0;
    s->ready = 1;
    return rt_val_none();
}

static rt_val chain_next(rt_val *a, int64_t n)
{
    rt_it_obj *s = itl_self(a, n, &itc_chain, "__next__");
    if (!s->ready) itl_stop();
    for (;;) {
        if (!s->flag) {
            rt_val src;
            if (!rt_iter_next(&s->it, &src)) {
                s->ready = 0;
                itl_stop();
            }
            s->it2 = rt_val_iter(src);
            s->flag = 1;
        }
        rt_val v;
        if (rt_iter_next(&s->it2, &v)) return v;
        s->flag = 0;
    }
}

static rt_val chain_from_iterable(rt_val *a, int64_t n)
{
    if (n != 1) rt_fail_fmt("TypeError", "chain.from_iterable() takes exactly one argument (%lld given)", (long long)n);
    rt_class_init(&itc_chain);
    rt_it_obj *s = (rt_it_obj *)rt_obj_new(&itc_chain, sizeof(rt_it_obj));
    s->it = rt_val_iter(a[0]);
    s->ready = 1;
    return rt_val_obj(&s->base);
}

/* ---------- compress(data, selectors) ---------- */

static rt_val compress_init(rt_val *a, int64_t n)
{
    rt_it_obj *s = itl_self(a, n, &itc_compress, "__init__");
    if (n == 1) rt_fail("TypeError", "compress() missing required argument 'data' (pos 1)");
    if (n == 2) rt_fail("TypeError", "compress() missing required argument 'selectors' (pos 2)");
    if (n > 3) rt_fail_fmt("TypeError", "compress() takes at most 2 arguments (%lld given)", (long long)(n - 1));
    s->it = rt_val_iter(a[1]);
    s->it2 = rt_val_iter(a[2]);
    s->ready = 1;
    return rt_val_none();
}

static rt_val compress_next(rt_val *a, int64_t n)
{
    rt_it_obj *s = itl_self(a, n, &itc_compress, "__next__");
    if (!s->ready) itl_stop();
    for (;;) {
        rt_val d, sel;
        if (!rt_iter_next(&s->it, &d) || !rt_iter_next(&s->it2, &sel)) {
            s->ready = 0;
            itl_stop();
        }
        if (rt_val_truthy(sel)) return d;
    }
}

/* ---------- filterfalse(predicate, iterable) ---------- */

static rt_val filterfalse_init(rt_val *a, int64_t n)
{
    rt_it_obj *s = itl_self(a, n, &itc_filterfalse, "__init__");
    if (n != 3) rt_fail_fmt("TypeError", "filterfalse expected 2 arguments, got %lld", (long long)(n - 1));
    s->a = a[1];
    s->it = rt_val_iter(a[2]);
    s->ready = 1;
    return rt_val_none();
}

static rt_val filterfalse_next(rt_val *a, int64_t n)
{
    rt_it_obj *s = itl_self(a, n, &itc_filterfalse, "__next__");
    if (!s->ready) itl_stop();
    for (;;) {
        rt_val v;
        if (!rt_iter_next(&s->it, &v)) {
            s->ready = 0;
            itl_stop();
        }
        bool ok;
        if (rt_val_is_none(s->a)) {
            ok = rt_val_truthy(v);
        } else {
            rt_val args[1] = { v };
            ok = rt_val_truthy(rt_val_call(s->a, args, 1));
        }
        if (!ok) return v;
    }
}

/* ---------- takewhile / dropwhile (predicate, iterable) ---------- */

static rt_val whilepair_init(rt_val *a, int64_t n, rt_class *cls, const char *name)
{
    rt_it_obj *s = itl_self(a, n, cls, "__init__");
    if (n != 3) rt_fail_fmt("TypeError", "%s expected 2 arguments, got %lld", name, (long long)(n - 1));
    s->a = a[1];
    s->it = rt_val_iter(a[2]);
    s->flag = 0;
    s->ready = 1;
    return rt_val_none();
}

static rt_val takewhile_init(rt_val *a, int64_t n) { return whilepair_init(a, n, &itc_takewhile, "takewhile"); }
static rt_val dropwhile_init(rt_val *a, int64_t n) { return whilepair_init(a, n, &itc_dropwhile, "dropwhile"); }

static rt_val takewhile_next(rt_val *a, int64_t n)
{
    rt_it_obj *s = itl_self(a, n, &itc_takewhile, "__next__");
    if (!s->ready || s->flag) itl_stop();
    rt_val v;
    if (!rt_iter_next(&s->it, &v)) {
        s->flag = 1;
        itl_stop();
    }
    rt_val args[1] = { v };
    if (!rt_val_truthy(rt_val_call(s->a, args, 1))) {
        s->flag = 1;
        itl_stop();
    }
    return v;
}

static rt_val dropwhile_next(rt_val *a, int64_t n)
{
    rt_it_obj *s = itl_self(a, n, &itc_dropwhile, "__next__");
    if (!s->ready) itl_stop();
    for (;;) {
        rt_val v;
        if (!rt_iter_next(&s->it, &v)) {
            s->ready = 0;
            itl_stop();
        }
        if (s->flag) return v;
        rt_val args[1] = { v };
        if (!rt_val_truthy(rt_val_call(s->a, args, 1))) {
            s->flag = 1;
            return v;
        }
    }
}

/* ---------- starmap(function, iterable) ---------- */

static rt_val starmap_init(rt_val *a, int64_t n)
{
    rt_it_obj *s = itl_self(a, n, &itc_starmap, "__init__");
    if (n != 3) rt_fail_fmt("TypeError", "starmap expected 2 arguments, got %lld", (long long)(n - 1));
    s->a = a[1];
    s->it = rt_val_iter(a[2]);
    s->ready = 1;
    return rt_val_none();
}

static rt_val starmap_next(rt_val *a, int64_t n)
{
    rt_it_obj *s = itl_self(a, n, &itc_starmap, "__next__");
    if (!s->ready) itl_stop();
    rt_val v;
    if (!rt_iter_next(&s->it, &v)) {
        s->ready = 0;
        itl_stop();
    }
    rt_list *args = rt_list_new();
    (void)rt_val_iter(v);                                   /* TypeError: 'int' object is not iterable */
    rt_star_extend(args, v);
    return rt_call_ex(s->a, args, NULL);
}

/* ---------- islice(iterable, stop) / islice(iterable, start, stop[, step]) ---------- */
/* n = the index of the next item to return, m = stop (-1: none), k = step, cnt = items taken from the source */

static int64_t itl_islice_arg(rt_val v, const char *msg)
{
    if (rt_val_is_none(v)) return -1;
    if (itl_is_int(v) && rt_val_i48(v) >= 0) return rt_val_i48(v);
    rt_fail("ValueError", msg);
}

static rt_val islice_init(rt_val *a, int64_t n)
{
    rt_it_obj *s = itl_self(a, n, &itc_islice, "__init__");
    if (n < 3) rt_fail_fmt("TypeError", "islice expected at least 2 arguments, got %lld", (long long)(n - 1));
    if (n > 5) rt_fail_fmt("TypeError", "islice expected at most 4 arguments, got %lld", (long long)(n - 1));
    static const char stop_msg[] = "Stop argument for islice() must be None or an integer: 0 <= x <= sys.maxsize.";
    static const char idx_msg[] = "Indices for islice() must be None or an integer: 0 <= x <= sys.maxsize.";
    int64_t start = 0, stop = -1, step = 1;
    if (n == 3) {
        stop = itl_islice_arg(a[2], stop_msg);
    } else {
        if (!rt_val_is_none(a[2])) start = itl_islice_arg(a[2], idx_msg);
        stop = itl_islice_arg(a[3], idx_msg);
        if (n == 5 && !rt_val_is_none(a[4])) {
            if (!itl_is_int(a[4]) || rt_val_i48(a[4]) < 1) rt_fail("ValueError", "Step for islice() must be a positive integer or None.");
            step = rt_val_i48(a[4]);
        }
    }
    s->it = rt_val_iter(a[1]);
    s->n = start;
    s->m = stop;
    s->k = step;
    s->cnt = 0;
    s->ready = 1;
    return rt_val_none();
}

static rt_val islice_next(rt_val *a, int64_t n)
{
    rt_it_obj *s = itl_self(a, n, &itc_islice, "__next__");
    rt_val v;
    if (!s->ready) itl_stop();
    while (s->cnt < s->n) {
        if (!rt_iter_next(&s->it, &v)) goto done;
        s->cnt++;
    }
    if (s->m != -1 && s->cnt >= s->m) goto done;
    if (!rt_iter_next(&s->it, &v)) goto done;
    s->cnt++;
    {
        uint64_t old = (uint64_t)s->n;
        uint64_t nx = old + (uint64_t)s->k;
        s->n = (int64_t)nx;
        if (nx < old || (s->m != -1 && s->n > s->m)) s->n = s->m;
    }
    return v;
done:
    s->ready = 0;
    itl_stop();
}

/* ---------- cycle(iterable) ---------- */
/* flag: still reading the source (first pass), buf[0..n-1]: the items seen, m: capacity, k: the replay position */

static rt_val cycle_init(rt_val *a, int64_t n)
{
    rt_it_obj *s = itl_self(a, n, &itc_cycle, "__init__");
    if (n != 2) rt_fail_fmt("TypeError", "cycle expected 1 argument, got %lld", (long long)(n - 1));
    s->it = rt_val_iter(a[1]);
    s->flag = 1;
    s->n = 0;
    s->m = 0;
    s->k = 0;
    s->buf = NULL;
    s->ready = 1;
    return rt_val_none();
}

static rt_val cycle_next(rt_val *a, int64_t n)
{
    rt_it_obj *s = itl_self(a, n, &itc_cycle, "__next__");
    if (!s->ready) itl_stop();
    if (s->flag) {
        rt_val v;
        if (rt_iter_next(&s->it, &v)) {
            if (s->n == s->m) {
                int64_t cap = s->m ? s->m * 2 : 8;
                rt_val *nb = rt_alloc((size_t)cap * sizeof *nb);
                if (s->n) memcpy(nb, s->buf, (size_t)s->n * sizeof *nb);
                s->buf = nb;
                s->m = cap;
            }
            s->buf[s->n++] = v;
            return v;
        }
        s->flag = 0;
        s->k = 0;
    }
    if (s->n == 0) {
        s->ready = 0;
        itl_stop();
    }
    rt_val r = s->buf[s->k];
    s->k = s->k + 1 == s->n ? 0 : s->k + 1;
    return r;
}

/* ---------- map(function, iterable, ...) (a built-in type in CPython: Python/bltinmodule.c) ---------- */

static rt_val map_init(rt_val *a, int64_t n)
{
    rt_it_obj *s = itl_self(a, n, &rt_type_map, "__init__");
    if (n < 3) rt_fail("TypeError", "map() must have at least two arguments.");
    s->a = a[1];
    s->n = n - 2;
    s->its = rt_alloc((size_t)(n - 2) * sizeof *s->its);
    for (int64_t i = 0; i < n - 2; i++) s->its[i] = rt_val_iter(a[2 + i]);
    s->ready = 1;
    return rt_val_none();
}

static rt_val map_next(rt_val *a, int64_t n)
{
    rt_it_obj *s = itl_self(a, n, &rt_type_map, "__next__");
    if (!s->ready) itl_stop();
    rt_val *args = rt_alloc((size_t)s->n * sizeof *args);
    for (int64_t i = 0; i < s->n; i++) {
        if (!rt_iter_next(&s->its[i], &args[i])) {
            s->ready = 0;
            itl_stop();
        }
    }
    return rt_val_call(s->a, args, s->n);
}

static rt_val filter_init(rt_val *a, int64_t n)
{
    rt_it_obj *s = itl_self(a, n, &rt_type_filter, "__init__");
    if (n != 3) rt_fail_fmt("TypeError", "filter expected 2 arguments, got %lld", (long long)(n - 1));
    s->a = a[1];
    s->it = rt_val_iter(a[2]);
    s->ready = 1;
    return rt_val_none();
}

static rt_val filter_next(rt_val *a, int64_t n)
{
    rt_it_obj *s = itl_self(a, n, &rt_type_filter, "__next__");
    if (!s->ready) itl_stop();
    rt_val item;
    while (rt_iter_next(&s->it, &item)) {
        rt_val keep = (rt_val_is_none(s->a)) ? item : rt_val_call(s->a, &item, 1);
        if (rt_val_truthy(keep)) return item;
    }
    s->ready = 0;
    itl_stop();
}

/* ---------- the class descriptors ---------- */

#define ITL_FUNC(var, cfn, qual) static rt_func var = { .fn = cfn, .name = qual, .nparams = -1 }
#define ITL_FUNC_KW(var, cfn, qual, np, nd, dflt, pn) \
    static rt_func var = { .fn = cfn, .name = qual, .nparams = np, .ndefaults = nd, .defaults = dflt, .pnames = pn }
#define ITL_SLOT(label, fobj) RT_SLOT_FN(label, fobj)

static rt_val itl_count_defaults[2] = { RT_VAL_INT_INIT(0), RT_VAL_INT_INIT(1) };
static const char *const itl_count_names[] = { "self", "start", "step" };
ITL_FUNC_KW(itf_count_init, count_init, "count.__init__", 3, 2, itl_count_defaults, itl_count_names);
ITL_FUNC(itf_count_next, count_next, "count.__next__");
ITL_FUNC(itf_count_repr, count_repr, "count.__repr__");

static rt_val itl_repeat_defaults[1] = { RT_VAL_DUMMY_INIT };
static const char *const itl_repeat_names[] = { "self", "object", "times" };
ITL_FUNC_KW(itf_repeat_init, repeat_init, "repeat.__init__", 3, 1, itl_repeat_defaults, itl_repeat_names);
ITL_FUNC(itf_repeat_next, repeat_next, "repeat.__next__");
ITL_FUNC(itf_repeat_repr, repeat_repr, "repeat.__repr__");

static rt_val itl_acc_defaults[1] = { RT_VAL_NONE_INIT };
static const char *const itl_acc_names[] = { "self", "iterable", "func", "initial" };
static const uint8_t itl_acc_kwdef[1] = { 1 };
static const rt_sig itl_acc_sig = { .nposonly = 0, .nkwonly = 1, .varargs = 0, .varkw = 0, .kwhasdef = itl_acc_kwdef };
static rt_func itf_acc_init = { .fn = accumulate_init, .name = "accumulate.__init__", .nparams = 3, .ndefaults = 1, .defaults = itl_acc_defaults,
                                .pnames = itl_acc_names, .sig = &itl_acc_sig };
ITL_FUNC(itf_acc_next, accumulate_next, "accumulate.__next__");

ITL_FUNC(itf_chain_init, chain_init, "chain.__init__");
ITL_FUNC(itf_chain_next, chain_next, "chain.__next__");
ITL_FUNC(itf_chain_from, chain_from_iterable, "chain.from_iterable");
ITL_FUNC(itf_compress_init, compress_init, "compress.__init__");
ITL_FUNC(itf_compress_next, compress_next, "compress.__next__");
ITL_FUNC(itf_filterfalse_init, filterfalse_init, "filterfalse.__init__");
ITL_FUNC(itf_filterfalse_next, filterfalse_next, "filterfalse.__next__");
ITL_FUNC(itf_takewhile_init, takewhile_init, "takewhile.__init__");
ITL_FUNC(itf_takewhile_next, takewhile_next, "takewhile.__next__");
ITL_FUNC(itf_dropwhile_init, dropwhile_init, "dropwhile.__init__");
ITL_FUNC(itf_dropwhile_next, dropwhile_next, "dropwhile.__next__");
ITL_FUNC(itf_starmap_init, starmap_init, "starmap.__init__");
ITL_FUNC(itf_starmap_next, starmap_next, "starmap.__next__");
ITL_FUNC(itf_islice_init, islice_init, "islice.__init__");
ITL_FUNC(itf_islice_next, islice_next, "islice.__next__");
ITL_FUNC(itf_cycle_init, cycle_init, "cycle.__init__");
ITL_FUNC(itf_cycle_next, cycle_next, "cycle.__next__");
ITL_FUNC(itf_iter, itl_iter, "__iter__");

static rt_slot itl_count_slots[] = { ITL_SLOT("__init__", itf_count_init), ITL_SLOT("__iter__", itf_iter), ITL_SLOT("__next__", itf_count_next),
                                     ITL_SLOT("__repr__", itf_count_repr) };
static rt_slot itl_repeat_slots[] = { ITL_SLOT("__init__", itf_repeat_init), ITL_SLOT("__iter__", itf_iter), ITL_SLOT("__next__", itf_repeat_next),
                                      ITL_SLOT("__repr__", itf_repeat_repr) };
static rt_slot itl_acc_slots[] = { ITL_SLOT("__init__", itf_acc_init), ITL_SLOT("__iter__", itf_iter), ITL_SLOT("__next__", itf_acc_next) };
static rt_slot itl_chain_slots[] = { ITL_SLOT("__init__", itf_chain_init), ITL_SLOT("__iter__", itf_iter), ITL_SLOT("__next__", itf_chain_next) };
static rt_cattr itl_chain_cattrs[] = { RT_CATTR_FN("from_iterable", itf_chain_from) };
static rt_slot itl_compress_slots[] = { ITL_SLOT("__init__", itf_compress_init), ITL_SLOT("__iter__", itf_iter),
                                        ITL_SLOT("__next__", itf_compress_next) };
static rt_slot itl_filterfalse_slots[] = { ITL_SLOT("__init__", itf_filterfalse_init), ITL_SLOT("__iter__", itf_iter),
                                           ITL_SLOT("__next__", itf_filterfalse_next) };
static rt_slot itl_takewhile_slots[] = { ITL_SLOT("__init__", itf_takewhile_init), ITL_SLOT("__iter__", itf_iter),
                                         ITL_SLOT("__next__", itf_takewhile_next) };
static rt_slot itl_dropwhile_slots[] = { ITL_SLOT("__init__", itf_dropwhile_init), ITL_SLOT("__iter__", itf_iter),
                                         ITL_SLOT("__next__", itf_dropwhile_next) };
static rt_slot itl_starmap_slots[] = { ITL_SLOT("__init__", itf_starmap_init), ITL_SLOT("__iter__", itf_iter), ITL_SLOT("__next__", itf_starmap_next) };
static rt_slot itl_islice_slots[] = { ITL_SLOT("__init__", itf_islice_init), ITL_SLOT("__iter__", itf_iter), ITL_SLOT("__next__", itf_islice_next) };
static rt_slot itl_cycle_slots[] = { ITL_SLOT("__init__", itf_cycle_init), ITL_SLOT("__iter__", itf_iter), ITL_SLOT("__next__", itf_cycle_next) };

ITL_FUNC(itf_map_init, map_init, "map.__init__");
ITL_FUNC(itf_map_next, map_next, "map.__next__");
static rt_slot itl_map_slots[] = { ITL_SLOT("__init__", itf_map_init), ITL_SLOT("__iter__", itf_iter), ITL_SLOT("__next__", itf_map_next) };
rt_class rt_type_map = { .name = "map", .slots = itl_map_slots, .nslots = 3, .size = sizeof(rt_it_obj), .ready = RT_CLS_BUILTIN };

ITL_FUNC(itf_filter_init, filter_init, "filter.__init__");
ITL_FUNC(itf_filter_next, filter_next, "filter.__next__");
static rt_slot itl_filter_slots[] = { ITL_SLOT("__init__", itf_filter_init), ITL_SLOT("__iter__", itf_iter), ITL_SLOT("__next__", itf_filter_next) };
rt_class rt_type_filter = { .name = "filter", .slots = itl_filter_slots, .nslots = 3, .size = sizeof(rt_it_obj), .ready = RT_CLS_BUILTIN };

static rt_class itc_count = { .name = "count", .slots = itl_count_slots, .nslots = 4, .size = sizeof(rt_it_obj) };
static rt_class itc_repeat = { .name = "repeat", .slots = itl_repeat_slots, .nslots = 4, .size = sizeof(rt_it_obj) };
static rt_class itc_accumulate = { .name = "accumulate", .slots = itl_acc_slots, .nslots = 3, .size = sizeof(rt_it_obj) };
static rt_class itc_chain = { .name = "chain", .slots = itl_chain_slots, .nslots = 3, .cattrs = itl_chain_cattrs, .ncattrs = 1,
                              .size = sizeof(rt_it_obj) };
static rt_class itc_compress = { .name = "compress", .slots = itl_compress_slots, .nslots = 3, .size = sizeof(rt_it_obj) };
static rt_class itc_filterfalse = { .name = "filterfalse", .slots = itl_filterfalse_slots, .nslots = 3, .size = sizeof(rt_it_obj) };
static rt_class itc_takewhile = { .name = "takewhile", .slots = itl_takewhile_slots, .nslots = 3, .size = sizeof(rt_it_obj) };
static rt_class itc_dropwhile = { .name = "dropwhile", .slots = itl_dropwhile_slots, .nslots = 3, .size = sizeof(rt_it_obj) };
static rt_class itc_starmap = { .name = "starmap", .slots = itl_starmap_slots, .nslots = 3, .size = sizeof(rt_it_obj) };
static rt_class itc_islice = { .name = "islice", .slots = itl_islice_slots, .nslots = 3, .size = sizeof(rt_it_obj) };
static rt_class itc_cycle = { .name = "cycle", .slots = itl_cycle_slots, .nslots = 3, .size = sizeof(rt_it_obj) };

/* ---------- permutations(iterable, r=None) ---------- */

typedef struct rt_perm_obj {
    rt_obj base;
    rt_val *pool;
    int64_t *indices;
    int64_t *cycles;
    int64_t n;
    int64_t r;
    int started;
    int ready;
} rt_perm_obj;

static rt_class itc_permutations;

static rt_perm_obj *perm_self(rt_val *a, int64_t n, const char *meth)
{
    if (n < 1 || !rt_val_is_obj(a[0]) || !rt_class_is_subclass(rt_val_obj_ptr(a[0])->cls, &itc_permutations)) {
        rt_fail_fmt("TypeError", "descriptor '%s' requires a 'itertools.permutations' object", meth);
    }
    return (rt_perm_obj *)rt_val_obj_ptr(a[0]);
}

static rt_val perm_init(rt_val *a, int64_t n)
{
    (void)n;
    rt_perm_obj *s = perm_self(a, 1, "__init__");
    rt_list *lst = rt_list_new();
    rt_iter it = rt_val_iter(a[1]);
    rt_val item;
    while (rt_iter_next(&it, &item)) rt_list_append(lst, item);
    int64_t pool_n = lst->len;
    int64_t r = pool_n;
    if (!rt_val_is_none(a[2])) {
        if (!rt_val_is_int(a[2]) && !rt_val_is_bool(a[2])) {
            rt_fail("TypeError", "Expected int as r");
        }
        r = rt_val_i48(a[2]);
        if (r < 0) rt_fail("ValueError", "r must be non-negative");
    }
    s->n = pool_n;
    s->r = r;
    s->started = 0;
    if (r > pool_n) {
        s->ready = 0;
        return rt_val_none();
    }
    s->pool = pool_n > 0 ? (rt_val *)rt_alloc((size_t)pool_n * sizeof(rt_val)) : NULL;
    for (int64_t i = 0; i < pool_n; i++) s->pool[i] = rt_list_get(lst, i);
    s->indices = pool_n > 0 ? (int64_t *)rt_alloc_atomic((size_t)pool_n * sizeof(int64_t)) : NULL;
    for (int64_t i = 0; i < pool_n; i++) s->indices[i] = i;
    s->cycles = r > 0 ? (int64_t *)rt_alloc_atomic((size_t)r * sizeof(int64_t)) : NULL;
    for (int64_t i = 0; i < r; i++) s->cycles[i] = pool_n - i;
    s->ready = 1;
    return rt_val_none();
}

static rt_val perm_next(rt_val *a, int64_t n)
{
    rt_perm_obj *s = perm_self(a, n, "__next__");
    if (!s->ready) itl_stop();
    if (!s->started) {
        s->started = 1;
        rt_tuple *t = rt_tuple_new(s->r);
        for (int64_t i = 0; i < s->r; i++) t->items[i] = s->pool[s->indices[i]];
        if (s->r == 0) s->ready = 0;
        return rt_val_tuple(t);
    }
    for (int64_t i = s->r - 1; i >= 0; i--) {
        s->cycles[i]--;
        if (s->cycles[i] == 0) {
            int64_t tmp = s->indices[i];
            for (int64_t j = i; j < s->n - 1; j++) s->indices[j] = s->indices[j + 1];
            s->indices[s->n - 1] = tmp;
            s->cycles[i] = s->n - i;
        } else {
            int64_t j = s->cycles[i];
            int64_t tmp = s->indices[i];
            s->indices[i] = s->indices[s->n - j];
            s->indices[s->n - j] = tmp;
            rt_tuple *t = rt_tuple_new(s->r);
            for (int64_t k = 0; k < s->r; k++) t->items[k] = s->pool[s->indices[k]];
            return rt_val_tuple(t);
        }
    }
    s->ready = 0;
    itl_stop();
}

static rt_val itl_perm_defaults[1] = { RT_VAL_NONE_INIT };
static const char *const itl_perm_names[3] = { "self", "iterable", "r" };
ITL_FUNC_KW(itf_perm_init, perm_init, "permutations.__init__", 3, 1, itl_perm_defaults, itl_perm_names);
ITL_FUNC(itf_perm_next, perm_next, "permutations.__next__");
static rt_slot itl_perm_slots[] = { ITL_SLOT("__init__", itf_perm_init), ITL_SLOT("__iter__", itf_iter), ITL_SLOT("__next__", itf_perm_next) };
static rt_class itc_permutations = { .name = "permutations", .slots = itl_perm_slots, .nslots = 3, .size = sizeof(rt_perm_obj) };

/* ---------- product(*iterables, repeat=1) ---------- */

typedef struct rt_prod_obj {
    rt_obj base;
    rt_tuple **pools;
    int64_t *indices;
    int64_t npools;
    int ready;
} rt_prod_obj;

static rt_class itc_product;

static rt_prod_obj *prod_self(rt_val *a, int64_t n, const char *meth)
{
    if (n < 1 || !rt_val_is_obj(a[0]) || !rt_class_is_subclass(rt_val_obj_ptr(a[0])->cls, &itc_product)) {
        rt_fail_fmt("TypeError", "descriptor '%s' requires a 'itertools.product' object", meth);
    }
    return (rt_prod_obj *)rt_val_obj_ptr(a[0]);
}

static rt_val prod_init(rt_val *a, int64_t n)
{
    /* rt_sig: nparams=1 (self), nkwonly=1 (repeat), varargs=1 (*iterables) -> a[0]=self, a[1]=repeat, a[2]=iterables tuple */
    (void)n;
    rt_prod_obj *s = prod_self(a, 1, "__init__");
    int64_t repeat = 1;
    if (!rt_val_is_dummy(a[1])) {
        if (!rt_val_is_int(a[1]) && !rt_val_is_bool(a[1])) {
            rt_fail_fmt("TypeError", "'%s' object cannot be interpreted as an integer", tag_name(a[1]));
        }
        repeat = rt_val_i48(a[1]);
        if (repeat < 0) rt_fail("ValueError", "repeat argument cannot be negative");
    }
    rt_tuple *args = rt_val_tuple_ptr(a[2]);
    int64_t nargs = args->len;
    int64_t npools = nargs * repeat;
    rt_tuple **base_pools = nargs > 0 ? (rt_tuple **)rt_alloc((size_t)nargs * sizeof(rt_tuple *)) : NULL;
    int any_empty = 0;
    for (int64_t i = 0; i < nargs; i++) {
        rt_list *lst = rt_list_new();
        rt_iter it = rt_val_iter(args->items[i]);
        rt_val item;
        while (rt_iter_next(&it, &item)) rt_list_append(lst, item);
        if (lst->len == 0) any_empty = 1;
        rt_tuple *pt = rt_tuple_new(lst->len);
        for (int64_t j = 0; j < lst->len; j++) pt->items[j] = rt_list_get(lst, j);
        base_pools[i] = pt;
    }
    if (repeat > 0 && any_empty) {
        s->npools = 0;
        s->pools = NULL;
        s->indices = NULL;
        s->ready = 0;
        return rt_val_none();
    }
    s->npools = npools;
    s->pools = npools > 0 ? (rt_tuple **)rt_alloc((size_t)npools * sizeof(rt_tuple *)) : NULL;
    s->indices = npools > 0 ? (int64_t *)rt_alloc_atomic((size_t)npools * sizeof(int64_t)) : NULL;
    for (int64_t r = 0; r < repeat; r++) {
        for (int64_t i = 0; i < nargs; i++) {
            s->pools[r * nargs + i] = base_pools[i];
            s->indices[r * nargs + i] = 0;
        }
    }
    s->ready = 1;
    return rt_val_none();
}

static rt_val prod_next(rt_val *a, int64_t n)
{
    rt_prod_obj *s = prod_self(a, n, "__next__");
    if (!s->ready) itl_stop();
    rt_tuple *t = rt_tuple_new(s->npools);
    for (int64_t i = 0; i < s->npools; i++) {
        t->items[i] = s->pools[i]->items[s->indices[i]];
    }
    if (s->npools == 0) {
        s->ready = 0;
        return rt_val_tuple(t);
    }
    int advanced = 0;
    for (int64_t i = s->npools - 1; i >= 0; i--) {
        s->indices[i]++;
        if (s->indices[i] < s->pools[i]->len) {
            advanced = 1;
            break;
        }
        s->indices[i] = 0;
    }
    if (!advanced) s->ready = 0;
    return rt_val_tuple(t);
}

static const char *const itl_prod_names[2] = { "self", "repeat" };
static const uint8_t itl_prod_kwdef[1] = { 1 };
static const rt_sig itl_prod_sig = { .nposonly = 1, .nkwonly = 1, .varargs = 1, .varkw = 0, .kwhasdef = itl_prod_kwdef };
static rt_func itf_prod_init = { .fn = prod_init, .name = "product.__init__", .nparams = 1, .pnames = itl_prod_names, .sig = &itl_prod_sig };
ITL_FUNC(itf_prod_next, prod_next, "product.__next__");
static rt_slot itl_prod_slots[] = { ITL_SLOT("__init__", itf_prod_init), ITL_SLOT("__iter__", itf_iter), ITL_SLOT("__next__", itf_prod_next) };
static rt_class itc_product = { .name = "product", .slots = itl_prod_slots, .nslots = 3, .size = sizeof(rt_prod_obj) };

/* ---------- combinations(iterable, r) & combinations_with_replacement(iterable, r) ---------- */

typedef struct rt_comb_obj {
    rt_obj base;
    rt_tuple *pool;
    int64_t *indices;
    int64_t r;
    int ready;
    int with_repl;
} rt_comb_obj;

static rt_class itc_combinations;
static rt_class itc_cwr;

static rt_comb_obj *comb_self(rt_val *a, int64_t n, rt_class *cls, const char *meth)
{
    if (n < 1 || !rt_val_is_obj(a[0]) || !rt_class_is_subclass(rt_val_obj_ptr(a[0])->cls, cls)) {
        rt_fail_fmt("TypeError", "descriptor '%s' requires a 'itertools.%s' object", meth, cls->name);
    }
    return (rt_comb_obj *)rt_val_obj_ptr(a[0]);
}

static rt_val comb_init_common(rt_val *a, int64_t n, rt_class *cls, int with_repl)
{
    rt_comb_obj *s = comb_self(a, n, cls, "__init__");
    if (n != 3) rt_fail_fmt("TypeError", "%s() takes exactly 2 arguments (%lld given)", cls->name, (long long)(n - 1));
    if (!itl_is_int(a[2])) rt_fail("TypeError", "Expected int as r");
    int64_t r = rt_val_i48(a[2]);
    if (r < 0) rt_fail("ValueError", "r cannot be negative");
    rt_list *lst = rt_list_new();
    rt_iter it = rt_val_iter(a[1]);
    rt_val item;
    while (rt_iter_next(&it, &item)) rt_list_append(lst, item);
    rt_tuple *pool = rt_tuple_new(lst->len);
    for (int64_t i = 0; i < lst->len; i++) pool->items[i] = rt_list_get(lst, i);
    s->pool = pool;
    s->r = r;
    s->with_repl = with_repl;
    if ((!with_repl && r > pool->len) || (with_repl && pool->len == 0 && r > 0)) {
        s->indices = NULL;
        s->ready = 0;
        return rt_val_none();
    }
    s->indices = r > 0 ? (int64_t *)rt_alloc_atomic((size_t)r * sizeof(int64_t)) : NULL;
    for (int64_t i = 0; i < r; i++) s->indices[i] = with_repl ? 0 : i;
    s->ready = 1;
    return rt_val_none();
}

static rt_val comb_init(rt_val *a, int64_t n) { return comb_init_common(a, n, &itc_combinations, 0); }
static rt_val cwr_init(rt_val *a, int64_t n) { return comb_init_common(a, n, &itc_cwr, 1); }

static rt_val comb_next_common(rt_val *a, int64_t n, rt_class *cls)
{
    rt_comb_obj *s = comb_self(a, n, cls, "__next__");
    if (!s->ready) itl_stop();
    int64_t r = s->r;
    int64_t plen = s->pool->len;
    rt_tuple *t = rt_tuple_new(r);
    for (int64_t i = 0; i < r; i++) t->items[i] = s->pool->items[s->indices[i]];
    if (r == 0) {
        s->ready = 0;
        return rt_val_tuple(t);
    }
    if (!s->with_repl) {
        int64_t i = r - 1;
        while (i >= 0 && s->indices[i] == i + plen - r) i--;
        if (i < 0) {
            s->ready = 0;
        } else {
            s->indices[i]++;
            for (int64_t j = i + 1; j < r; j++) s->indices[j] = s->indices[j - 1] + 1;
        }
    } else {
        int64_t i = r - 1;
        while (i >= 0 && s->indices[i] == plen - 1) i--;
        if (i < 0) {
            s->ready = 0;
        } else {
            int64_t v = s->indices[i] + 1;
            for (int64_t j = i; j < r; j++) s->indices[j] = v;
        }
    }
    return rt_val_tuple(t);
}

static rt_val comb_next(rt_val *a, int64_t n) { return comb_next_common(a, n, &itc_combinations); }
static rt_val cwr_next(rt_val *a, int64_t n) { return comb_next_common(a, n, &itc_cwr); }

static const char *const itl_comb_names[3] = { "self", "iterable", "r" };
ITL_FUNC_KW(itf_comb_init, comb_init, "combinations.__init__", 3, 0, NULL, itl_comb_names);
ITL_FUNC(itf_comb_next, comb_next, "combinations.__next__");
static rt_slot itl_comb_slots[] = { ITL_SLOT("__init__", itf_comb_init), ITL_SLOT("__iter__", itf_iter), ITL_SLOT("__next__", itf_comb_next) };
static rt_class itc_combinations = { .name = "combinations", .slots = itl_comb_slots, .nslots = 3, .size = sizeof(rt_comb_obj) };

ITL_FUNC_KW(itf_cwr_init, cwr_init, "combinations_with_replacement.__init__", 3, 0, NULL, itl_comb_names);
ITL_FUNC(itf_cwr_next, cwr_next, "combinations_with_replacement.__next__");
static rt_slot itl_cwr_slots[] = { ITL_SLOT("__init__", itf_cwr_init), ITL_SLOT("__iter__", itf_iter), ITL_SLOT("__next__", itf_cwr_next) };
static rt_class itc_cwr = { .name = "combinations_with_replacement", .slots = itl_cwr_slots, .nslots = 3, .size = sizeof(rt_comb_obj) };

/* ---------- zip_longest(*iterables, fillvalue=None) ---------- */

typedef struct rt_zipl_obj {
    rt_obj base;
    rt_iter *iters;
    uint8_t *active;
    int64_t niters;
    int64_t nactive;
    rt_val fillvalue;
} rt_zipl_obj;

static rt_class itc_zip_longest;

static rt_zipl_obj *zipl_self(rt_val *a, int64_t n, const char *meth)
{
    if (n < 1 || !rt_val_is_obj(a[0]) || !rt_class_is_subclass(rt_val_obj_ptr(a[0])->cls, &itc_zip_longest)) {
        rt_fail_fmt("TypeError", "descriptor '%s' requires a 'itertools.zip_longest' object", meth);
    }
    return (rt_zipl_obj *)rt_val_obj_ptr(a[0]);
}

static rt_val zipl_init(rt_val *a, int64_t n)
{
    /* rt_sig: nparams=1 (self), nkwonly=1 (fillvalue), varargs=1 (*iterables) -> a[0]=self, a[1]=fillvalue, a[2]=iterables tuple */
    (void)n;
    rt_zipl_obj *s = zipl_self(a, 1, "__init__");
    s->fillvalue = (!rt_val_is_dummy(a[1])) ? a[1] : rt_val_none();
    rt_tuple *args = rt_val_tuple_ptr(a[2]);
    int64_t niters = args->len;
    s->niters = niters;
    s->nactive = niters;
    s->iters = niters > 0 ? (rt_iter *)rt_alloc((size_t)niters * sizeof(rt_iter)) : NULL;
    s->active = niters > 0 ? (uint8_t *)rt_alloc_atomic((size_t)niters) : NULL;
    for (int64_t i = 0; i < niters; i++) {
        s->iters[i] = rt_val_iter(args->items[i]);
        s->active[i] = 1;
    }
    return rt_val_none();
}

static rt_val zipl_next(rt_val *a, int64_t n)
{
    rt_zipl_obj *s = zipl_self(a, n, "__next__");
    if (s->nactive == 0) itl_stop();
    rt_tuple *t = rt_tuple_new(s->niters);
    int yielded = 0;
    for (int64_t i = 0; i < s->niters; i++) {
        if (s->active[i]) {
            rt_val v;
            if (rt_iter_next(&s->iters[i], &v)) {
                t->items[i] = v;
                yielded = 1;
            } else {
                s->active[i] = 0;
                s->nactive--;
                t->items[i] = s->fillvalue;
            }
        } else {
            t->items[i] = s->fillvalue;
        }
    }
    if (!yielded) itl_stop();
    return rt_val_tuple(t);
}

static const char *const itl_zipl_names[2] = { "self", "fillvalue" };
static const uint8_t itl_zipl_kwdef[1] = { 1 };
static const rt_sig itl_zipl_sig = { .nposonly = 1, .nkwonly = 1, .varargs = 1, .varkw = 0, .kwhasdef = itl_zipl_kwdef };
static rt_func itf_zipl_init = { .fn = zipl_init, .name = "zip_longest.__init__", .nparams = 1, .pnames = itl_zipl_names, .sig = &itl_zipl_sig };
ITL_FUNC(itf_zipl_next, zipl_next, "zip_longest.__next__");
static rt_slot itl_zipl_slots[] = { ITL_SLOT("__init__", itf_zipl_init), ITL_SLOT("__iter__", itf_iter), ITL_SLOT("__next__", itf_zipl_next) };
static rt_class itc_zip_longest = { .name = "zip_longest", .slots = itl_zipl_slots, .nslots = 3, .size = sizeof(rt_zipl_obj) };

/* ---------- groupby(iterable, key=None) ---------- */

typedef struct rt_groupby_obj {
    rt_obj base;
    rt_iter it;
    rt_val keyfunc;
    rt_val tgtkey;
    rt_val currkey;
    rt_val currvalue;
    int64_t id;
    int has_curr;
    int has_tgt;
    int done;
} rt_groupby_obj;

typedef struct rt_grouper_obj {
    rt_obj base;
    rt_groupby_obj *parent;
    int64_t id;
} rt_grouper_obj;

static rt_class itc_groupby;
static rt_class itc_grouper;

static rt_groupby_obj *gb_self(rt_val *a, int64_t n, const char *meth)
{
    if (n < 1 || !rt_val_is_obj(a[0]) || !rt_class_is_subclass(rt_val_obj_ptr(a[0])->cls, &itc_groupby)) {
        rt_fail_fmt("TypeError", "descriptor '%s' requires a 'itertools.groupby' object", meth);
    }
    return (rt_groupby_obj *)rt_val_obj_ptr(a[0]);
}

static void gb_step(rt_groupby_obj *s)
{
    rt_val v;
    if (s->done || !rt_iter_next(&s->it, &v)) {
        s->done = 1;
        s->has_curr = 0;
        return;
    }
    s->currvalue = v;
    s->currkey = (!rt_val_is_none(s->keyfunc)) ? rt_val_call(s->keyfunc, &v, 1) : v;
    s->has_curr = 1;
}

static rt_val gb_init(rt_val *a, int64_t n)
{
    rt_groupby_obj *s = gb_self(a, n, "__init__");
    if (n < 2 || n > 3) rt_fail_fmt("TypeError", "groupby() takes 1 or 2 arguments (%lld given)", (long long)(n - 1));
    s->it = rt_val_iter(a[1]);
    s->keyfunc = (n == 3) ? a[2] : rt_val_none();
    s->tgtkey = rt_val_none();
    s->currkey = rt_val_none();
    s->currvalue = rt_val_none();
    s->id = 0;
    s->has_curr = 0;
    s->has_tgt = 0;
    s->done = 0;
    return rt_val_none();
}

static rt_val grouper_next(rt_val *a, int64_t n)
{
    if (n < 1 || !rt_val_is_obj(a[0]) || !rt_class_is_subclass(rt_val_obj_ptr(a[0])->cls, &itc_grouper)) {
        rt_fail("TypeError", "descriptor '__next__' requires a 'itertools._grouper' object");
    }
    rt_grouper_obj *g = (rt_grouper_obj *)rt_val_obj_ptr(a[0]);
    rt_groupby_obj *p = g->parent;
    if (!p || p->id != g->id) itl_stop();
    if (!p->has_curr) {
        gb_step(p);
        if (!p->has_curr) itl_stop();
    }
    if (!rt_val_eq(p->currkey, p->tgtkey)) itl_stop();
    rt_val r = p->currvalue;
    p->has_curr = 0;
    return r;
}

ITL_FUNC(itf_grouper_next, grouper_next, "_grouper.__next__");
static rt_slot itl_grouper_slots[] = { ITL_SLOT("__iter__", itf_iter), ITL_SLOT("__next__", itf_grouper_next) };
static rt_class itc_grouper = { .name = "_grouper", .slots = itl_grouper_slots, .nslots = 2, .size = sizeof(rt_grouper_obj) };

static rt_val gb_next(rt_val *a, int64_t n)
{
    rt_groupby_obj *s = gb_self(a, n, "__next__");
    s->id++;
    for (;;) {
        if (!s->has_curr) {
            gb_step(s);
            if (!s->has_curr) itl_stop();
        }
        if (!s->has_tgt || !rt_val_eq(s->currkey, s->tgtkey)) break;
        s->has_curr = 0;
    }
    s->tgtkey = s->currkey;
    s->has_tgt = 1;
    rt_class_init(&itc_grouper);
    rt_grouper_obj *g = (rt_grouper_obj *)rt_obj_new(&itc_grouper, sizeof(rt_grouper_obj));
    g->parent = s;
    g->id = s->id;
    rt_tuple *pair = rt_tuple_new(2);
    pair->items[0] = s->currkey;
    pair->items[1] = rt_val_obj(&g->base);
    return rt_val_tuple(pair);
}

static rt_val itl_gb_defaults[1] = { RT_VAL_NONE_INIT };
static const char *const itl_gb_names[3] = { "self", "iterable", "key" };
ITL_FUNC_KW(itf_gb_init, gb_init, "groupby.__init__", 3, 1, itl_gb_defaults, itl_gb_names);
ITL_FUNC(itf_gb_next, gb_next, "groupby.__next__");
static rt_slot itl_gb_slots[] = { ITL_SLOT("__init__", itf_gb_init), ITL_SLOT("__iter__", itf_iter), ITL_SLOT("__next__", itf_gb_next) };
static rt_class itc_groupby = { .name = "groupby", .slots = itl_gb_slots, .nslots = 3, .size = sizeof(rt_groupby_obj) };

/* ---------- batched(iterable, n, *, strict=False) ---------- */

typedef struct rt_batched_obj {
    rt_obj base;
    rt_iter it;
    int64_t batch_size;
    int strict;
    int done;
} rt_batched_obj;

static rt_class itc_batched;

static rt_batched_obj *batched_self(rt_val *a, int64_t n, const char *meth)
{
    if (n < 1 || !rt_val_is_obj(a[0]) || !rt_class_is_subclass(rt_val_obj_ptr(a[0])->cls, &itc_batched)) {
        rt_fail_fmt("TypeError", "descriptor '%s' requires a 'itertools.batched' object", meth);
    }
    return (rt_batched_obj *)rt_val_obj_ptr(a[0]);
}

static rt_val batched_init(rt_val *a, int64_t n)
{
    /* rt_sig: nparams=3 (self, iterable, n), nkwonly=1 (strict) */
    (void)n;
    rt_batched_obj *s = batched_self(a, 1, "__init__");
    int64_t bsz = tm_int_arg(a[2]);
    if (bsz < 1) rt_fail("ValueError", "n must be at least one");
    s->it = rt_val_iter(a[1]);
    s->batch_size = bsz;
    s->strict = (!rt_val_is_dummy(a[3])) ? (rt_val_truthy(a[3]) ? 1 : 0) : 0;
    s->done = 0;
    return rt_val_none();
}

static rt_val batched_next(rt_val *a, int64_t n)
{
    rt_batched_obj *s = batched_self(a, n, "__next__");
    if (s->done) itl_stop();
    rt_list *buf = rt_list_new();
    for (int64_t i = 0; i < s->batch_size; i++) {
        rt_val v;
        if (!rt_iter_next(&s->it, &v)) {
            s->done = 1;
            break;
        }
        rt_list_append(buf, v);
    }
    if (buf->len == 0) {
        s->done = 1;
        itl_stop();
    }
    if (s->strict && buf->len < s->batch_size) {
        s->done = 1;
        rt_fail("ValueError", "batched(): incomplete batch");
    }
    rt_tuple *t = rt_tuple_new(buf->len);
    for (int64_t i = 0; i < buf->len; i++) t->items[i] = rt_list_item(buf, i);
    return rt_val_tuple(t);
}

static const char *const itl_batched_names[4] = { "self", "iterable", "n", "strict" };
static const uint8_t itl_batched_kwdef[1] = { 1 };
static const rt_sig itl_batched_sig = { .nposonly = 1, .nkwonly = 1, .varargs = 0, .varkw = 0, .kwhasdef = itl_batched_kwdef };
static rt_func itf_batched_init = {
    .fn = batched_init, .name = "batched.__init__", .nparams = 3, .pnames = itl_batched_names, .sig = &itl_batched_sig
};
ITL_FUNC(itf_batched_next, batched_next, "batched.__next__");
static rt_slot itl_batched_slots[] = { ITL_SLOT("__init__", itf_batched_init), ITL_SLOT("__iter__", itf_iter), ITL_SLOT("__next__", itf_batched_next) };
static rt_class itc_batched = { .name = "batched", .slots = itl_batched_slots, .nslots = 3, .size = sizeof(rt_batched_obj) };

static void nm_build_itertools(rt_obj *m)
{
    nm_set(m, "count", rt_val_class(&itc_count));
    nm_set(m, "repeat", rt_val_class(&itc_repeat));
    nm_set(m, "accumulate", rt_val_class(&itc_accumulate));
    nm_set(m, "chain", rt_val_class(&itc_chain));
    nm_set(m, "compress", rt_val_class(&itc_compress));
    nm_set(m, "filterfalse", rt_val_class(&itc_filterfalse));
    nm_set(m, "takewhile", rt_val_class(&itc_takewhile));
    nm_set(m, "dropwhile", rt_val_class(&itc_dropwhile));
    nm_set(m, "starmap", rt_val_class(&itc_starmap));
    nm_set(m, "islice", rt_val_class(&itc_islice));
    nm_set(m, "cycle", rt_val_class(&itc_cycle));
    nm_set(m, "permutations", rt_val_class(&itc_permutations));
    nm_set(m, "product", rt_val_class(&itc_product));
    nm_set(m, "combinations", rt_val_class(&itc_combinations));
    nm_set(m, "combinations_with_replacement", rt_val_class(&itc_cwr));
    nm_set(m, "zip_longest", rt_val_class(&itc_zip_longest));
    nm_set(m, "groupby", rt_val_class(&itc_groupby));
    nm_set(m, "batched", rt_val_class(&itc_batched));
}

void rt_reg_mod_itertools(void) { rt_native_register("itertools", nm_build_itertools); }
