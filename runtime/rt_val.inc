/* canopy runtime, part 4: the generic tagged-value operations (rt_val_*). Included by rt.c after rt_cont.inc. */

#define IS_SEQ(v) ((v).tag == RT_T_STR || (v).tag == RT_T_LIST || (v).tag == RT_T_TUPLE)
static _Noreturn void index_type_error(const char *what, rt_val i);

/* ---------- range values with bounds or a length beyond int64 ----------
 * A range with such a bound, or with more than 2**63 - 1 items, keeps its bounds in r->big (rt_val_range_lazy). Its items, slices, membership,
 * equality and repr are computed here in ints of any size with the arithmetic of CPython's rangeobject.c. */

static bool range_pint_of(rt_val x, rt_pint *out)                /* an int, a bool or a float with an integer value, as an int of any size */
{
    if (IS_INTLIKE(x)) { *out = x.tag == RT_T_BIG ? x : rt_pi(x.v.i); return true; }
    if (x.tag == RT_T_FLOAT) {
        double f = x.v.f;
        if (!isfinite(f) || f != floor(f)) return false;
        *out = (f >= -9223372036854775808.0 && f < 9223372036854775808.0) ? rt_pi((rt_int)f) : rt_big_from_double(f);
        return true;
    }
    return false;
}

static bool range_find_pint(const rt_range *r, rt_pint v, rt_pint *pos)      /* the position of the integer v among the items */
{
    rt_pint st, sp, stp;
    range_bounds(r, &st, &sp, &stp);
    rt_pint len = range_len_pint(r);
    if (!rt_itruth(len)) return false;
    rt_pint d = rt_isub(v, st);
    if (rt_itruth(rt_imod(d, stp))) return false;                      /* between two items */
    rt_pint q = rt_ifloordiv(d, stp);
    if (rt_ilt(q, rt_pi(0)) || !rt_ilt(q, len)) return false;
    *pos = q;
    return true;
}

bool range_search(const rt_range *r, rt_val x, rt_pint *pos)     /* x equals an item: the position of the first one */
{
    if (x.tag == RT_T_OBJ) {                                       /* an instance: its __eq__ decides, so the items are compared one by one like CPython's iteration */
        rt_val rv;
        rv.tag = RT_T_RANGE;
        rv.v.r = (rt_range *)r;
        rt_iter it = rt_val_iter(rv);
        rt_val e;
        int64_t k = 0;
        while (rt_iter_next(&it, &e)) {
            if (rt_val_eq(e, x)) { *pos = rt_pi(k); return true; }
            k++;
        }
        return false;
    }
    rt_pint v;
    return range_pint_of(x, &v) && range_find_pint(r, v, pos);
}

static bool range_eq_big(const rt_range *x, const rt_range *y)          /* == where a range has big[] */
{
    rt_pint lx = range_len_pint(x), ly = range_len_pint(y);
    if (rt_ine(lx, ly)) return false;
    if (!rt_itruth(lx)) return true;                                   /* two empty ranges are equal */
    rt_pint sx, ex, px, sy, ey, py;
    range_bounds(x, &sx, &ex, &px);
    range_bounds(y, &sy, &ey, &py);
    return rt_ieq(sx, sy) && (rt_ieq(lx, rt_pi(1)) || rt_ieq(px, py));
}

/* r[i] where r has big[] or i is beyond int64: CPython's compute_item */
static rt_val range_item_pint(const rt_range *r, rt_val i)
{
    rt_pint st, sp, stp;
    range_bounds(r, &st, &sp, &stp);
    rt_pint len = range_len_pint(r), k = i.tag == RT_T_BIG ? i : rt_pi(i.v.i);
    if (rt_ilt(k, rt_pi(0))) k = rt_iadd(k, len);
    if (rt_ilt(k, rt_pi(0)) || !rt_ilt(k, len)) rt_fail("IndexError", "range object index out of range");
    return rt_iadd(st, rt_imul(k, stp));
}

static rt_pint slice_pint(rt_val v)                                     /* a bound of a slice of a range, as an int of any size */
{
    if (!IS_INTLIKE(v)) rt_fail("TypeError", "slice indices must be integers or None or have an __index__ method");
    return v.tag == RT_T_BIG ? v : rt_pi(v.v.i);
}

/* r[a:b:c] where r has big[] or a bound of the slice is beyond int64: CPython's compute_slice with _PySlice_GetLongIndices */
static rt_val range_slice_pint(const rt_range *r, rt_val a, rt_val b, rt_val c)
{
    rt_pint st0, sp0, stp0;
    range_bounds(r, &st0, &sp0, &stp0);
    rt_pint len = range_len_pint(r), zero = rt_pi(0), one = rt_pi(1);
    rt_pint step = c.tag == RT_T_NONE ? one : slice_pint(c);          /* the step first (0 is an error), then start, then stop */
    if (!rt_itruth(step)) rt_fail("ValueError", "slice step cannot be zero");
    bool neg = rt_ilt(step, zero);
    rt_pint lower = neg ? rt_pi(-1) : zero, upper = neg ? rt_isub(len, one) : len;
    rt_val ends[2] = { a, b };
    rt_pint at[2];
    for (int k = 0; k < 2; k++) {
        if (ends[k].tag == RT_T_NONE) { at[k] = (k == 0) == neg ? upper : lower; continue; }
        rt_pint x = slice_pint(ends[k]);
        if (rt_ilt(x, zero)) { x = rt_iadd(x, len); if (rt_ilt(x, lower)) x = lower; }
        else if (rt_igt(x, upper)) x = upper;
        at[k] = x;
    }
    return rt_val_rangep(rt_iadd(st0, rt_imul(at[0], stp0)), rt_iadd(st0, rt_imul(at[1], stp0)), rt_imul(stp0, step));
}

const char *tag_name(rt_val v)
{
    switch (v.tag) {
    case RT_T_INT: case RT_T_BIG: return "int";
    case RT_T_FLOAT: return "float";
    case RT_T_BOOL: return "bool";
    case RT_T_NONE: return "NoneType";
    case RT_T_STR: return "str";
    case RT_T_LIST: return "list";
    case RT_T_DICT: return v.v.d->proxy ? "mappingproxy" : "dict";
    case RT_T_TUPLE: return "tuple";
    case RT_T_OBJ: return v.v.o->cls ? v.v.o->cls->name : "object";
    case RT_T_CLASS: return "type";
    case RT_T_FUNC: return "function";
    case RT_T_VIEW: return v.v.w->kind == RT_VIEW_KEYS ? "dict_keys" : v.v.w->kind == RT_VIEW_VALUES ? "dict_values" : "dict_items";
    case RT_T_RANGE: return "range";
    case RT_T_BOUND: return "method";
    case RT_T_SET: return v.v.st->frozen ? "frozenset" : "set";
    case RT_T_BYTES: return "bytes";
    case RT_T_BYTEARRAY: return "bytearray";
    case RT_T_MEMVIEW: return "memoryview";
    case RT_T_COMPLEX: return "complex";
    default: return "object";
    }
}

rt_str rt_val_type_name(rt_val a)
{
    if (a.tag == RT_T_CLASS) {                       /* the type of a class is its metaclass: `type` unless the class has another */
        const char *cn = rt_val_type(a).v.c->name;
        return (rt_str){ cn, (int64_t)strlen(cn) };
    }
    const char *n = tag_name(a);
    return (rt_str){ n, (int64_t)strlen(n) };
}

rt_bool rt_val_isinstance_kind(rt_val v, int kind)
{
    if (kind == RT_T_INT) return v.tag == RT_T_INT || v.tag == RT_T_BOOL || v.tag == RT_T_BIG || (v.tag == RT_T_OBJ && rt_cls_ops && rt_cls_ops->pl_obj_is_kind(v, kind));
    return v.tag == kind || (v.tag == RT_T_OBJ && rt_cls_ops && rt_cls_ops->pl_obj_is_kind(v, kind));
}

/* ---------- boxing / unboxing ---------- */

rt_val rt_val_str(rt_str s)
{
    rt_str_box *p = rt_alloc_uninit(sizeof *p);
    p->s = s;
    p->py_hash = -1;
    if (sizeof *p < 32u) memset((char *)p + sizeof *p, 0, 32u - sizeof *p);
    rt_val v;
    v.tag = RT_T_STR;
    v.v.s = &p->s;
    return v;
}

_Noreturn void expected(const char *what, rt_val v) { rt_fail_fmt("TypeError", "expected %s, got %s", what, tag_name(v)); }

/* a Value used as an index (range(x), chr(x), ...): CPython's __index__ text */
rt_int rt_val_as_int(rt_val v)
{
    if (v.tag == RT_T_OBJ && rt_cls_ops) rt_cls_ops->pl_unwrap_tag(&v, RT_T_INT);
    if (v.tag == RT_T_BIG) rt_big_index_fail(1);
    if (v.tag != RT_T_INT) rt_fail_fmt("TypeError", "'%s' object cannot be interpreted as an integer", tag_name(v));
    return v.v.i;
}
/* a Value used as a repeat count (`xs * v`, `xs *= v`): an int or a bool, else CPython's TypeError */
rt_int rt_val_count(rt_val v)
{
    if (v.tag == RT_T_OBJ) {
        if (rt_cls_ops) rt_cls_ops->pl_unwrap_tag(&v, RT_T_INT);
        if (v.tag == RT_T_OBJ) {
            rt_val idx;
            if (obj_dunder_nm(v, rt_wk(RT_WK_INDEX), NULL, 0, &idx)) {
                if (idx.tag == RT_T_INT || idx.tag == RT_T_BOOL) return idx.v.i;
                if (idx.tag == RT_T_BIG) rt_big_index_fail(1);
                rt_fail_fmt("TypeError", "__index__ returned non-int (type %s)", tag_name(idx));
            }
        }
    }
    if (v.tag == RT_T_BOOL) return v.v.i;
    if (v.tag == RT_T_BIG) rt_big_index_fail(1);
    if (v.tag != RT_T_INT) rt_fail_fmt("TypeError", "can't multiply sequence by non-int of type '%s'", tag_name(v));
    return v.v.i;
}
rt_pint rt_val_as_pint(rt_val v)    /* a Value that must be an int (enumerate's start, an int slot): the text of __index__ */
{
    if (v.tag == RT_T_OBJ && rt_cls_ops) rt_cls_ops->pl_unwrap_tag(&v, RT_T_INT);
    if (v.tag != RT_T_INT && v.tag != RT_T_BIG) rt_fail_fmt("TypeError", "'%s' object cannot be interpreted as an integer", tag_name(v));
    return v;
}
rt_float rt_val_as_float(rt_val v) { if (v.tag != RT_T_FLOAT) expected("float", v); return v.v.f; }
rt_bool rt_val_as_bool(rt_val v) { if (v.tag != RT_T_BOOL) expected("bool", v); return v.v.i != 0; }
rt_str rt_val_as_str(rt_val v) { if (v.tag != RT_T_STR && !(rt_cls_ops && rt_cls_ops->pl_unwrap_tag(&v, RT_T_STR))) expected("str", v); return *v.v.s; }
rt_none rt_val_as_none(rt_val v) { if (v.tag != RT_T_NONE) expected("None", v); return RT_NONE; }
rt_list *rt_val_as_list(rt_val v) { if (v.tag != RT_T_LIST && !(rt_cls_ops && rt_cls_ops->pl_unwrap_tag(&v, RT_T_LIST))) expected("list", v); return v.v.l; }
rt_dict *rt_val_as_dict(rt_val v) { if (v.tag != RT_T_DICT && !(rt_cls_ops && rt_cls_ops->pl_unwrap_tag(&v, RT_T_DICT))) expected("dict", v); return v.v.d; }
rt_tuple *rt_val_as_tuple(rt_val v) { if (v.tag != RT_T_TUPLE && !(rt_cls_ops && rt_cls_ops->pl_unwrap_tag(&v, RT_T_TUPLE))) expected("tuple", v); return v.v.t; }
rt_obj *rt_val_as_obj(rt_val v) { if (v.tag != RT_T_OBJ) expected("object", v); return v.v.o; }
rt_class *rt_val_as_class(rt_val v) { if (v.tag != RT_T_CLASS) expected("class", v); return v.v.c; }
rt_func *rt_val_as_func(rt_val v) { if (v.tag != RT_T_FUNC) expected("function", v); return v.v.fn; }
rt_num rt_val_as_num(rt_val v) { if (!IS_NUM(v)) expected("number", v); return v; }

/* ---------- equality and ordering ---------- */

static rt_bool view_contains(const rt_view *w, rt_val item);

static rt_val view_item(const rt_view *w, const rt_dict_entry *e)
{
    if (w->kind != RT_VIEW_ITEMS) return e->key;
    rt_tuple *t = rt_tuple_new(2);
    t->items[0] = e->key;
    t->items[1] = e->value;
    return rt_val_tuple(t);
}

/* keys()/items() views compare like sets, also against a set or frozenset; values() views compare only by identity */
static rt_bool view_eq(rt_val a, rt_val b)
{
    const rt_view *x = a.tag == RT_T_VIEW ? a.v.w : b.v.w;
    rt_val other = a.tag == RT_T_VIEW ? b : a;
    if (x->kind == RT_VIEW_VALUES) return a.tag == RT_T_VIEW && b.tag == RT_T_VIEW && a.v.w == b.v.w;
    if (other.tag == RT_T_VIEW) {
        const rt_view *y = other.v.w;
        if (x == y) return true;
        if (y->kind == RT_VIEW_VALUES || x->d->len != y->d->len) return false;
        rt_enter();
        for (int64_t i = 0; i < x->d->nent; i++) {
            const rt_dict_entry *e = &x->d->ent[i];
            if (e->key.tag == RT_T_DUMMY) continue;
            if (!view_contains(y, view_item(x, e))) { rt_leave(); return false; }
        }
        rt_leave();
        return true;
    }
    if (other.tag == RT_T_SET) {
        if ((int64_t)other.v.st->used != x->d->len) return false;
        rt_enter();
        for (int64_t i = 0; i < x->d->nent; i++) {
            const rt_dict_entry *e = &x->d->ent[i];
            if (e->key.tag == RT_T_DUMMY) continue;
            if (!rt_set_ops->has(other.v.st, view_item(x, e))) { rt_leave(); return false; }
        }
        rt_leave();
        return true;
    }
    return false;
}

#define RT_EQ_RARE ((1u << RT_T_OBJ) | (1u << RT_T_VIEW) | (1u << RT_T_BYTES) | (1u << RT_T_BYTEARRAY) | (1u << RT_T_MEMVIEW))
_Static_assert(RT_T_OBJ < 32 && RT_T_VIEW < 32 && RT_T_BYTES < 32 && RT_T_BYTEARRAY < 32 && RT_T_MEMVIEW < 32, "the tags of instances, views and bytes fit a 32-bit mask");

/* The instance paths of the generic operations live in these helpers, which return the result (RT_T_DUMMY: no special method answered), so that
 * no address-taken local sits in the frame of the number-only paths: with such a local the compiler gave every call of rt_val_add and friends a
 * larger frame, and the Value-heavy bench programs ran 3 to 8 % slower than before instances had special methods (measured, docs/STATUS.md M5).
 * The helpers used to be marked noinline, a compiler attribute; plain C11 has none. Measured with the whole portable change, noinline gone included
 * (bench/compare.py, best of 7 interleaved, against the build that still had it): value_tree +2.4 %, value_untyped +1.4 %, class_particles -1.5 %,
 * all inside the noise of those short runs. */
static rt_val obj_cmp_val(const rt_name *m, const rt_name *rm, rt_val a, rt_val b)
{
    rt_val r;
    if (rt_obj_cmp_nm(m, rm, a, b, &r)) return r;
    r.tag = RT_T_DUMMY;
    return r;
}

static rt_val obj_binop_val(const rt_name *m, const rt_name *rm, rt_val a, rt_val b)
{
    rt_val r;
    if (rt_obj_binop_nm(m, rm, a, b, &r)) return r;
    r.tag = RT_T_DUMMY;
    return r;
}

static rt_val obj_unary_val(rt_val a, const rt_name *m)
{
    rt_val r;
    if (rt_obj_special_nm(a, m, NULL, 0, &r)) return r;
    r.tag = RT_T_DUMMY;
    return r;
}

static rt_val obj_iadd_val(rt_val a, rt_val b)
{
    rt_val r;
    if (rt_obj_special_nm(a, rt_wk(RT_WK_IADD), &b, 1, &r) && !rt_is_not_impl_obj(r)) return r;
    r.tag = RT_T_DUMMY;
    return r;
}

rt_bool rt_val_eq(rt_val a, rt_val b)
{
    if (IS_NUM(a) && IS_NUM(b)) return rt_num_cmp(a, b) == 0;
    if ((a.tag == RT_T_COMPLEX || b.tag == RT_T_COMPLEX) && (a.tag == RT_T_COMPLEX || IS_NUM(a)) && (b.tag == RT_T_COMPLEX || IS_NUM(b)))
        return rt_complex_ops->eq(a, b);
    if (a.tag != b.tag || ((RT_EQ_RARE >> a.tag) & 1u)) {      /* the rare cases: different tags, instances (their __eq__), views */
        if (a.tag == RT_T_OBJ || b.tag == RT_T_OBJ) {
            rt_val r = obj_cmp_val(rt_wk(RT_WK_EQ), rt_wk(RT_WK_EQ), a, b);
            if (r.tag != RT_T_DUMMY) return rt_val_truthy(r);
        }
        if (IS_NUM(a)) return false;
        if (RT_BYTESLIKE_P(a) && RT_BYTESLIKE_P(b)) return rt_bytes_ops->eq(a, b);      /* bytes, bytearray and memoryview compare by content, across the three types */
        if (a.tag == RT_T_VIEW || b.tag == RT_T_VIEW) return view_eq(a, b);
        if (a.tag != b.tag) return false;
    }
    switch (a.tag) {
    case RT_T_NONE: return true;
    case RT_T_STR: {
        const rt_str *sa = a.v.s, *sb = b.v.s;
        if (sa == sb) return true;
        if (sa->len != sb->len) return false;
        int64_t ha = ((const rt_str_box *)sa)->py_hash, hb = ((const rt_str_box *)sb)->py_hash;
        if (ha != -1 && hb != -1 && ha != hb) return false;
        return sa->len == 0 || memcmp(sa->p, sb->p, (size_t)sa->len) == 0;
    }
    case RT_T_LIST: {
        if (a.v.l == b.v.l) return true;
        if (a.v.l->len != b.v.l->len) return false;
        if (a.v.l->kind == RT_LIST_INT && b.v.l->kind == RT_LIST_INT)
            return a.v.l->len == 0 || memcmp(a.v.l->u.i, b.v.l->u.i, (size_t)a.v.l->len * sizeof(rt_int)) == 0;
        rt_enter();
        for (int64_t i = 0; i < a.v.l->len && i < b.v.l->len; i++) {
            if (!rt_key_eq(rt_list_item(a.v.l, i), rt_list_item(b.v.l, i))) { rt_leave(); return false; }
        }
        rt_leave();
        return a.v.l->len == b.v.l->len;
    }
    case RT_T_TUPLE: {
        const rt_tuple *ta = a.v.t, *tb = b.v.t;
        if (ta == tb) return true;
        if (ta->len != tb->len) return false;
        if (ta->py_hash != -1 && tb->py_hash != -1 && ta->py_hash != tb->py_hash) return false;
        rt_enter();
        for (int64_t i = 0; i < ta->len; i++) if (!rt_key_eq(ta->items[i], tb->items[i])) { rt_leave(); return false; }
        rt_leave();
        return true;
    }
    case RT_T_DICT: {
        const rt_dict *x = a.v.d, *y = b.v.d;
        if (x == y) return true;
        if (x->len != y->len) return false;
        rt_enter();
        for (int64_t i = 0; i < x->nent; i++) {
            const rt_dict_entry *e = &x->ent[i];
            if (e->key.tag == RT_T_DUMMY) continue;
            int64_t j = dict_find((rt_dict *)y, e->key, e->hash, NULL);
            if (j < 0 || !rt_val_eq(e->value, y->ent[j].value)) { rt_leave(); return false; }
        }
        rt_leave();
        return true;
    }
    case RT_T_OBJ: return a.v.o == b.v.o;
    case RT_T_SET: return rt_set_ops->eq(a.v.st, b.v.st);
    case RT_T_CLASS: return a.v.c == b.v.c;
    case RT_T_FUNC: return a.v.fn == b.v.fn;
    case RT_T_BOUND: return a.v.m == b.v.m || (a.v.m->self.tag == b.v.m->self.tag && val_ident(a.v.m->self) == val_ident(b.v.m->self) && val_ident(a.v.m->fn) == val_ident(b.v.m->fn));
    case RT_T_RANGE: {
        const rt_range *x = a.v.r, *y = b.v.r;
        if (x->big || y->big) return range_eq_big(x, y);
        if (x->len != y->len) return false;
        if (x->len == 0) return true;
        return x->start == y->start && (x->len == 1 || x->step == y->step);
    }
    default: return false;
    }
}

rt_bool rt_val_ne(rt_val a, rt_val b)
{
    if (a.tag == RT_T_OBJ || b.tag == RT_T_OBJ) {
        rt_val r = obj_cmp_val(rt_wk(RT_WK_NE), rt_wk(RT_WK_NE), a, b);
        if (r.tag != RT_T_DUMMY) return rt_val_truthy(r);
    }
    return !rt_val_eq(a, b);
}

enum { ORD_LT, ORD_LE, ORD_GT, ORD_GE };

static bool ord_ints(int64_t x, int64_t y, int op)
{
    switch (op) { case ORD_LT: return x < y; case ORD_LE: return x <= y; case ORD_GT: return x > y; default: return x >= y; }
}

static bool val_order(rt_val a, rt_val b, int op);

bool view_setlike(rt_val v) { return v.tag == RT_T_VIEW && v.v.w->kind != RT_VIEW_VALUES; }

/* all_contained_in of CPython's dictview_richcompare: every item of s is in t */
static bool view_all_in(rt_val s, rt_val t)
{
    rt_iter it = rt_val_iter(s);
    rt_val k;
    rt_enter();
    while (rt_iter_next(&it, &k)) if (!rt_val_contains(t, k)) { rt_leave(); return false; }
    rt_leave();
    return true;
}

/* < <= > >= with a keys() / items() view and a set, frozenset or such a view (dictview_richcompare): 1 or 0; -1 is NotImplemented, which
 * leaves the TypeError (values() views and everything else are unordered). */
static int view_order(rt_val a, rt_val b, int op)
{
    bool left = view_setlike(a);
    if (!left && !view_setlike(b)) return -1;
    rt_val x = left ? a : b, o = left ? b : a;
    if (o.tag != RT_T_SET && !view_setlike(o)) return -1;
    if (!left) op ^= 2;                                         /* the reflected operator: LT <-> GT, LE <-> GE */
    int64_t lx = rt_val_len(x), lo = rt_val_len(o);
    switch (op) {
    case ORD_LT: return lx < lo && view_all_in(x, o);
    case ORD_LE: return lx <= lo && view_all_in(x, o);
    case ORD_GT: return lx > lo && view_all_in(o, x);
    default: return lx >= lo && view_all_in(o, x);
    }
}

static bool seq_order(const rt_val *x, int64_t nx, const rt_val *y, int64_t ny, int op)
{
    int64_t i = 0;
    rt_enter();
    while (i < nx && i < ny && rt_val_eq(x[i], y[i])) i++;
    bool r = i >= nx || i >= ny ? ord_ints(nx, ny, op) : val_order(x[i], y[i], op);
    rt_leave();
    return r;
}

static bool list_order(rt_list *x, rt_list *y, int op)
{
    if (x->kind == RT_LIST_INT && y->kind == RT_LIST_INT) {
        int64_t nx = x->len, ny = y->len, i = 0;
        const rt_int *xi = x->u.i, *yi = y->u.i;
        while (i < nx && i < ny && xi[i] == yi[i]) i++;
        return i >= nx || i >= ny ? ord_ints(nx, ny, op) : ord_ints(xi[i], yi[i], op);
    }
    int64_t i = 0;
    rt_enter();
    while (i < x->len && i < y->len && rt_val_eq(rt_list_item(x, i), rt_list_item(y, i))) i++;
    bool r = i >= x->len || i >= y->len ? ord_ints(x->len, y->len, op) : val_order(rt_list_item(x, i), rt_list_item(y, i), op);
    rt_leave();
    return r;
}

static bool val_order(rt_val a, rt_val b, int op)
{
    static const char *const syms[] = { "<", "<=", ">", ">=" };
    if (IS_NUM(a) && IS_NUM(b)) {
        int c = rt_num_cmp(a, b);
        if (c == 2) return false;
        return ord_ints(c, 0, op);
    }
    if (a.tag == b.tag) {
        if (a.tag == RT_T_STR) return ord_ints(rt_str_cmp(*a.v.s, *b.v.s), 0, op);
        if (a.tag == RT_T_LIST) return list_order(a.v.l, b.v.l, op);
        if (a.tag == RT_T_TUPLE) return seq_order(a.v.t->items, a.v.t->len, b.v.t->items, b.v.t->len, op);
        if (a.tag == RT_T_SET) return rt_set_ops->order(a.v.st, b.v.st, op);
    }
    if (RT_BYTES_P(a) && RT_BYTES_P(b)) return ord_ints(rt_bytes_ops->cmp(a, b), 0, op);     /* bytes and bytearray order by content; a memoryview is unordered */
    if (a.tag == RT_T_VIEW || b.tag == RT_T_VIEW) {
        int r = view_order(a, b, op);
        if (r >= 0) return r;
    }
    if (a.tag == RT_T_OBJ || b.tag == RT_T_OBJ) {
        static const int names[] = { RT_WK_LT, RT_WK_LE, RT_WK_GT, RT_WK_GE };
        static const int reflected[] = { RT_WK_GT, RT_WK_GE, RT_WK_LT, RT_WK_LE };
        rt_val r = obj_cmp_val(rt_wk(names[op]), rt_wk(reflected[op]), a, b);
        if (r.tag != RT_T_DUMMY) return rt_val_truthy(r);
    }
    rt_fail_fmt("TypeError", "'%s' not supported between instances of '%s' and '%s'", syms[op], tag_name(a), tag_name(b));
}

rt_bool rt_val_lt(rt_val a, rt_val b) { return val_order(a, b, ORD_LT); }
rt_bool rt_val_le(rt_val a, rt_val b) { return val_order(a, b, ORD_LE); }
rt_bool rt_val_gt(rt_val a, rt_val b) { return val_order(a, b, ORD_GT); }
rt_bool rt_val_ge(rt_val a, rt_val b) { return val_order(a, b, ORD_GE); }

rt_bool rt_val_truthy(rt_val a)
{
    switch (a.tag) {
    case RT_T_INT: case RT_T_BOOL: return a.v.i != 0;
    case RT_T_FLOAT: return a.v.f != 0.0;
    case RT_T_COMPLEX: return a.v.cx->re != 0.0 || a.v.cx->im != 0.0;
    case RT_T_NONE: return false;
    case RT_T_STR: return a.v.s->len != 0;
    case RT_T_LIST: return a.v.l->len != 0;
    case RT_T_TUPLE: return a.v.t->len != 0;
    case RT_T_DICT: return a.v.d->len != 0;
    case RT_T_VIEW: return a.v.w->d->len != 0;
    case RT_T_SET: return a.v.st->used != 0;
    case RT_T_RANGE: return a.v.r->len != 0;
    case RT_T_BYTES: case RT_T_BYTEARRAY: case RT_T_MEMVIEW: return a.v.by->len != 0;
    case RT_T_OBJ: return rt_obj_truthy(a);
    case RT_T_CLASS: return rt_obj_truthy(a);
    default: return true;
    }
}

/* ---------- arithmetic ---------- */

/* `a op= b` on Values: the emitter calls rt_aug_set(a, b) before the operator and rt_aug_clear() after it, so the TypeError of an operator that
 * no operand supports says "+=" as CPython does for an augmented assignment. The pair is compared, so an operator that a user method runs inside
 * the statement keeps the plain text; any exception clears the mark (rt_throw). */
bool rt_aug_on;
rt_val rt_aug_a, rt_aug_b;
static bool rt_aug_rooted;
void rt_aug_set(rt_val a, rt_val b)
{
    if (!rt_aug_rooted) {
        rt_aug_rooted = true;
        rt_gc_add_root(&rt_aug_a, sizeof rt_aug_a);
        rt_gc_add_root(&rt_aug_b, sizeof rt_aug_b);
    }
    rt_aug_a = a; rt_aug_b = b; rt_aug_on = true;
}
void rt_aug_clear(void) { rt_aug_on = false; }
static bool aug_same(rt_val x, rt_val y)         /* a str is boxed afresh for each call, so it is compared by content */
{
    if (x.tag != y.tag) return false;
    if (x.tag == RT_T_STR) return x.v.s->len == y.v.s->len && (x.v.s->len == 0 || memcmp(x.v.s->p, y.v.s->p, (size_t)x.v.s->len) == 0);
    return x.v.i == y.v.i;
}
static _Noreturn void unsupported_op(const char *op, rt_val a, rt_val b)
{
    if (rt_aug_on && aug_same(a, rt_aug_a) && aug_same(b, rt_aug_b))
        rt_fail_fmt("TypeError", "unsupported operand type(s) for %s=: '%s' and '%s'", strcmp(op, "** or pow()") == 0 ? "**" : op, tag_name(a), tag_name(b));
    rt_fail_fmt("TypeError", "unsupported operand type(s) for %s: '%s' and '%s'", op, tag_name(a), tag_name(b));
}

#define OBJ_BINOP(m, rm) do { if (a.tag == RT_T_OBJ || b.tag == RT_T_OBJ || (cls_live && (a.tag == RT_T_CLASS || b.tag == RT_T_CLASS))) { rt_val r_ = obj_binop_val(rt_wk(m), rt_wk(rm), a, b); if (r_.tag != RT_T_DUMMY) return r_; } } while (0)
#define OBJ_UNARY(m) do { if (a.tag == RT_T_OBJ) { rt_val r_ = obj_unary_val(a, rt_wk(m)); if (r_.tag != RT_T_DUMMY) return r_; } } while (0)

/* | & - ^ with a keys() / items() view on either side (dictviews_or, _PyDictView_Intersect, dictviews_sub, dictviews_xor): the result is a set and
 * the other operand is any iterable; a values() view has no such operators. */
static rt_val view_binop(int op, rt_val a, rt_val b)
{
    if (op == '&') {
        rt_val self = view_setlike(a) ? a : b, other = view_setlike(a) ? b : a;
        int64_t len = self.v.w->d->len;
        if (other.tag == RT_T_SET && !other.v.st->frozen && len <= (int64_t)other.v.st->used) return rt_set_call_method(other, "intersection", &self, 1);
        if (view_setlike(other) && other.v.w->d->len > len) { rt_val t = self; self = other; other = t; }
        rt_val r = rt_set_empty(0);
        rt_iter it = rt_val_iter(other);
        rt_val k;
        while (rt_iter_next(&it, &k)) if (view_contains(self.v.w, k)) rt_set_add(r.v.st, k);
        return r;
    }
    if (op == '^' && a.tag == RT_T_VIEW && b.tag == RT_T_VIEW && a.v.w->kind == RT_VIEW_ITEMS && b.v.w->kind == RT_VIEW_ITEMS) {
        rt_val r = rt_set_empty(0);                             /* two items() views: what b lacks from a, after what a lacks from b, in that order */
        for (int pass = 0; pass < 2; pass++) {
            const rt_view *src = pass == 0 ? b.v.w : a.v.w, *oth = pass == 0 ? a.v.w : b.v.w;
            for (int64_t i = 0; i < src->d->nent; i++) {
                const rt_dict_entry *e = &src->d->ent[i];
                if (e->key.tag == RT_T_DUMMY) continue;
                rt_val item = view_item(src, e);
                if (!view_contains(oth, item)) rt_set_add(r.v.st, item);
            }
        }
        return r;
    }
    rt_val r = rt_set_from(a.tag == RT_T_VIEW && a.v.w->kind == RT_VIEW_KEYS ? rt_val_dict(a.v.w->d) : a, 0);     /* dictviews_to_set: a keys() view is copied from its dict */
    rt_val arg = b;
    rt_set_call_method(r, op == '|' ? "update" : op == '-' ? "difference_update" : "symmetric_difference_update", &arg, 1);
    return r;
}

#define VIEW_BINOP(op, first) do { if ((first) && (view_setlike(a) || view_setlike(b))) return view_binop(op, a, b); } while (0)

static _Noreturn void concat_error(const char *what, rt_val b)
{
    rt_fail_fmt("TypeError", "can only concatenate %s (not \"%s\") to %s", what, tag_name(b), what);
}

rt_val rt_val_add(rt_val a, rt_val b)
{
    if (IS_NUM(a) && IS_NUM(b)) return rt_num_add(a, b);
    if ((a.tag == RT_T_COMPLEX || b.tag == RT_T_COMPLEX) && (a.tag == RT_T_COMPLEX || IS_NUM(a)) && (b.tag == RT_T_COMPLEX || IS_NUM(b)))
        return rt_complex_ops->add(a, b);
    OBJ_BINOP(RT_WK_ADD, RT_WK_RADD);
    if (a.tag == RT_T_STR) { if (b.tag != RT_T_STR) concat_error("str", b); return rt_val_str(rt_str_concat(*a.v.s, *b.v.s)); }
    if (a.tag == RT_T_LIST) { if (b.tag != RT_T_LIST) concat_error("list", b); return rt_val_list(rt_list_concat(a.v.l, b.v.l)); }
    if (a.tag == RT_T_TUPLE) { if (b.tag != RT_T_TUPLE) concat_error("tuple", b); return rt_val_tuple(rt_tuple_concat(a.v.t, b.v.t)); }
    if (RT_BYTES_P(a)) return rt_bytes_ops->add(a, b);
    unsupported_op("+", a, b);
}

/* rt_val_add for `x += y` and `x = x + y` (see rt_str_append): two strings append, anything else is rt_val_add. */
rt_val rt_val_append(rt_val a, rt_val b)
{
    if (a.tag == RT_T_STR && b.tag == RT_T_STR) return rt_val_str(rt_str_append(*a.v.s, *b.v.s));
    if (a.tag == RT_T_OBJ) {
        rt_val r = obj_iadd_val(a, b);
        if (r.tag != RT_T_DUMMY) return r;
    }
    return rt_val_add(a, b);
}

rt_val rt_val_sub(rt_val a, rt_val b)
{
    if (IS_NUM(a) && IS_NUM(b)) return rt_num_sub(a, b);
    if ((a.tag == RT_T_COMPLEX || b.tag == RT_T_COMPLEX) && (a.tag == RT_T_COMPLEX || IS_NUM(a)) && (b.tag == RT_T_COMPLEX || IS_NUM(b)))
        return rt_complex_ops->sub(a, b);
    if (a.tag == RT_T_SET && b.tag == RT_T_SET) return rt_set_ops->binop('-', a, b);
    OBJ_BINOP(RT_WK_SUB, RT_WK_RSUB);
    VIEW_BINOP('-', true);
    unsupported_op("-", a, b);
}

static rt_val repeat_seq(rt_val seq, rt_int n)
{
    if (seq.tag == RT_T_STR) return rt_val_str(rt_str_repeat(*seq.v.s, n));
    if (seq.tag == RT_T_LIST) return rt_val_list(rt_list_repeat(seq.v.l, n));
    return rt_val_tuple(rt_tuple_repeat(seq.v.t, n));
}

rt_val rt_val_mul(rt_val a, rt_val b)
{
    if (IS_NUM(a) && IS_NUM(b)) return rt_num_mul(a, b);
    if ((a.tag == RT_T_COMPLEX || b.tag == RT_T_COMPLEX) && (a.tag == RT_T_COMPLEX || IS_NUM(a)) && (b.tag == RT_T_COMPLEX || IS_NUM(b)))
        return rt_complex_ops->mul(a, b);
    OBJ_BINOP(RT_WK_MUL, RT_WK_RMUL);
    if (RT_BYTES_P(a)) {
        return rt_bytes_ops->mul(a, rt_val_count(b));
    }
    if (IS_SEQ(a)) {
        return repeat_seq(a, rt_val_count(b));
    }
    if (IS_SEQ(b)) {
        return repeat_seq(b, rt_val_count(a));
    }
    if (RT_BYTES_P(b)) {
        return rt_bytes_ops->mul(b, rt_val_count(a));
    }
    unsupported_op("*", a, b);
}

rt_val rt_val_truediv(rt_val a, rt_val b)
{
    if (IS_NUM(a) && IS_NUM(b)) return rt_val_float(rt_num_truediv(a, b));
    if ((a.tag == RT_T_COMPLEX || b.tag == RT_T_COMPLEX) && (a.tag == RT_T_COMPLEX || IS_NUM(a)) && (b.tag == RT_T_COMPLEX || IS_NUM(b)))
        return rt_complex_ops->truediv(a, b);
    OBJ_BINOP(RT_WK_TRUEDIV, RT_WK_RTRUEDIV);
    unsupported_op("/", a, b);
}

rt_val rt_val_floordiv(rt_val a, rt_val b)
{
    if (IS_NUM(a) && IS_NUM(b)) return rt_num_floordiv(a, b);
    OBJ_BINOP(RT_WK_FLOORDIV, RT_WK_RFLOORDIV);
    unsupported_op("//", a, b);
}

rt_val rt_val_mod(rt_val a, rt_val b)
{
    if (IS_NUM(a) && IS_NUM(b)) return rt_num_mod(a, b);
    if (a.tag == RT_T_STR) return rt_val_str(rt_str_format(*a.v.s, b));
    if (RT_BYTES_P(a)) return rt_bytes_ops->format(a, b);
    OBJ_BINOP(RT_WK_MOD, RT_WK_RMOD);
    unsupported_op("%", a, b);
}

rt_val rt_val_pow(rt_val a, rt_val b)
{
    if (IS_NUM(a) && IS_NUM(b)) {
        bool intpath = !(a.tag == RT_T_FLOAT || b.tag == RT_T_FLOAT) && (b.tag == RT_T_BIG ? !b.v.bg->neg : b.v.i >= 0);
        if (!intpath) {
            double x = rt_num_to_float(a), y = rt_num_to_float(b);
            if (x < 0 && isfinite(x) && isfinite(y) && y != floor(y)) {
                if (rt_complex_ops) return rt_complex_ops->pow(a, b);
                if (isinf(pow(fabs(x), y))) rt_fail("OverflowError", "complex exponentiation");
                rt_fail("NotImplementedError", "a complex result of ** is not supported");
            }
        }
        return rt_num_pow(a, b);
    }
    if ((a.tag == RT_T_COMPLEX || b.tag == RT_T_COMPLEX) && (a.tag == RT_T_COMPLEX || IS_NUM(a)) && (b.tag == RT_T_COMPLEX || IS_NUM(b)))
        return rt_complex_ops->pow(a, b);
    OBJ_BINOP(RT_WK_POW, RT_WK_RPOW);
    unsupported_op("** or pow()", a, b);
}

rt_val rt_val_shl(rt_val a, rt_val b)
{
    if (IS_INTLIKE(a) && IS_INTLIKE(b)) return rt_num_shl(a, b);
    OBJ_BINOP(RT_WK_LSHIFT, RT_WK_RLSHIFT);
    unsupported_op("<<", a, b);
}

rt_val rt_val_shr(rt_val a, rt_val b)
{
    if (IS_INTLIKE(a) && IS_INTLIKE(b)) return rt_num_shr(a, b);
    OBJ_BINOP(RT_WK_RSHIFT, RT_WK_RRSHIFT);
    unsupported_op(">>", a, b);
}

rt_val rt_val_and(rt_val a, rt_val b)
{
    if (IS_INTLIKE(a) && IS_INTLIKE(b)) return rt_num_and(a, b);
    if (a.tag == RT_T_SET && b.tag == RT_T_SET) return rt_set_ops->binop('&', a, b);
    OBJ_BINOP(RT_WK_AND, RT_WK_RAND);
    VIEW_BINOP('&', true);
    unsupported_op("&", a, b);
}
/* a @ b: only instances answer (__matmul__, then the right operand's __rmatmul__); every other operand type is a TypeError, as in CPython. */
rt_val rt_val_matmul(rt_val a, rt_val b)
{
    OBJ_BINOP(RT_WK_MATMUL, RT_WK_RMATMUL);
    unsupported_op("@", a, b);
}

/* a @= b: the instance's __imatmul__ first (PyNumber_InPlaceMatrixMultiply), then the plain operator; the error text says @= */
rt_val rt_val_imatmul(rt_val a, rt_val b)
{
    if (a.tag == RT_T_OBJ) {
        rt_val r;
        if (rt_obj_special_nm(a, rt_wk(RT_WK_IMATMUL), &b, 1, &r) && !rt_is_not_impl_obj(r)) return r;
    }
    OBJ_BINOP(RT_WK_MATMUL, RT_WK_RMATMUL);
    unsupported_op("@=", a, b);
}

rt_val rt_val_xor(rt_val a, rt_val b)
{
    if (IS_INTLIKE(a) && IS_INTLIKE(b)) return rt_num_xor(a, b);
    if (a.tag == RT_T_SET && b.tag == RT_T_SET) return rt_set_ops->binop('^', a, b);
    OBJ_BINOP(RT_WK_XOR, RT_WK_RXOR);
    VIEW_BINOP('^', true);
    unsupported_op("^", a, b);
}

rt_val rt_val_or(rt_val a, rt_val b)
{
    if (IS_INTLIKE(a) && IS_INTLIKE(b)) return rt_num_or(a, b);
    if (a.tag == RT_T_SET && b.tag == RT_T_SET) return rt_set_ops->binop('|', a, b);
    if (a.tag == RT_T_DICT && b.tag == RT_T_DICT) {                 /* dict | dict */
        rt_dict *r = rt_dict_new_cap(a.v.d->len + b.v.d->len);
        for (int pass = 0; pass < 2; pass++) {
            const rt_dict *src = pass == 0 ? a.v.d : b.v.d;
            for (int64_t i = 0; i < src->nent; i++) if (src->ent[i].key.tag != RT_T_DUMMY) rt_dict_set(r, src->ent[i].key, src->ent[i].value);
        }
        return rt_val_dict(r);
    }
    VIEW_BINOP('|', a.tag != RT_T_OBJ);
    if (rt_typing_ops && ((a.tag == RT_T_CLASS || a.tag == RT_T_NONE || (a.tag == RT_T_OBJ && (a.v.o->cls == &rt_type_union || rt_class_is_subclass(a.v.o->cls, &rt_type_generic_alias)))) &&
                          (b.tag == RT_T_CLASS || b.tag == RT_T_NONE || (b.tag == RT_T_OBJ && (b.v.o->cls == &rt_type_union || rt_class_is_subclass(b.v.o->cls, &rt_type_generic_alias)))) &&
                          !(a.tag == RT_T_NONE && b.tag == RT_T_NONE))) {
        rt_val u = rt_typing_ops->union_make(a, b);
        if (!is_not_impl(u)) return u;
    }
    if ((a.tag == RT_T_CLASS || a.tag == RT_T_NONE || (a.tag == RT_T_OBJ && a.v.o->cls == &rt_type_union)) &&
        (b.tag == RT_T_CLASS || b.tag == RT_T_NONE || (b.tag == RT_T_OBJ && b.v.o->cls == &rt_type_union)) &&
        !(a.tag == RT_T_NONE && b.tag == RT_T_NONE)) {
        rt_obj *u = rt_obj_new(&rt_type_union, sizeof(rt_obj));
        rt_val av = a.tag == RT_T_NONE ? rt_val_class(&rt_type_NoneType) : a;
        rt_val bv = b.tag == RT_T_NONE ? rt_val_class(&rt_type_NoneType) : b;
        rt_val items[2] = { av, bv };
        rt_val_setattr(rt_val_obj(u), rt_name_c("__args__"), rt_val_tuple(rt_tuple_from(2, items)));
        return rt_val_obj(u);
    }
    OBJ_BINOP(RT_WK_OR, RT_WK_ROR);
    VIEW_BINOP('|', true);
    unsupported_op("|", a, b);
}

static _Noreturn void bad_unary(const char *op, rt_val a)
{
    rt_fail_fmt("TypeError", "bad operand type for unary %s: '%s'", op, tag_name(a));
}

rt_val rt_val_neg(rt_val a) { if (IS_NUM(a)) return rt_num_neg(a); if (a.tag == RT_T_COMPLEX) return rt_complex_ops->neg(a.v.cx); OBJ_UNARY(RT_WK_NEG); bad_unary("-", a); }
rt_val rt_val_pos(rt_val a) { if (a.tag == RT_T_BOOL) return rt_val_int(a.v.i); if (IS_NUM(a)) return a; if (a.tag == RT_T_COMPLEX) return rt_complex_ops->pos(a.v.cx); OBJ_UNARY(RT_WK_POS); bad_unary("+", a); }
rt_val rt_val_invert(rt_val a) { if (IS_INTLIKE(a)) return a.tag == RT_T_BIG ? rt_big_invert(a) : rt_val_int(~a.v.i); OBJ_UNARY(RT_WK_INVERT); bad_unary("~", a); }

rt_val rt_val_abs(rt_val a)
{
    if (IS_NUM(a)) return rt_num_abs(a);
    if (a.tag == RT_T_COMPLEX) return rt_complex_ops->abs_val(a.v.cx);
    OBJ_UNARY(RT_WK_ABS);
    rt_fail_fmt("TypeError", "bad operand type for abs(): '%s'", tag_name(a));
}

/* ---------- len, subscripts, slices, containment ---------- */

rt_int rt_val_len(rt_val a)
{
    switch (a.tag) {
    case RT_T_STR: return str_ncp(*a.v.s);
    case RT_T_LIST: return a.v.l->len;
    case RT_T_TUPLE: return a.v.t->len;
    case RT_T_DICT: return a.v.d->len;
    case RT_T_VIEW: return a.v.w->d->len;
    case RT_T_SET: return a.v.st->used;
    case RT_T_RANGE:
        if (a.v.r->len > (uint64_t)INT64_MAX) rt_fail("OverflowError", "Python int too large to convert to C ssize_t");
        return (rt_int)a.v.r->len;
    case RT_T_BYTES: case RT_T_BYTEARRAY: case RT_T_MEMVIEW: return a.v.by->len;
    case RT_T_OBJ: return rt_obj_len(a);
    case RT_T_CLASS: return rt_obj_len(a);
    default: rt_fail_fmt("TypeError", "object of type '%s' has no len()", tag_name(a));
    }
}

/* the index `i` that is not an int: an instance of an int subclass indexes as its value, anything else is the TypeError */
static rt_val index_coerce(const char *what, rt_val i)
{
    if (i.tag == RT_T_OBJ && rt_cls_ops && rt_cls_ops->pl_unwrap_tag(&i, RT_T_INT)) return i;
    index_type_error(what, i);
}

static _Noreturn void index_type_error(const char *what, rt_val i)
{
    if (strcmp(what, "str") == 0) rt_fail_fmt("TypeError", "string indices must be integers, not '%s'", tag_name(i));
    rt_fail_fmt("TypeError", "%s indices must be integers or slices, not %s", what, tag_name(i));
}

rt_val rt_val_getitem(rt_val x, rt_val i)
{
    if (x.tag == RT_T_DICT) return rt_dict_get(x.v.d, i);
    if (i.tag == RT_T_INT) {
        int64_t k = i.v.i;
        if (x.tag == RT_T_TUPLE) {
            const rt_tuple *t = x.v.t;
            if ((uint64_t)k < (uint64_t)t->len) return t->items[k];
            if (k < 0 && (uint64_t)(k + t->len) < (uint64_t)t->len) return t->items[k + t->len];
            rt_fail("IndexError", "tuple index out of range");
        }
        if (x.tag == RT_T_LIST) {
            const rt_list *l = x.v.l;
            if (k < 0) k += l->len;
            if ((uint64_t)k < (uint64_t)l->len) return rt_list_item(l, k);
            rt_fail("IndexError", "list index out of range");
        }
    }
    rt_val sa, sb, sc;
    if (i.tag == RT_T_OBJ && x.tag != RT_T_DICT && x.tag != RT_T_OBJ && x.tag != RT_T_CLASS && rt_slice_unpack(i, &sa, &sb, &sc))
        return rt_val_slice(x, sa, sb, sc);
    switch (x.tag) {
    case RT_T_LIST: if (!IS_INTLIKE(i)) i = index_coerce("list", i); return rt_list_get(x.v.l, vidx(i));
    case RT_T_TUPLE: if (!IS_INTLIKE(i)) i = index_coerce("tuple", i); return rt_tuple_get(x.v.t, vidx(i));
    case RT_T_STR: if (!IS_INTLIKE(i)) i = index_coerce("str", i); return rt_val_str(rt_str_index(*x.v.s, vidx(i)));
    case RT_T_DICT: return rt_dict_get(x.v.d, i);
    case RT_T_RANGE: {
        if (!IS_INTLIKE(i)) i = index_coerce("range", i);
        if (x.v.r->big || i.tag == RT_T_BIG) return range_item_pint(x.v.r, i);
        int64_t k = vidx(i);
        if (!index_ok(&k, (int64_t)x.v.r->len)) rt_fail("IndexError", "range object index out of range");
        return rt_val_int(rt_range_at(x.v.r->start, x.v.r->step, (uint64_t)k));
    }
    case RT_T_OBJ: return rt_obj_getitem(x, i);
    case RT_T_CLASS: {
        rt_val r;
        if (obj_dunder_nm(x, rt_wk(RT_WK_GETITEM), &i, 1, &r)) return r;
        return rt_class_getitem(x, i);
    }
    case RT_T_BYTES: case RT_T_BYTEARRAY: case RT_T_MEMVIEW: return rt_bytes_ops->getitem(x, i);
    default: rt_fail_fmt("TypeError", "'%s' object is not subscriptable", tag_name(x));
    }
}

void rt_val_setitem(rt_val x, rt_val i, rt_val v)
{
    rt_val sa, sb, sc;
    if (i.tag == RT_T_OBJ && x.tag != RT_T_DICT && x.tag != RT_T_OBJ && rt_slice_unpack(i, &sa, &sb, &sc)) {
        rt_val_setslice(x, sa, sb, sc, v);
        return;
    }
    switch (x.tag) {
    case RT_T_LIST: if (!IS_INTLIKE(i)) i = index_coerce("list", i); rt_list_set(x.v.l, vidx(i), v); return;
    case RT_T_DICT: rt_dict_set(x.v.d, i, v); return;
    case RT_T_OBJ: rt_obj_setitem(x, i, v); return;
    case RT_T_BYTES: case RT_T_BYTEARRAY: case RT_T_MEMVIEW: rt_bytes_ops->setitem(x, i, v); return;
    default: rt_fail_fmt("TypeError", "'%s' object does not support item assignment", tag_name(x));
    }
}

void rt_val_delitem(rt_val x, rt_val i)
{
    rt_val sa, sb, sc;
    if (i.tag == RT_T_OBJ && x.tag != RT_T_DICT && x.tag != RT_T_OBJ && rt_slice_unpack(i, &sa, &sb, &sc)) {
        rt_val_delslice(x, sa, sb, sc);
        return;
    }
    switch (x.tag) {
    case RT_T_LIST: if (!IS_INTLIKE(i)) i = index_coerce("list", i); rt_list_delete(x.v.l, vidx(i)); return;
    case RT_T_DICT: rt_dict_delete(x.v.d, i); return;
    case RT_T_OBJ: rt_obj_delitem(x, i); return;
    case RT_T_BYTES: case RT_T_BYTEARRAY: case RT_T_MEMVIEW: rt_bytes_ops->delitem(x, i); return;
    case RT_T_STR: case RT_T_TUPLE: case RT_T_SET: case RT_T_RANGE:   /* CPython words it by whether the key is an index */
        if (IS_INTLIKE(i)) rt_fail_fmt("TypeError", "'%s' object doesn't support item deletion", tag_name(x));
        rt_fail_fmt("TypeError", "'%s' object does not support item deletion", tag_name(x));
    default: rt_fail_fmt("TypeError", "'%s' object does not support item deletion", tag_name(x));
    }
}

void slice_bound(rt_val v, bool *has, int64_t *out, bool is_range)
{
    if (v.tag == RT_T_NONE) { *has = false; *out = 0; return; }
    if (!IS_INTLIKE(v)) rt_fail("TypeError", is_range ? "slice indices must be integers or None or have an __index__ method" : "slice indices must be integers or have an __index__ method");
    *has = true;
    *out = v.tag == RT_T_BIG ? (v.v.bg->neg ? -INT64_MAX : INT64_MAX) : v.v.i;      /* a big bound clamps, like CPython's PY_SSIZE_T limits */
}

rt_val rt_val_slice(rt_val x, rt_val a, rt_val b, rt_val c)
{
    if (x.tag == RT_T_DICT) {
        rt_str ra = rt_val_repr(a), rb = rt_val_repr(b), rc = rt_val_repr(c);
        size_t mark = g_sb.len;
        sb_puts("slice(");
        sb_put(ra.p, (size_t)ra.len);
        sb_puts(", ");
        sb_put(rb.p, (size_t)rb.len);
        sb_puts(", ");
        sb_put(rc.p, (size_t)rc.len);
        sb_putc(')');
        rt_fail_str("KeyError", sb_take(mark));
    }
    if (x.tag == RT_T_OBJ) {
        if (!(rt_cls_ops && rt_cls_ops->pl_slice_payload(&x))) {
            rt_val sl = rt_slice_new(a, b, c), r;
            if (obj_dunder_nm(x, rt_wk(RT_WK_GETITEM), &sl, 1, &r)) return r;
        }
    }
    if (x.tag != RT_T_LIST && x.tag != RT_T_TUPLE && x.tag != RT_T_STR && x.tag != RT_T_RANGE && !RT_BYTESLIKE_P(x)) {
        rt_fail_fmt("TypeError", "'%s' object is not subscriptable", tag_name(x));
    }
    bool ha, hb, hc;
    int64_t ia, ib, ic;
    bool isr = x.tag == RT_T_RANGE;
    if (isr && (x.v.r->big || a.tag == RT_T_BIG || b.tag == RT_T_BIG || c.tag == RT_T_BIG)) return range_slice_pint(x.v.r, a, b, c);
    slice_bound(c, &hc, &ic, isr);                     /* CPython unpacks the step first (and rejects 0), then start, then stop */
    if (hc && ic == 0) rt_fail("ValueError", "slice step cannot be zero");
    slice_bound(a, &ha, &ia, isr);
    slice_bound(b, &hb, &ib, isr);
    if (x.tag == RT_T_RANGE) {
        const rt_range *r = x.v.r;
        int64_t st, sp, so;
        slice_adjust3((int64_t)r->len, ha, ia, hb, ib, hc, ic, &st, &sp, &so);
        (void)sp;
        rt_wide ns = rt_wide_mul_i64(st, r->step), ne = rt_wide_mul_i64(so, r->step), nstep = rt_wide_mul_i64(hc ? ic : 1, r->step);   /* CPython multiplies the unclamped step */
        rt_int ns64, ne64, nstep64;
        rt_wide_add_i64(&ns, r->start);
        rt_wide_add_i64(&ne, r->start);
        if (!rt_wide_to_i64(ns, &ns64) || !rt_wide_to_i64(ne, &ne64) || !rt_wide_to_i64(nstep, &nstep64)) rt_overflow();
        return rt_val_range(ns64, ne64, nstep64);
    }
    if (x.tag == RT_T_LIST) return rt_val_list(rt_list_slice(x.v.l, ha, ia, hb, ib, hc, ic));
    if (x.tag == RT_T_TUPLE) return rt_val_tuple(rt_tuple_slice(x.v.t, ha, ia, hb, ib, hc, ic));
    if (RT_BYTESLIKE_P(x)) return rt_bytes_ops->slice(x, ha, ia, hb, ib, hc, ic);
    return rt_val_str(rt_str_slice(*x.v.s, ha, ia, hb, ib, hc, ic));
}

/* ---------- slice assignment and deletion: lists only (CPython's list_ass_subscript) ---------- */

static _Noreturn void slice_change_fail(rt_val x, rt_val a, rt_val b, rt_val c, bool del)
{
    if (x.tag == RT_T_DICT) {
        if (del) (void)rt_val_slice(x, a, b, c);   /* KeyError: slice(a, b, c), as a load of a dict does */
        rt_fail("NotImplementedError", "a slice as a dict key is not supported");
    }
    if (x.tag == RT_T_OBJ) rt_fail("NotImplementedError", "slice assignment or deletion on an instance is not supported");

    if (del) rt_fail_fmt("TypeError", "'%s' object does not support item deletion", tag_name(x));
    rt_fail_fmt("TypeError", "'%s' object does not support item assignment", tag_name(x));
}

/* the step first (0 is an error), then start and stop; returns the number of selected items */
static int64_t slice_unpack_list(rt_list *l, rt_val a, rt_val b, rt_val c, int64_t *start, int64_t *stop, int64_t *step)
{
    bool ha, hb, hc;
    int64_t ia, ib, ic;
    slice_bound(c, &hc, &ic, false);
    if (hc && ic == 0) rt_fail("ValueError", "slice step cannot be zero");
    slice_bound(a, &ha, &ia, false);
    slice_bound(b, &hb, &ib, false);
    return slice_adjust3(l->len, ha, ia, hb, ib, hc, ic, start, step, stop);
}

/* a private copy of the items of v (so that `x[a:b] = x` is safe) */
static rt_list *slice_source(rt_val v)
{
    if (v.tag == RT_T_NONE || v.tag == RT_T_FLOAT || v.tag == RT_T_COMPLEX || IS_INTLIKE(v))
        rt_fail("TypeError", "must assign iterable to extended slice");   /* CPython 3.15 words it so for every slice step */
    rt_list *tmp = rt_list_new();
    rt_list_extend(tmp, v);
    return tmp;
}

void rt_val_setslice(rt_val x, rt_val a, rt_val b, rt_val c, rt_val v)
{
    if (x.tag == RT_T_OBJ) {
        rt_val args[2] = { rt_slice_new(a, b, c), v }, r;
        if (obj_dunder_nm(x, rt_wk(RT_WK_SETITEM), args, 2, &r)) return;
    }
    if (x.tag == RT_T_BYTEARRAY || x.tag == RT_T_MEMVIEW) { rt_bytes_ops->setslice(x, a, b, c, v, false); return; }
    if (x.tag != RT_T_LIST) slice_change_fail(x, a, b, c, false);
    int64_t start, stop, step;
    int64_t cnt = slice_unpack_list(x.v.l, a, b, c, &start, &stop, &step);
    bool ext = step != 1;
    rt_list *src = slice_source(v);
    if (!ext) {
        if (stop < start) stop = start;
        rt_list_splice(x.v.l, start, stop, src);
        return;
    }
    if (src->len != cnt)
        rt_fail_fmt("ValueError", "attempt to assign sequence of size %lld to extended slice of size %lld", (long long)src->len, (long long)cnt);
    for (int64_t k = 0; k < cnt; k++) rt_list_set(x.v.l, start + k * step, rt_list_item(src, k));
}

void rt_val_delslice(rt_val x, rt_val a, rt_val b, rt_val c)
{
    if (x.tag == RT_T_OBJ) {
        rt_val sl = rt_slice_new(a, b, c), r;
        if (obj_dunder_nm(x, rt_wk(RT_WK_DELITEM), &sl, 1, &r)) return;
    }
    if (x.tag == RT_T_BYTEARRAY || x.tag == RT_T_MEMVIEW) { rt_bytes_ops->setslice(x, a, b, c, rt_val_none(), true); return; }
    if (x.tag != RT_T_LIST) slice_change_fail(x, a, b, c, true);
    int64_t start, stop, step;
    int64_t cnt = slice_unpack_list(x.v.l, a, b, c, &start, &stop, &step);
    rt_list_delslice(x.v.l, start, step, cnt);
}

static rt_bool range_contains(const rt_range *r, rt_val x)
{
    if (r->big || x.tag == RT_T_OBJ) { rt_pint pos; return range_search(r, x, &pos); }
    int64_t v;
    if (x.tag == RT_T_BIG) return false;
    if (IS_INTLIKE(x)) v = x.v.i;
    else if (x.tag == RT_T_FLOAT) {
        double f = x.v.f;
        if (!(f == floor(f)) || f < -9223372036854775808.0 || f >= 9223372036854775808.0) return false;
        v = (int64_t)f;
    } else return false;
    if (r->len == 0) return false;
    bool up = r->step > 0;
    if (up ? v < r->start : v > r->start) return false;                    /* before the first item */
    uint64_t off = up ? (uint64_t)v - (uint64_t)r->start : (uint64_t)r->start - (uint64_t)v;   /* |v - start| fits 64 bits, unsigned */
    uint64_t st = up ? (uint64_t)r->step : (uint64_t)0 - (uint64_t)r->step;
    return off % st == 0 && off / st < (uint64_t)r->len;
}

static rt_bool view_contains(const rt_view *w, rt_val item)
{
    if (w->kind == RT_VIEW_KEYS) return rt_dict_has(w->d, item);
    if (w->kind == RT_VIEW_VALUES) {
        for (int64_t i = 0; i < w->d->nent; i++)
            if (w->d->ent[i].key.tag != RT_T_DUMMY && rt_val_eq(w->d->ent[i].value, item)) return true;
        return false;
    }
    if (item.tag != RT_T_TUPLE || item.v.t->len != 2) return false;
    rt_val v;
    return rt_dict_lookup(w->d, item.v.t->items[0], &v) && rt_val_eq(v, item.v.t->items[1]);
}

rt_bool rt_val_contains(rt_val c, rt_val item)
{
    switch (c.tag) {
    case RT_T_LIST: return rt_list_contains(c.v.l, item);
    case RT_T_TUPLE: return rt_tuple_contains(c.v.t, item);
    case RT_T_DICT: return rt_dict_has(c.v.d, item);
    case RT_T_VIEW: return view_contains(c.v.w, item);
    case RT_T_OBJ: return rt_obj_contains(c, item);
    case RT_T_CLASS: return rt_obj_contains(c, item);
    case RT_T_BYTES: case RT_T_BYTEARRAY: case RT_T_MEMVIEW: return rt_bytes_ops->contains(c, item);
    case RT_T_SET: return rt_set_ops->has(c.v.st, item);
    case RT_T_RANGE: return range_contains(c.v.r, item);
    case RT_T_STR:
        if (item.tag != RT_T_STR) rt_fail_fmt("TypeError", "'in <string>' requires string as left operand, not %s", tag_name(item));
        return rt_str_in(*item.v.s, *c.v.s);
    default: rt_fail_fmt("TypeError", "argument of type '%s' is not a container or iterable", tag_name(c));
    }
}

/* ---------- repr / str / print ---------- */

static const void *repr_stack[RT_NEST_LIMIT + 16];
int repr_n;
static bool repr_rooted;

static void repr_gc_mark(void)
{
    if (repr_n > 0) rt_gc_scan_range(repr_stack, (size_t)repr_n * sizeof repr_stack[0]);
}

static bool repr_enter(const void *p)
{
    if (!repr_rooted) { repr_rooted = true; rt_gc_add_root_hook(repr_gc_mark); }
    for (int i = 0; i < repr_n; i++) if (repr_stack[i] == p) return false;
    repr_stack[repr_n++] = p;
    return true;
}

static void repr_val(rt_val v);
/* rt_enter() of a container walk of repr: running out of stack there reports CPython's text. */
static void repr_nest(void)
{
    rt_stack_what = " while getting the repr of an object";
    rt_enter();
    rt_stack_what = NULL;
}

static void repr_items(const rt_val *items, int64_t n)
{
    for (int64_t i = 0; i < n; i++) { if (i) sb_puts(", "); repr_val(items[i]); }
}

static void repr_val(rt_val v)
{
    char tmp[64];
    switch (v.tag) {
    case RT_T_INT: { char b[24]; sb_put(b, fmt_int(v.v.i, b)); return; }
    case RT_T_BIG: { rt_str s = rt_big_to_str(v); sb_put(s.p, (size_t)s.len); return; }
    case RT_T_FLOAT: sb_put(tmp, fmt_float(v.v.f, tmp)); return;
    case RT_T_BOOL: sb_puts(v.v.i ? "True" : "False"); return;
    case RT_T_NONE: sb_puts("None"); return;
    case RT_T_STR: sb_repr_str(*v.v.s); return;
    case RT_T_LIST:
        if (!repr_enter(v.v.l)) { sb_puts("[...]"); return; }
        repr_nest();
        sb_putc('[');
        if (v.v.l->kind == RT_LIST_INT) {
            for (int64_t i = 0; i < v.v.l->len; i++) {
                if (i) sb_puts(", ");
                char b[24];
                sb_put(b, fmt_int(v.v.l->u.i[i], b));
            }
        } else if (v.v.l->kind == RT_LIST_VAL) {
            repr_items(v.v.l->u.v, v.v.l->len);
        }
        sb_putc(']');
        rt_leave();
        repr_n--;
        return;
    case RT_T_TUPLE:
        if (!repr_enter(v.v.t)) { sb_puts("(...)"); return; }
        repr_nest();
        sb_putc('(');
        repr_items(v.v.t->items, v.v.t->len);
        if (v.v.t->len == 1) sb_putc(',');
        sb_putc(')');
        rt_leave();
        repr_n--;
        return;
    case RT_T_DICT:
        if (!repr_enter(v.v.d)) { sb_puts("{...}"); return; }
        repr_nest();
        if (v.v.d->proxy) sb_puts("mappingproxy(");
        sb_putc('{');
        for (int64_t i = 0, k = 0; i < v.v.d->nent; i++) {
            const rt_dict_entry *e = &v.v.d->ent[i];
            if (e->key.tag == RT_T_DUMMY) continue;
            if (k++) sb_puts(", ");
            repr_val(e->key);
            sb_puts(": ");
            repr_val(e->value);
        }
        sb_putc('}');
        if (v.v.d->proxy) sb_putc(')');
        rt_leave();
        repr_n--;
        return;
    case RT_T_VIEW: {
        const rt_view *w = v.v.w;
        sb_puts(tag_name(v));
        sb_puts("([");
        for (int64_t i = 0, k = 0; i < w->d->nent; i++) {
            const rt_dict_entry *e = &w->d->ent[i];
            if (e->key.tag == RT_T_DUMMY) continue;
            if (k++) sb_puts(", ");
            if (w->kind == RT_VIEW_KEYS) repr_val(e->key);
            else if (w->kind == RT_VIEW_VALUES) repr_val(e->value);
            else { sb_putc('('); repr_val(e->key); sb_puts(", "); repr_val(e->value); sb_putc(')'); }
        }
        sb_puts("])");
        return;
    }
    case RT_T_RANGE: {
        const rt_range *r = v.v.r;
        if (r->big) {                                           /* a bound beyond int64: ints of any size */
            rt_pint st, sp, stp;
            range_bounds(r, &st, &sp, &stp);
            rt_str s0 = rt_pint_to_str(st);
            sb_puts("range(");
            sb_put(s0.p, (size_t)s0.len);
            sb_puts(", ");
            rt_str s1 = rt_pint_to_str(sp);
            sb_put(s1.p, (size_t)s1.len);
            if (rt_ine(stp, rt_pi(1))) {
                rt_str s2 = rt_pint_to_str(stp);
                sb_puts(", ");
                sb_put(s2.p, (size_t)s2.len);
            }
            sb_putc(')');
            return;
        }
        char b[24];
        sb_puts("range(");
        sb_put(b, fmt_int(r->start, b));
        sb_puts(", ");
        sb_put(b, fmt_int(r->stop, b));
        if (r->step != 1) { sb_puts(", "); sb_put(b, fmt_int(r->step, b)); }
        sb_putc(')');
        return;
    }
    case RT_T_OBJ: {
        rt_val r;
        if (rt_is_ellipsis(v)) {
            sb_puts("Ellipsis");
            return;
        }
        if (v.v.o == rt_not_implemented().v.o) {
            sb_puts("NotImplemented");
            return;
        }
        if (obj_dunder_nm(v, rt_wk(RT_WK_REPR), NULL, 0, &r)) {
            if (r.tag != RT_T_STR) rt_fail_fmt("TypeError", "__repr__ returned non-string (type %s)", tag_name(r));
            sb_put(r.v.s->p, (size_t)r.v.s->len);
            return;
        }
        snprintf(tmp, sizeof tmp, "%p", (void *)v.v.o);
        sb_puts("<__main__.");
        sb_puts(tag_name(v));
        sb_puts(" object at ");
        sb_puts(tmp);
        sb_putc('>');
        return;
    }
    case RT_T_CLASS: {
        rt_val r;
        if (obj_dunder_nm(v, rt_wk(RT_WK_REPR), NULL, 0, &r)) {
            if (r.tag != RT_T_STR) rt_fail_fmt("TypeError", "__repr__ returned non-string (type %s)", tag_name(r));
            sb_put(r.v.s->p, (size_t)r.v.s->len);
            return;
        }
        {
            extern int rt_class_is_builtin(rt_class *c);
            const ntab_ent *me = ntab_find((const ntab *)v.v.c->extra, rt_wk(RT_WK_MODULE));
            if (me && me->v.tag == RT_T_STR) {
                sb_puts("<class '");
                if (!(me->v.v.s->len == 8 && memcmp(me->v.v.s->p, "builtins", 8) == 0)) {
                    sb_put(me->v.v.s->p, (size_t)me->v.v.s->len);
                    sb_putc('.');
                }
            } else {
                sb_puts(rt_class_is_builtin(v.v.c) ? "<class '" : "<class '__main__.");
            }
        }
        sb_puts(v.v.c->qual ? v.v.c->qual : v.v.c->name);
        sb_puts("'>");
        return;
    }
    case RT_T_FUNC:
        snprintf(tmp, sizeof tmp, "%p", (void *)v.v.fn);
        sb_puts("<function ");
        sb_puts(v.v.fn->name ? v.v.fn->name : "?");
        sb_puts(" at ");
        sb_puts(tmp);
        sb_putc('>');
        return;
    case RT_T_BYTES: case RT_T_BYTEARRAY: case RT_T_MEMVIEW: rt_bytes_ops->repr_sb(v); return;
    case RT_T_COMPLEX: rt_complex_ops->repr_sb(v.v.cx); return;
    default: sb_puts("<?>"); return;
    case RT_T_SET: {
        const rt_set *so = v.v.st;
        if (so->used == 0) { sb_puts(so->frozen ? "frozenset()" : "set()"); return; }
        if (!repr_enter(so)) { sb_puts(so->frozen ? "frozenset(...)" : "set(...)"); return; }
        rt_enter();
        if (so->frozen) sb_puts("frozenset(");
        sb_putc('{');
        for (int64_t i = 0, k = 0; i <= so->mask; i++) {
            const rt_set_entry *e = &so->table[i];
            if (e->key.tag == RT_SET_NULL || e->key.tag == RT_T_DUMMY) continue;
            if (k++) sb_puts(", ");
            repr_val(e->key);
        }
        sb_putc('}');
        if (so->frozen) sb_putc(')');
        rt_leave();
        repr_n--;
        return;
    }
    case RT_T_BOUND:
        if (v.v.m->fn.tag == RT_T_FUNC && v.v.m->fn.v.fn->nparams < 0 && v.v.m->self.tag != RT_T_OBJ) {   /* a builtin method */
            char where[48];
            snprintf(where, sizeof where, " object at 0x%llx>", (unsigned long long)val_ident(v.v.m->self));
            sb_puts("<built-in method ");
            sb_puts(v.v.m->fn.v.fn->name ? v.v.m->fn.v.fn->name : "?");
            sb_puts(" of ");
            sb_puts(tag_name(v.v.m->self));
            sb_puts(where);
            return;
        }
        sb_puts("<bound method ");
        sb_puts(v.v.m->fn.tag == RT_T_FUNC && v.v.m->fn.v.fn->name ? v.v.m->fn.v.fn->name : "?");
        sb_puts(" of ");
        repr_val(v.v.m->self);
        sb_putc('>');
        return;
    }
}

rt_str rt_val_repr(rt_val a)
{
    size_t mark = g_sb.len;
    repr_n = 0;
    repr_val(a);
    return sb_take(mark);
}

rt_str rt_val_to_str(rt_val a)
{
    switch (a.tag) {
    case RT_T_STR: return *a.v.s;
    case RT_T_INT: return rt_int_to_str(a.v.i);
    case RT_T_BIG: return rt_big_to_str(a);
    case RT_T_FLOAT: return rt_float_to_str(a.v.f);
    case RT_T_BOOL: return rt_bool_to_str(a.v.i != 0);
    case RT_T_NONE: return RT_STR("None");
    case RT_T_OBJ: case RT_T_CLASS: {
        rt_val r;
        if (obj_dunder_nm(a, rt_wk(RT_WK_STR), NULL, 0, &r)) {
            if (r.tag != RT_T_STR) rt_fail_fmt("TypeError", "__str__ returned non-string (type %s)", tag_name(r));
            return *r.v.s;
        }
        return rt_val_repr(a);
    }
    case RT_T_DICT:
        if (a.v.d->proxy) {
            a.v.d->proxy = false; /* str() of a mappingproxy is the repr of the mapping, without the wrapper */
            rt_str r = rt_val_repr(a);
            a.v.d->proxy = true;
            return r;
        }
        return rt_val_repr(a);
    default: return rt_val_repr(a);
    }
}

void rt_write_val(rt_val a)
{
    switch (a.tag) {
    case RT_T_STR: rt_write(*a.v.s); return;
    case RT_T_INT: rt_write_int(a.v.i); return;
    case RT_T_BIG: rt_write(rt_big_to_str(a)); return;
    case RT_T_FLOAT: rt_write_float(a.v.f); return;
    case RT_T_BOOL: rt_write_bool(a.v.i != 0); return;
    case RT_T_NONE: rt_write(RT_STR("None")); return;
    case RT_T_OBJ: case RT_T_CLASS: rt_write(rt_val_to_str(a)); return;
    case RT_T_DICT:
        if (a.v.d->proxy) { rt_write(rt_val_to_str(a)); return; }
        /* fall through */
    default: {
        size_t mark = g_sb.len;
        repr_n = 0;
        repr_val(a);
        out_bytes(g_sb.p + mark, g_sb.len - mark);
        g_sb.len = mark;
    }
    }
}

/* ---------- builtins over iterables ---------- */

static rt_val to_list_impl(rt_val x, bool length_hint)           /* length_hint: list() asks the length of its argument first (a range of more than 2**63 - 1 items: OverflowError); tuple() does not */
{
    if (length_hint) list_hint_check(x);
    if (x.tag == RT_T_LIST) return rt_val_list(rt_list_copy(x.v.l));
    if (x.tag == RT_T_RANGE && !x.v.r->big) {
        uint64_t n = x.v.r->len;
        if (n > (uint64_t)RT_MAX_ELEMS) rt_fail("MemoryError", "");
        rt_list *l = rt_list_new_int_cap((int64_t)n);
        for (uint64_t k = 0; k < n; k++) l->u.i[k] = rt_range_at(x.v.r->start, x.v.r->step, k);
        l->len = (int64_t)n;
        return rt_val_list(l);
    }
    rt_list *l = rt_list_new();
    if (x.tag == RT_T_TUPLE) { rt_list_extend(l, x); return rt_val_list(l); }
    rt_iter it = rt_val_iter(x);
    rt_val v;
    while (rt_iter_next(&it, &v)) rt_list_append(l, v);
    return rt_val_list(l);
}

rt_val rt_val_to_list(rt_val x) { return to_list_impl(x, true); }

rt_val rt_val_to_tuple(rt_val x)
{
    if (x.tag == RT_T_TUPLE) return x;
    rt_val l = to_list_impl(x, false);
    return rt_val_tuple(rt_tuple_from_list(l.v.l));
}

rt_val rt_val_sum(rt_val iterable)
{
    if (iterable.tag == RT_T_LIST && iterable.v.l->kind == RT_LIST_INT) {
        const rt_int *p = iterable.v.l->u.i;
        int64_t n = iterable.v.l->len;
        rt_wide acc = { 0, 0 };
        for (int64_t k = 0; k < n; k++) rt_wide_add_i64(&acc, p[k]);
        rt_int out;
        return rt_wide_to_i64(acc, &out) ? rt_val_int(out) : rt_big_from_wide(acc);
    }
    rt_iter it = rt_val_iter(iterable);
    rt_sum_acc a;
    rt_val x;
    rt_sum_init(&a);
    while (rt_iter_next(&it, &x)) rt_sum_step(&a, x);
    return rt_sum_done(&a);
}

/* sum() one item at a time (see rt.h): CPython's phases. Ints add up exactly; the first float starts a Neumaier compensated float sum;
 * any other value, or a float-phase item that is neither float nor int, leaves for ordinary adds. */
void rt_sum_init(rt_sum_acc *a)
{
    a->isum.lo = 0;
    a->isum.hi = 0;
    a->hi = 0.0;
    a->lo = 0.0;
    a->res = rt_val_none();
    a->phase = 0;
}

void rt_sum_init_start(rt_sum_acc *a, rt_val start)
{
    if (start.tag == RT_T_STR) rt_fail("TypeError", "sum() can't sum strings [use ''.join(seq) instead]");
    if (start.tag == RT_T_BYTES) rt_fail("TypeError", "sum() can't sum bytes [use b''.join(seq) instead]");
    if (start.tag == RT_T_BYTEARRAY) rt_fail("TypeError", "sum() can't sum bytearray [use b''.join(seq) instead]");
    rt_sum_init(a);
    if (start.tag == RT_T_INT || start.tag == RT_T_BOOL) {
        rt_wide_add_i64(&a->isum, start.v.i);
    } else if (start.tag == RT_T_FLOAT) {
        a->hi = start.v.f;
        a->lo = 0.0;
        a->phase = 1;
    } else {
        a->res = start;
        a->phase = 2;
    }
}

rt_val rt_val_sum_start(rt_val iterable, rt_val start)
{
    rt_sum_acc a;
    rt_sum_init_start(&a, start);
    rt_iter it = rt_val_iter(iterable);
    rt_val x;
    while (rt_iter_next(&it, &x)) rt_sum_step(&a, x);
    return rt_sum_done(&a);
}

static rt_val sum_float_value(const rt_sum_acc *a)
{
    return rt_val_float((a->lo != 0.0 && isfinite(a->lo)) ? a->hi + a->lo : a->hi);
}

void rt_sum_slow(rt_sum_acc *a, rt_val x)
{
    switch (a->phase) {
    case 0: {
        if (x.tag == RT_T_BIG) {                                        /* a big item: the ints so far are the left operand of generic adds, as in CPython */
            a->res = rt_val_add(rt_big_from_wide(a->isum), x);
            a->phase = 2;
            return;
        }
        if (IS_INTLIKE(x)) { rt_wide_add_i64(&a->isum, x.v.i); return; }
        if (x.tag == RT_T_FLOAT) {
            a->hi = rt_wide_to_double(a->isum) + x.v.f;                 /* int + first float: a plain, uncompensated addition (CPython) */
            a->lo = 0.0;
            a->phase = 1;
            return;
        }
        /* int + something that is not a number: the ints so far are the left operand. Beyond 64 bits only an add that raises can follow
         * (an int never adds to a non-number, as CPython's big int would); an instance could answer __radd__, which needs the big int. */
        a->res = rt_val_add(rt_big_from_wide(a->isum), x);
        a->phase = 2;
        return;
    }
    case 1: {
        double v;
        if (x.tag == RT_T_FLOAT) v = x.v.f;
        else if (x.tag == RT_T_INT) v = (double)x.v.i;
        else {                                                          /* any other tag leaves the fast path: generic adds from here */
            a->res = rt_val_add(sum_float_value(a), x);
            a->phase = 2;
            return;
        }
        double t = a->hi + v;
        if (fabs(a->hi) >= fabs(v)) a->lo += (a->hi - t) + v;
        else a->lo += (v - t) + a->hi;
        a->hi = t;
        return;
    }
    default:
        a->res = rt_val_add(a->res, x);
        return;
    }
}

rt_val rt_sum_done(rt_sum_acc *a)
{
    switch (a->phase) {
    case 0:
    {
        return rt_big_from_wide(a->isum);
    }
    case 1:
        return sum_float_value(a);
    default:
        return a->res;
    }
}

static rt_val minmax_iter(rt_val iterable, bool is_max)
{
    rt_iter it = rt_val_iter(iterable);
    rt_val best, x;
    if (!rt_iter_next(&it, &best)) rt_fail("ValueError", is_max ? "max() iterable argument is empty" : "min() iterable argument is empty");
    while (rt_iter_next(&it, &x)) if (is_max ? rt_val_gt(x, best) : rt_val_lt(x, best)) best = x;
    return best;
}

rt_val rt_val_min(rt_val iterable) { return minmax_iter(iterable, false); }
rt_val rt_val_max(rt_val iterable) { return minmax_iter(iterable, true); }
rt_val rt_val_min2(rt_val a, rt_val b) { return rt_val_lt(b, a) ? b : a; }
rt_val rt_val_max2(rt_val a, rt_val b) { return rt_val_gt(b, a) ? b : a; }

rt_val rt_val_to_int(rt_val a)
{
    switch (a.tag) {
    case RT_T_INT: case RT_T_BIG: return a;
    case RT_T_BOOL: return rt_val_int(a.v.i);
    case RT_T_FLOAT: return rt_ifrom_float(a.v.f);
    case RT_T_STR:
        return rt_str_to_pint(*a.v.s);
    case RT_T_BYTES: case RT_T_BYTEARRAY: case RT_T_MEMVIEW: {
        rt_str bs = { (const char *)a.v.by->p, a.v.by->len };
        return rt_str_to_pint_base(bs, 10, 1);
    }
    case RT_T_OBJ: {
        rt_val r;
        if (obj_dunder_nm(a, rt_wk(RT_WK_INT), NULL, 0, &r)) {
            if (r.tag == RT_T_INT || r.tag == RT_T_BIG) return r;
            if (r.tag == RT_T_BOOL) return rt_val_int(r.v.i);
            if (r.tag == RT_T_OBJ && rt_cls_ops && rt_cls_ops->pl_unwrap_tag(&r, RT_T_INT)) return r;
            rt_fail_fmt("TypeError", "__int__ returned non-int (type %s)", tag_name(r));
        }
        if (obj_dunder_nm(a, rt_wk(RT_WK_INDEX), NULL, 0, &r)) {
            if (r.tag == RT_T_INT || r.tag == RT_T_BIG) return r;
            if (r.tag == RT_T_BOOL) return rt_val_int(r.v.i);
            rt_fail_fmt("TypeError", "__index__ returned non-int (type %s)", tag_name(r));
        }
        if (rt_cls_ops && rt_cls_ops->pl_unwrap_tag(&a, RT_T_STR)) return rt_str_to_pint(*a.v.s);
        rt_fail_fmt("TypeError", "int() argument must be a string, a bytes-like object or a real number, not '%s'", tag_name(a));
    }
    default: rt_fail_fmt("TypeError", "int() argument must be a string, a bytes-like object or a real number, not '%s'", tag_name(a));
    }
}

rt_val rt_val_to_float(rt_val a)
{
    switch (a.tag) {
    case RT_T_FLOAT: return a;
    case RT_T_INT: case RT_T_BOOL: return rt_val_float((rt_float)a.v.i);
    case RT_T_BIG: return rt_val_float(rt_big_to_double(a));
    case RT_T_STR:
        return rt_val_float(rt_str_to_float(*a.v.s));
    case RT_T_OBJ: {
        rt_val r;
        if (obj_dunder_nm(a, rt_wk(RT_WK_FLOAT), NULL, 0, &r)) {
            if (r.tag == RT_T_FLOAT) return r;
            if (r.tag == RT_T_OBJ && rt_cls_ops && rt_cls_ops->pl_unwrap_tag(&r, RT_T_FLOAT)) return r;
            rt_fail_fmt("TypeError", "__float__ returned non-float (type %s)", tag_name(r));
        }
        if (obj_dunder_nm(a, rt_wk(RT_WK_INDEX), NULL, 0, &r)) {
            if (r.tag == RT_T_INT || r.tag == RT_T_BOOL) return rt_val_float((rt_float)r.v.i);
            if (r.tag == RT_T_BIG) return rt_val_float(rt_big_to_double(r));
            rt_fail_fmt("TypeError", "__index__ returned non-int (type %s)", tag_name(r));
        }
        if (rt_cls_ops && rt_cls_ops->pl_unwrap_tag(&a, RT_T_STR)) return rt_val_float(rt_str_to_float(*a.v.s));
        rt_fail_fmt("TypeError", "float() argument must be a string or a real number, not '%s'", tag_name(a));
    }
    default: rt_fail_fmt("TypeError", "float() argument must be a string or a real number, not '%s'", tag_name(a));
    }
}

/* ---------- calls ---------- */


bool name_in(const char *name, const char *const *list)
{
    unsigned char c0 = (unsigned char)name[0];
    for (; *list; list++) {
        if ((unsigned char)(*list)[0] == c0 && strcmp(name + 1, *list + 1) == 0) return true;
    }
    return false;
}

const char *const list_methods[] = { "append", "clear", "copy", "count", "extend", "index", "insert", "pop", "remove", "reverse", "sort", NULL };
const char *const dict_methods[] = { "clear", "copy", "fromkeys", "get", "items", "keys", "pop", "popitem", "setdefault", "update", "values", NULL };
const char *const tuple_methods[] = { "count", "index", NULL };
const char *const str_methods[] = {
    "capitalize", "casefold", "center", "count", "encode", "endswith", "expandtabs", "find", "format", "format_map", "index", "isalnum",
    "isalpha", "isascii", "isdecimal", "isdigit", "isidentifier", "islower", "isnumeric", "isprintable", "isspace", "istitle", "isupper",
    "join", "ljust", "lower", "lstrip", "maketrans", "partition", "removeprefix", "removesuffix", "replace", "rfind", "rindex", "rjust",
    "rpartition", "rsplit", "rstrip", "split", "splitlines", "startswith", "strip", "swapcase", "title", "translate", "upper", "zfill", NULL };

static void no_args(const char *type, const char *name, int64_t nargs)
{
    if (nargs != 0) rt_fail_fmt("TypeError", "%s.%s() takes no arguments (%lld given)", type, name, (long long)nargs);
}

rt_val rt_val_call_method(rt_val recv, const char *name, rt_val *args, int64_t nargs)
{
    return rt_val_call_method_nm(recv, rt_name_c(name), args, nargs);
}

rt_val rt_val_call_method_nm(rt_val recv, const rt_name *nm, rt_val *args, int64_t nargs)
{
    if (recv.tag == RT_T_OBJ || recv.tag == RT_T_CLASS || recv.tag == RT_T_FUNC || recv.tag == RT_T_BOUND)
        return rt_obj_call_method(recv, nm, args, nargs);
    if (!bm_tab_ready) bm_tab_init();
    uint16_t bid = nm->bm;
    const char *name = nm->s.p;
    switch (recv.tag) {
    case RT_T_LIST:
        if (bid == RT_BM_append) {
            if (nargs != 1) rt_fail_fmt("TypeError", "list.append() takes exactly one argument (%lld given)", (long long)nargs);
            rt_list_append(recv.v.l, args[0]);
            return rt_val_none();
        }
        if (bid == RT_BM_extend && nargs == 1) {
            rt_list_extend(recv.v.l, args[0]);
            return rt_val_none();
        }
        break;
    case RT_T_DICT:
        if (bid == RT_BM_get && (nargs == 1 || nargs == 2)) {
            rt_val out;
            if (rt_dict_lookup(recv.v.d, args[0], &out)) return out;
            return nargs == 2 ? args[1] : rt_val_none();
        }
        if (bid == RT_BM_keys) { no_args("dict", name, nargs); return rt_dict_keys(recv.v.d); }
        if (bid == RT_BM_values) { no_args("dict", name, nargs); return rt_dict_values(recv.v.d); }
        if (bid == RT_BM_items) { no_args("dict", name, nargs); return rt_dict_items(recv.v.d); }
        break;
    case RT_T_STR:
        if (bid == RT_BM_upper) { no_args("str", name, nargs); return rt_val_str(rt_str_upper(*recv.v.s)); }
        if (bid == RT_BM_lower) { no_args("str", name, nargs); return rt_val_str(rt_str_lower(*recv.v.s)); }
        break;
    case RT_T_TUPLE: break;
    case RT_T_SET:
        if (bid == RT_BM___iter__) break;
        if (bid == RT_BM_add && nargs == 1 && !recv.v.st->frozen) {
            rt_set_add(recv.v.st, args[0]);
            return rt_val_none();
        }
        return rt_set_ops->call_method(recv, name, args, nargs);
    case RT_T_BYTES: case RT_T_BYTEARRAY: case RT_T_MEMVIEW:
        if (bid == RT_BM___iter__ && recv.tag != RT_T_MEMVIEW) break;
        return rt_bytes_ops->call_method(recv, name, args, nargs);
    case RT_T_COMPLEX: return rt_complex_ops->call_method(recv, name, args, nargs);
    default: break;
    }
    {
        rt_val r;
        if (builtin_method_call_nm(recv, nm, args, nargs, &r)) return r;
    }
    if (bid != 0 && builtin_is_known_bm(recv, bid))
        rt_fail_fmt("NotImplementedError", "method %s.%s is not supported", tag_name(recv), name);
    rt_attr_err_suffix_hook = sg_fallback_suffix;
    rt_fail_fmt("AttributeError", "'%s' object has no attribute '%s'", tag_name(recv), name);
}
