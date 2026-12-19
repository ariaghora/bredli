/* canopy runtime: PEP 750 template strings (string.templatelib.Template & Interpolation).
 * Standalone plain ISO C11 unit: programs not using t-strings never reference rt_interp / rt_template
 * and link zero bytes of this file. */

typedef struct {
    char *p;
    size_t len;
    size_t cap;
} tstr_buf;

static void tstr_put(tstr_buf *b, const char *s, size_t n)
{
    if (b->len + n > b->cap) {
        size_t nc = b->cap ? b->cap * 2 : 64;
        while (nc < b->len + n) nc *= 2;
        char *np = rt_alloc(nc);
        if (b->len) memcpy(np, b->p, b->len);
        b->p = np;
        b->cap = nc;
    }
    if (n) memcpy(b->p + b->len, s, n);
    b->len += n;
}

static void tstr_put_c(tstr_buf *b, const char *s) { tstr_put(b, s, strlen(s)); }
static void tstr_put_s(tstr_buf *b, rt_str s) { tstr_put(b, s.p, (size_t)s.len); }

typedef struct {
    rt_obj hdr;
    rt_val value;
    rt_val expression;
    rt_val conversion;
    rt_val format_spec;
} rt_interp_obj;

typedef struct {
    rt_obj hdr;
    rt_val strings;
    rt_val interpolations;
} rt_template_obj;

typedef struct {
    rt_obj hdr;
    rt_val strings;
    rt_val interpolations;
    int64_t idx;
    int want_interp;
} rt_template_iter_obj;

static rt_class rt_type_template;
static rt_class rt_type_interpolation;
static rt_class rt_template_iter_class;
static int tstr_ready;
static rt_val tstr_interp_defaults[3];

static void tstr_init(void);

static rt_val tstr_make_interp(rt_class *cls, rt_val value, rt_val expr, rt_val conv, rt_val spec)
{
    if (!rt_val_is_str(expr)) {
        rt_fail_fmt("TypeError", "Interpolation() argument 'expression' must be str, not %s", tag_name(expr));
    }
    if (!rt_val_is_none(conv)) {
        if (!rt_val_is_str(conv) || rt_val_str_ptr(conv)->len != 1 ||
            (rt_val_str_ptr(conv)->p[0] != 's' && rt_val_str_ptr(conv)->p[0] != 'r' && rt_val_str_ptr(conv)->p[0] != 'a')) {
            rt_fail("ValueError", "Interpolation() argument 'conversion' must be one of 's', 'a' or 'r'");
        }
    }
    if (!rt_val_is_str(spec)) {
        rt_fail_fmt("TypeError", "Interpolation() argument 'format_spec' must be str, not %s", tag_name(spec));
    }
    rt_interp_obj *o = (rt_interp_obj *)rt_obj_new(cls, sizeof(rt_interp_obj));
    o->value = value;
    o->expression = expr;
    o->conversion = conv;
    o->format_spec = spec;
    return rt_val_obj(&o->hdr);
}

static rt_val tstr_make_template(rt_class *cls, rt_val strings_tup, rt_val interps_tup)
{
    rt_template_obj *o = (rt_template_obj *)rt_obj_new(cls, sizeof(rt_template_obj));
    o->strings = strings_tup;
    o->interpolations = interps_tup;
    return rt_val_obj(&o->hdr);
}

/* ---------- Interpolation methods & properties ---------- */

static rt_interp_obj *interp_self(rt_val *a, int64_t n)
{
    if (n != 1 || !rt_val_is_obj(a[0]) || !rt_class_is_subclass(rt_val_obj_ptr(a[0])->cls, &rt_type_interpolation)) {
        rt_fail("TypeError", "descriptor requires a 'string.templatelib.Interpolation' object");
    }
    return (rt_interp_obj *)rt_val_obj_ptr(a[0]);
}

static rt_val interp_get_value(rt_val *a, int64_t n) { return interp_self(a, n)->value; }
static rt_val interp_get_expr(rt_val *a, int64_t n) { return interp_self(a, n)->expression; }
static rt_val interp_get_conv(rt_val *a, int64_t n) { return interp_self(a, n)->conversion; }
static rt_val interp_get_spec(rt_val *a, int64_t n) { return interp_self(a, n)->format_spec; }

static rt_val interp_new(rt_val *a, int64_t n)
{
    tstr_init();
    if (n < 2 || !rt_val_is_class(a[0])) {
        rt_fail("TypeError", "Interpolation() missing required argument 'value' (pos 1)");
    }
    rt_class *cls = rt_val_class_ptr(a[0]);
    if (!rt_class_is_subclass(cls, &rt_type_interpolation)) {
        rt_fail_fmt("TypeError", "Interpolation.__new__(%s): %s is not a subtype of Interpolation", cls->name, cls->name);
    }
    rt_val val = a[1];
    rt_val expr = n > 2 ? a[2] : cstr_val("");
    rt_val conv = n > 3 ? a[3] : rt_val_none();
    rt_val spec = n > 4 ? a[4] : cstr_val("");
    return tstr_make_interp(cls, val, expr, conv, spec);
}

static rt_val interp_repr(rt_val *a, int64_t n)
{
    rt_interp_obj *o = interp_self(a, n);
    tstr_buf b = { NULL, 0, 0 };
    tstr_put_c(&b, "Interpolation(");
    tstr_put_s(&b, rt_val_repr(o->value));
    tstr_put_c(&b, ", ");
    tstr_put_s(&b, rt_val_repr(o->expression));
    tstr_put_c(&b, ", ");
    tstr_put_s(&b, rt_val_repr(o->conversion));
    tstr_put_c(&b, ", ");
    tstr_put_s(&b, rt_val_repr(o->format_spec));
    tstr_put_c(&b, ")");
    return rt_val_str(make_str(b.p, b.len));
}

/* ---------- Template iterator ---------- */

static rt_val tpl_iter_self(rt_val *a, int64_t n)
{
    if (n != 1 || !rt_val_is_obj(a[0])) rt_fail("TypeError", "__iter__() takes no arguments");
    return a[0];
}

static rt_val tpl_iter_next(rt_val *a, int64_t n)
{
    if (n != 1 || !rt_val_is_obj(a[0]) || !rt_class_is_subclass(rt_val_obj_ptr(a[0])->cls, &rt_template_iter_class)) {
        rt_fail("TypeError", "descriptor '__next__' requires a 'TemplateIter' object");
    }
    rt_template_iter_obj *it = (rt_template_iter_obj *)rt_val_obj_ptr(a[0]);
    rt_tuple *strs = rt_val_tuple_ptr(it->strings);
    rt_tuple *ips = rt_val_tuple_ptr(it->interpolations);
    for (;;) {
        if (!it->want_interp) {
            if (it->idx >= strs->len) rt_fail("StopIteration", "");
            rt_val s = strs->items[it->idx];
            it->want_interp = 1;
            if (rt_val_is_str(s) && rt_val_str_ptr(s)->len > 0) return s;
        } else {
            if (it->idx >= ips->len) rt_fail("StopIteration", "");
            rt_val ip = ips->items[it->idx];
            it->idx++;
            it->want_interp = 0;
            return ip;
        }
    }
}

/* ---------- Template methods & properties ---------- */

static rt_template_obj *tpl_self(rt_val *a, int64_t n)
{
    if (n != 1 || !rt_val_is_obj(a[0]) || !rt_class_is_subclass(rt_val_obj_ptr(a[0])->cls, &rt_type_template)) {
        rt_fail("TypeError", "descriptor requires a 'string.templatelib.Template' object");
    }
    return (rt_template_obj *)rt_val_obj_ptr(a[0]);
}

static rt_val tpl_get_strings(rt_val *a, int64_t n) { return tpl_self(a, n)->strings; }
static rt_val tpl_get_interps(rt_val *a, int64_t n) { return tpl_self(a, n)->interpolations; }

static rt_val tpl_get_values(rt_val *a, int64_t n)
{
    rt_template_obj *o = tpl_self(a, n);
    rt_tuple *ips = rt_val_tuple_ptr(o->interpolations);
    rt_tuple *vals = rt_tuple_new(ips->len);
    for (int64_t i = 0; i < ips->len; i++) {
        rt_interp_obj *ip = (rt_interp_obj *)rt_val_obj_ptr(ips->items[i]);
        vals->items[i] = ip->value;
    }
    return rt_val_tuple(vals);
}

static rt_val tpl_new(rt_val *a, int64_t n)
{
    tstr_init();
    if (n < 1 || !rt_val_is_class(a[0])) {
        rt_fail("TypeError", "Template.__new__(X): X is not a type object");
    }
    rt_class *cls = rt_val_class_ptr(a[0]);
    if (!rt_class_is_subclass(cls, &rt_type_template)) {
        rt_fail_fmt("TypeError", "Template.__new__(%s): %s is not a subtype of Template", cls->name, cls->name);
    }
    rt_list *strs = rt_list_new_cap(4);
    rt_list *ips = rt_list_new_cap(4);
    rt_str cur = { "", 0 };
    for (int64_t i = 1; i < n; i++) {
        rt_val v = a[i];
        if (rt_val_is_str(v)) {
            cur = cur.len == 0 ? *rt_val_str_ptr(v) : rt_str_concat(cur, *rt_val_str_ptr(v));
        } else if (rt_val_is_obj(v) && rt_class_is_subclass(rt_val_obj_ptr(v)->cls, &rt_type_interpolation)) {
            rt_list_append(strs, rt_val_str(cur));
            rt_list_append(ips, v);
            cur = (rt_str){ "", 0 };
        } else {
            rt_fail_fmt("TypeError", "Template.__new__ *args need to be of type 'str' or 'Interpolation', got %s", tag_name(v));
        }
    }
    rt_list_append(strs, rt_val_str(cur));
    rt_tuple *st = rt_tuple_new(strs->len);
    for (int64_t i = 0; i < strs->len; i++) st->items[i] = rt_list_item(strs, i);
    rt_tuple *it = rt_tuple_new(ips->len);
    for (int64_t i = 0; i < ips->len; i++) it->items[i] = rt_list_item(ips, i);
    return tstr_make_template(cls, rt_val_tuple(st), rt_val_tuple(it));
}

static rt_val tpl_iter(rt_val *a, int64_t n)
{
    rt_template_obj *o = tpl_self(a, n);
    rt_template_iter_obj *it = (rt_template_iter_obj *)rt_obj_new(&rt_template_iter_class, sizeof(rt_template_iter_obj));
    it->strings = o->strings;
    it->interpolations = o->interpolations;
    it->idx = 0;
    it->want_interp = 0;
    return rt_val_obj(&it->hdr);
}

static rt_val tpl_add(rt_val *a, int64_t n)
{
    if (n != 2 || !rt_val_is_obj(a[0]) || !rt_class_is_subclass(rt_val_obj_ptr(a[0])->cls, &rt_type_template)) {
        rt_fail("TypeError", "descriptor '__add__' requires a 'string.templatelib.Template' object");
    }
    if (!rt_val_is_obj(a[1]) || !rt_class_is_subclass(rt_val_obj_ptr(a[1])->cls, &rt_type_template)) {
        return rt_not_implemented();
    }
    rt_template_obj *lhs = (rt_template_obj *)rt_val_obj_ptr(a[0]);
    rt_template_obj *rhs = (rt_template_obj *)rt_val_obj_ptr(a[1]);
    rt_tuple *ls = rt_val_tuple_ptr(lhs->strings);
    rt_tuple *rs = rt_val_tuple_ptr(rhs->strings);
    rt_tuple *li = rt_val_tuple_ptr(lhs->interpolations);
    rt_tuple *ri = rt_val_tuple_ptr(rhs->interpolations);
    int64_t n_strs = ls->len + rs->len - 1;
    int64_t n_ips = li->len + ri->len;
    rt_tuple *ns = rt_tuple_new(n_strs);
    for (int64_t i = 0; i < ls->len - 1; i++) ns->items[i] = ls->items[i];
    ns->items[ls->len - 1] = rt_val_str(rt_str_concat(*rt_val_str_ptr(ls->items[ls->len - 1]), *rt_val_str_ptr(rs->items[0])));
    for (int64_t i = 1; i < rs->len; i++) ns->items[ls->len - 1 + i] = rs->items[i];
    rt_tuple *ni = rt_tuple_new(n_ips);
    for (int64_t i = 0; i < li->len; i++) ni->items[i] = li->items[i];
    for (int64_t i = 0; i < ri->len; i++) ni->items[li->len + i] = ri->items[i];
    return tstr_make_template(&rt_type_template, rt_val_tuple(ns), rt_val_tuple(ni));
}

static rt_val tpl_repr(rt_val *a, int64_t n)
{
    rt_template_obj *o = tpl_self(a, n);
    tstr_buf b = { NULL, 0, 0 };
    tstr_put_c(&b, "Template(strings=");
    tstr_put_s(&b, rt_val_repr(o->strings));
    tstr_put_c(&b, ", interpolations=");
    tstr_put_s(&b, rt_val_repr(o->interpolations));
    tstr_put_c(&b, ")");
    return rt_val_str(make_str(b.p, b.len));
}

/* ---------- Descriptors & class registration ---------- */

static const char *const tstr_interp_pnames[5] = { "cls", "value", "expression", "conversion", "format_spec" };
static rt_func tstr_fn_interp_new = {
    .fn = interp_new,
    .name = "Interpolation.__new__",
    .nparams = 5,
    .ndefaults = 3,
    .defaults = tstr_interp_defaults,
    .pnames = tstr_interp_pnames,
};
SYS_FUNC(tstr_fn_interp_repr, interp_repr, "Interpolation.__repr__");
SYS_FUNC(tstr_fn_interp_val, interp_get_value, "Interpolation.value");
SYS_FUNC(tstr_fn_interp_expr, interp_get_expr, "Interpolation.expression");
SYS_FUNC(tstr_fn_interp_conv, interp_get_conv, "Interpolation.conversion");
SYS_FUNC(tstr_fn_interp_spec, interp_get_spec, "Interpolation.format_spec");

SYS_FUNC(tstr_fn_tpl_new, tpl_new, "Template.__new__");
SYS_FUNC(tstr_fn_tpl_iter, tpl_iter, "Template.__iter__");
SYS_FUNC(tstr_fn_tpl_add, tpl_add, "Template.__add__");
SYS_FUNC(tstr_fn_tpl_repr, tpl_repr, "Template.__repr__");
SYS_FUNC(tstr_fn_tpl_strings, tpl_get_strings, "Template.strings");
SYS_FUNC(tstr_fn_tpl_interps, tpl_get_interps, "Template.interpolations");
SYS_FUNC(tstr_fn_tpl_values, tpl_get_values, "Template.values");

SYS_FUNC(tstr_fn_iter_self, tpl_iter_self, "TemplateIter.__iter__");
SYS_FUNC(tstr_fn_iter_next, tpl_iter_next, "TemplateIter.__next__");

static rt_slot tstr_interp_slots[] = {
    IOS("__new__", tstr_fn_interp_new),
    IOS("__repr__", tstr_fn_interp_repr),
};

static rt_slot tstr_tpl_slots[] = {
    IOS("__new__", tstr_fn_tpl_new),
    IOS("__iter__", tstr_fn_tpl_iter),
    IOS("__add__", tstr_fn_tpl_add),
    IOS("__repr__", tstr_fn_tpl_repr),
};

static rt_slot tstr_iter_slots[] = {
    IOS("__iter__", tstr_fn_iter_self),
    IOS("__next__", tstr_fn_iter_next),
};

static void tstr_set_ro_prop(rt_class *c, const char *name, rt_func *getter)
{
    ntab_put((ntab **)&c->extra, rt_name_c(name), rt_property_new(rt_val_func(getter), rt_val_none(), rt_val_none(), rt_val_none()));
    rt_mro_cache_invalidate();
}

static void tstr_init(void)
{
    if (tstr_ready) return;
    tstr_ready = 1;
    rt_cls_enable();

    tstr_interp_defaults[0] = cstr_val("");
    tstr_interp_defaults[1] = rt_val_none();
    tstr_interp_defaults[2] = cstr_val("");
    rt_gc_add_root(tstr_interp_defaults, sizeof tstr_interp_defaults);

    rt_type_interpolation.name = "Interpolation";
    rt_type_interpolation.qual = "string.templatelib.Interpolation";
    rt_type_interpolation.slots = tstr_interp_slots;
    rt_type_interpolation.nslots = (int32_t)(sizeof tstr_interp_slots / sizeof tstr_interp_slots[0]);
    rt_type_interpolation.size = sizeof(rt_interp_obj);
    rt_class_init(&rt_type_interpolation);
    ntab_put((ntab **)&rt_type_interpolation.extra, rt_name_c("__module__"), cstr_val("string.templatelib"));
    rt_tuple *ma = rt_tuple_new(4);
    ma->items[0] = cstr_val("value");
    ma->items[1] = cstr_val("expression");
    ma->items[2] = cstr_val("conversion");
    ma->items[3] = cstr_val("format_spec");
    ntab_put((ntab **)&rt_type_interpolation.extra, rt_name_c("__match_args__"), rt_val_tuple(ma));
    tstr_set_ro_prop(&rt_type_interpolation, "value", &tstr_fn_interp_val);
    tstr_set_ro_prop(&rt_type_interpolation, "expression", &tstr_fn_interp_expr);
    tstr_set_ro_prop(&rt_type_interpolation, "conversion", &tstr_fn_interp_conv);
    tstr_set_ro_prop(&rt_type_interpolation, "format_spec", &tstr_fn_interp_spec);

    rt_type_template.name = "Template";
    rt_type_template.qual = "string.templatelib.Template";
    rt_type_template.slots = tstr_tpl_slots;
    rt_type_template.nslots = (int32_t)(sizeof tstr_tpl_slots / sizeof tstr_tpl_slots[0]);
    rt_type_template.size = sizeof(rt_template_obj);
    rt_class_init(&rt_type_template);
    ntab_put((ntab **)&rt_type_template.extra, rt_name_c("__module__"), cstr_val("string.templatelib"));
    tstr_set_ro_prop(&rt_type_template, "strings", &tstr_fn_tpl_strings);
    tstr_set_ro_prop(&rt_type_template, "interpolations", &tstr_fn_tpl_interps);
    tstr_set_ro_prop(&rt_type_template, "values", &tstr_fn_tpl_values);

    rt_template_iter_class.name = "TemplateIter";
    rt_template_iter_class.qual = "string.templatelib.TemplateIter";
    rt_template_iter_class.slots = tstr_iter_slots;
    rt_template_iter_class.nslots = (int32_t)(sizeof tstr_iter_slots / sizeof tstr_iter_slots[0]);
    rt_template_iter_class.size = sizeof(rt_template_iter_obj);
    rt_class_init(&rt_template_iter_class);
}

rt_val rt_interp(rt_val value, rt_val expr, rt_val conv, rt_val spec)
{
    tstr_init();
    return tstr_make_interp(&rt_type_interpolation, value, expr, conv, spec);
}

rt_val rt_template(rt_val strings_tup, rt_val interps_tup)
{
    tstr_init();
    return tstr_make_template(&rt_type_template, strings_tup, interps_tup);
}
