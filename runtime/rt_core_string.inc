/* canopy runtime: native core `_string` (C in CPython: Modules/_string.c + Python/formatter_unicode.c).
 * Included by rt_core_string.c (and rt.c amalgamation). Decoupled via rt_reg_mod__string() so
 * programs that never import _string / string link zero bytes of this unit.
 * Plain ISO C11 only. */

typedef struct rt_str_fmt_iter {
    rt_obj hdr;
    rt_val str_val;
    const char *p;
    int64_t len;
    int64_t pos;
} rt_str_fmt_iter;

typedef struct rt_str_fn_iter {
    rt_obj hdr;
    rt_val str_val;
    const char *p;
    int64_t len;
    int64_t pos;
} rt_str_fn_iter;

static rt_class str_fmt_iter_class;
static rt_class str_fn_iter_class;
static int str_classes_ready;

static rt_val str_parse_index_or_str(const char *p, int64_t len)
{
    if (len > 0) {
        int all_digits = 1;
        for (int64_t i = 0; i < len; i++) {
            if (p[i] < '0' || p[i] > '9') {
                all_digits = 0;
                break;
            }
        }
        if (all_digits) {
            uint64_t u = 0;
            int overflow = 0;
            for (int64_t i = 0; i < len; i++) {
                uint64_t d = (uint64_t)(p[i] - '0');
                if (u > ((uint64_t)INT64_MAX - d) / 10) {
                    overflow = 1;
                    break;
                }
                u = u * 10 + d;
            }
            if (!overflow) return rt_val_int((rt_int)u);
            rt_val acc = rt_val_int(0);
            rt_val ten = rt_val_int(10);
            for (int64_t i = 0; i < len; i++) {
                acc = rt_big_add(rt_big_mul(acc, ten), rt_val_int((rt_int)(p[i] - '0')));
            }
            return acc;
        }
    }
    return rt_val_str(make_str(p, (size_t)len));
}

static rt_val str_fmt_iter_self_iter(rt_val *a, int64_t n)
{
    if (n != 1 || !rt_val_is_obj(a[0])) rt_fail("TypeError", "__iter__() takes no arguments");
    return a[0];
}

static rt_val str_fmt_iter_next(rt_val *a, int64_t n)
{
    if (n != 1 || !rt_val_is_obj(a[0]) || !rt_class_is_subclass(rt_val_obj_ptr(a[0])->cls, &str_fmt_iter_class)) {
        rt_fail("TypeError", "descriptor '__next__' requires a '_string.formatteriterator' object");
    }
    rt_str_fmt_iter *it = (rt_str_fmt_iter *)rt_val_obj_ptr(a[0]);
    if (it->pos >= it->len) rt_fail("StopIteration", "");

    const char *p = it->p;
    int64_t len = it->len;
    int64_t start = it->pos;
    int64_t pos = start;

    while (pos < len && p[pos] != '{' && p[pos] != '}') pos++;

    if (pos == len) {
        it->pos = pos;
        rt_tuple *t = rt_tuple_new(4);
        t->items[0] = rt_val_str(make_str(p + start, (size_t)(pos - start)));
        t->items[1] = rt_val_none();
        t->items[2] = rt_val_none();
        t->items[3] = rt_val_none();
        return rt_val_tuple(t);
    }

    if (p[pos] == '}') {
        if (pos + 1 < len && p[pos + 1] == '}') {
            it->pos = pos + 2;
            rt_tuple *t = rt_tuple_new(4);
            t->items[0] = rt_val_str(make_str(p + start, (size_t)(pos - start + 1)));
            t->items[1] = rt_val_none();
            t->items[2] = rt_val_none();
            t->items[3] = rt_val_none();
            return rt_val_tuple(t);
        }
        it->pos = len;
        rt_fail("ValueError", "Single '}' encountered in format string");
    }

    /* p[pos] == '{' */
    if (pos + 1 >= len) {
        it->pos = len;
        rt_fail("ValueError", "Single '{' encountered in format string");
    }
    if (p[pos + 1] == '{') {
        it->pos = pos + 2;
        rt_tuple *t = rt_tuple_new(4);
        t->items[0] = rt_val_str(make_str(p + start, (size_t)(pos - start + 1)));
        t->items[1] = rt_val_none();
        t->items[2] = rt_val_none();
        t->items[3] = rt_val_none();
        return rt_val_tuple(t);
    }

    /* Replacement field starting after '{' */
    rt_str lit = make_str(p + start, (size_t)(pos - start));
    pos++; /* skip '{' */

    int64_t fn_start = pos;
    int in_bracket = 0;
    while (pos < len) {
        char c = p[pos];
        if (c == '[') {
            in_bracket = 1;
            pos++;
            continue;
        }
        if (in_bracket) {
            if (c == ']') in_bracket = 0;
            pos++;
            continue;
        }
        if (c == '{') {
            it->pos = len;
            rt_fail("ValueError", "unexpected '{' in field name");
        }
        if (c == '}' || c == '!' || c == ':') break;
        pos++;
    }
    rt_str field_name = make_str(p + fn_start, (size_t)(pos - fn_start));

    rt_val conv_val = rt_val_none();
    rt_str fmt_spec = make_str("", 0);

    if (pos < len && p[pos] == '!') {
        pos++;
        if (pos >= len) {
            it->pos = len;
            rt_fail("ValueError", "end of format while looking for conversion specifier");
        }
        int clen = u8_lead_len((unsigned char)p[pos]);
        if (clen < 1) clen = 1;
        if (pos + clen > len) clen = (int)(len - pos);
        conv_val = rt_val_str(make_str(p + pos, (size_t)clen));
        pos += clen;
        if (pos >= len) {
            it->pos = len;
            rt_fail("ValueError", "unmatched '{' in format spec");
        }
        if (p[pos] == '}') {
            pos++;
        } else if (p[pos] == ':') {
            pos++;
            int64_t fs_start = pos;
            int depth = 1;
            while (pos < len) {
                if (p[pos] == '{') depth++;
                else if (p[pos] == '}') {
                    depth--;
                    if (depth == 0) break;
                }
                pos++;
            }
            if (depth != 0) {
                it->pos = len;
                rt_fail("ValueError", "unmatched '{' in format spec");
            }
            fmt_spec = make_str(p + fs_start, (size_t)(pos - fs_start));
            pos++; /* skip closing '}' */
        } else {
            it->pos = len;
            rt_fail("ValueError", "expected ':' after conversion specifier");
        }
    } else if (pos < len && p[pos] == ':') {
        pos++;
        int64_t fs_start = pos;
        int depth = 1;
        while (pos < len) {
            if (p[pos] == '{') depth++;
            else if (p[pos] == '}') {
                depth--;
                if (depth == 0) break;
            }
            pos++;
        }
        if (depth != 0) {
            it->pos = len;
            rt_fail("ValueError", "unmatched '{' in format spec");
        }
        fmt_spec = make_str(p + fs_start, (size_t)(pos - fs_start));
        pos++; /* skip closing '}' */
    } else if (pos < len && p[pos] == '}') {
        pos++;
    } else {
        it->pos = len;
        rt_fail("ValueError", "expected '}' before end of string");
    }

    it->pos = pos;
    rt_tuple *t = rt_tuple_new(4);
    t->items[0] = rt_val_str(lit);
    t->items[1] = rt_val_str(field_name);
    t->items[2] = rt_val_str(fmt_spec);
    t->items[3] = conv_val;
    return rt_val_tuple(t);
}

static rt_val str_fn_iter_next(rt_val *a, int64_t n)
{
    if (n != 1 || !rt_val_is_obj(a[0]) || !rt_class_is_subclass(rt_val_obj_ptr(a[0])->cls, &str_fn_iter_class)) {
        rt_fail("TypeError", "descriptor '__next__' requires a '_string.fieldnameiterator' object");
    }
    rt_str_fn_iter *it = (rt_str_fn_iter *)rt_val_obj_ptr(a[0]);
    if (it->pos >= it->len) rt_fail("StopIteration", "");

    const char *p = it->p;
    int64_t len = it->len;
    int64_t pos = it->pos;
    char c = p[pos++];

    if (c == '.') {
        int64_t start = pos;
        while (pos < len && p[pos] != '.' && p[pos] != '[') pos++;
        if (pos == start) {
            it->pos = len;
            rt_fail("ValueError", "Empty attribute in format string");
        }
        it->pos = pos;
        rt_tuple *t = rt_tuple_new(2);
        t->items[0] = rt_val_bool(true);
        t->items[1] = rt_val_str(make_str(p + start, (size_t)(pos - start)));
        return rt_val_tuple(t);
    }
    if (c == '[') {
        int64_t start = pos;
        while (pos < len && p[pos] != ']') pos++;
        if (pos >= len) {
            it->pos = len;
            rt_fail("ValueError", "Missing ']' in format string");
        }
        int64_t end = pos;
        pos++; /* skip ']' */
        if (end == start) {
            it->pos = len;
            rt_fail("ValueError", "Empty attribute in format string");
        }
        if (pos < len && p[pos] != '.' && p[pos] != '[') {
            it->pos = len;
            rt_fail("ValueError", "Only '.' or '[' may follow ']' in format field specifier");
        }
        it->pos = pos;
        rt_tuple *t = rt_tuple_new(2);
        t->items[0] = rt_val_bool(false);
        t->items[1] = str_parse_index_or_str(p + start, end - start);
        return rt_val_tuple(t);
    }
    it->pos = len;
    rt_fail("ValueError", "Only '.' or '[' may follow ']' in format field specifier");
}

static rt_val str_formatter_parser(rt_val *a, int64_t n)
{
    if (n != 1) rt_fail_fmt("TypeError", "formatter_parser() takes exactly one argument (%lld given)", (long long)n);
    if (!rt_val_is_str(a[0])) rt_fail_fmt("TypeError", "formatter_parser() argument must be str, not %s", tag_name(a[0]));
    rt_str_fmt_iter *it = (rt_str_fmt_iter *)rt_obj_new(&str_fmt_iter_class, sizeof(rt_str_fmt_iter));
    it->str_val = a[0];
    it->p = rt_val_str_ptr(a[0])->p ? rt_val_str_ptr(a[0])->p : "";
    it->len = rt_val_str_ptr(a[0])->len;
    it->pos = 0;
    return rt_val_obj(&it->hdr);
}

static rt_val str_formatter_field_name_split(rt_val *a, int64_t n)
{
    if (n != 1) rt_fail_fmt("TypeError", "formatter_field_name_split() takes exactly one argument (%lld given)", (long long)n);
    if (!rt_val_is_str(a[0])) rt_fail_fmt("TypeError", "formatter_field_name_split() argument must be str, not %s", tag_name(a[0]));
    const char *p = rt_val_str_ptr(a[0])->p ? rt_val_str_ptr(a[0])->p : "";
    int64_t len = rt_val_str_ptr(a[0])->len;
    int64_t pos = 0;
    while (pos < len && p[pos] != '.' && p[pos] != '[') pos++;

    rt_val first = str_parse_index_or_str(p, pos);
    rt_str_fn_iter *it = (rt_str_fn_iter *)rt_obj_new(&str_fn_iter_class, sizeof(rt_str_fn_iter));
    it->str_val = a[0];
    it->p = p;
    it->len = len;
    it->pos = pos;

    rt_tuple *t = rt_tuple_new(2);
    t->items[0] = first;
    t->items[1] = rt_val_obj(&it->hdr);
    return rt_val_tuple(t);
}

SYS_FUNC(strf_fmt_iter, str_fmt_iter_self_iter, "__iter__");
SYS_FUNC(strf_fmt_next, str_fmt_iter_next, "__next__");
SYS_FUNC(strf_fn_next, str_fn_iter_next, "__next__");
SYS_FUNC(strf_parser, str_formatter_parser, "formatter_parser");
SYS_FUNC(strf_split, str_formatter_field_name_split, "formatter_field_name_split");

static rt_slot str_fmt_iter_slots[] = { IOS("__iter__", strf_fmt_iter), IOS("__next__", strf_fmt_next) };
static rt_class str_fmt_iter_class = {
    .name = "formatteriterator", .slots = str_fmt_iter_slots,
    .nslots = (int32_t)(sizeof str_fmt_iter_slots / sizeof str_fmt_iter_slots[0]), .size = sizeof(rt_str_fmt_iter),
};

static rt_slot str_fn_iter_slots[] = { IOS("__iter__", strf_fmt_iter), IOS("__next__", strf_fn_next) };
static rt_class str_fn_iter_class = {
    .name = "fieldnameiterator", .slots = str_fn_iter_slots,
    .nslots = (int32_t)(sizeof str_fn_iter_slots / sizeof str_fn_iter_slots[0]), .size = sizeof(rt_str_fn_iter),
};

static void nm_build_string(rt_obj *m)
{
    if (!str_classes_ready) {
        str_classes_ready = 1;
        rt_class_init(&str_fmt_iter_class);
        rt_class_init(&str_fn_iter_class);
    }
    nm_set(m, "formatter_parser", sys_func_val(&strf_parser));
    nm_set(m, "formatter_field_name_split", sys_func_val(&strf_split));
}

void rt_reg_mod__string(void) { rt_native_register("_string", nm_build_string); }
