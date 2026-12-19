/* canopy runtime, part 6: printf-style `str % args` (rt_str_format) and ascii(). Included by rt.c after rt_obj.inc
 * (one translation unit; uses the string builder and helpers of rt_str.inc and the value operations of rt_val.inc).
 *
 * rt_str_format follows PyUnicode_Format of CPython (Objects/unicodeobject.c) step by step: the same order of reading
 * flags, width, precision and length modifiers, the same moment at which an argument is fetched, the same checks at the end.
 * A malformed format therefore fails with CPython's exception class and message (the 3.12 to 3.14 wording; 3.15 rewords
 * several of them, the class and the point of failure stay the same). Integers are 64 bit, as everywhere in canopy: a float
 * argument of %d outside that range is the OverflowError of rt_float_to_int. */

#define FMT_LJUST 1u
#define FMT_SIGN 2u
#define FMT_BLANK 4u
#define FMT_ALT 8u
#define FMT_ZERO 16u
#define FMT_MAX_FILL ((int64_t)1 << 31)          /* a larger pad or precision is a MemoryError, CPython's answer to an unaffordable string */

/* ---------- ascii() ---------- */

static rt_str ascii_escape(rt_str r)             /* the characters of an already built repr above U+007F become \xhh, \uhhhh, \Uhhhhhhhh */
{
    int64_t i = 0;
    while (i < r.len && (unsigned char)r.p[i] < 0x80) i++;
    if (i == r.len) return r;
    size_t mark = g_sb.len;
    sb_put(r.p, (size_t)i);
    while (i < r.len) {
        unsigned char b = (unsigned char)r.p[i];
        if (b < 0x80) { sb_putc((char)b); i++; continue; }
        int k;
        uint32_t cp = u8_decode((const unsigned char *)r.p + i, &k);
        i += k;
        if (cp < 0x100) { sb_puts("\\x"); sb_hex(cp, 2); }
        else if (cp < 0x10000) { sb_puts("\\u"); sb_hex(cp, 4); }
        else { sb_puts("\\U"); sb_hex(cp, 8); }
    }
    return sb_take(mark);
}

rt_str rt_str_ascii(rt_str s) { return ascii_escape(rt_str_repr(s)); }
rt_str rt_val_ascii(rt_val a) { return ascii_escape(rt_val_repr(a)); }

/* ---------- the formatter ---------- */

typedef struct {
    const char *s;
    int64_t n, pos;             /* the format (bytes) and the byte offset after the last character read */
    bool eof;                   /* a read ran past the end: CPython's fmtcnt < 0 */
    uint32_t ch;                /* the last character read */
    rt_val args;                /* the tuple, the single argument, or the value of the last %(key) */
    int64_t arglen, argidx;     /* CPython's bookkeeping: a tuple has arglen items, anything else arglen -1 and argidx -2 until used */
    bool mapping;               /* the original argument is a mapping (not a tuple, not a str): %(key) allowed, no unused-argument check */
    rt_val dict;
    int64_t start;              /* the byte offset of the '%' of the conversion being read (error positions) */
    bool has_key;               /* the conversion has a %(key): the key repr goes into the text of an argument error */
    rt_val key;
    bool bm;                    /* bytes % args (CPython's _PyBytes_FormatEx): bytes in and out, %b and %c differ, widths count bytes */
} fmt_ctx;

static bool fmt_is_mapping(rt_val v) { return rt_val_is_dict(v) || rt_val_is_list(v) || rt_val_is_range(v); }   /* PyMapping_Check without tuple and str */

static int64_t fmt_cpos(const fmt_ctx *c, int64_t off)   /* the position CPython reports: a character index of the str format, a byte index of a bytes format */
{
    return c->bm ? off : rt_str_len((rt_str){ c->s, off });
}

/* CPython 3.15 words every % error with a position or an argument number.  FMT_POS_FAIL: `text` has one %lld, the position of the '%'
 * of the conversion being read.  FMT_ARG_FAIL: the printf-style text gets the prefix "format argument N: ", "format argument 'key': " or
 * "format argument: " (unicode_format.c, FORMAT_ERROR). */
#define FMT_POS_FAIL(c, exc, text) rt_fail_fmt(exc, text, (long long)fmt_cpos((c), (c)->start))
#define FMT_ARG_FAIL(c, exc, ...) do { char tb_[400]; snprintf(tb_, sizeof tb_, __VA_ARGS__); fmt_arg_fail((c), (exc), tb_); } while (0)

static _Noreturn void fmt_arg_fail(const fmt_ctx *c, const char *exc, const char *text)
{
    if (c->has_key) {
        rt_str k = rt_val_repr(c->key);
        rt_fail_fmt(exc, "format argument %.*s: %s", (int)k.len, k.p, text);
    }
    if (c->argidx >= 0) rt_fail_fmt(exc, "format argument %lld: %s", (long long)c->argidx, text);
    rt_fail_fmt(exc, "format argument: %s", text);
}

static rt_val fmt_next_arg(fmt_ctx *c, bool allowone)
{
    int64_t i = c->argidx;
    if (i < c->arglen && (allowone || c->arglen >= 0)) {
        c->argidx++;
        if (c->arglen < 0) return c->args;
        return rt_val_tuple_ptr(c->args)->items[i];
    }
    rt_fail_fmt("TypeError", "not enough arguments for format string (got %lld)", (long long)(c->arglen < 0 ? 1 : c->arglen));
}

static bool fmt_read(fmt_ctx *c)                 /* `--fmtcnt >= 0`, then read one character */
{
    if (c->pos >= c->n) { c->eof = true; return false; }
    unsigned char b = (unsigned char)c->s[c->pos];
    if (b < 0x80 || c->bm) { c->ch = b; c->pos++; }
    else {
        int k;
        c->ch = u8_decode((const unsigned char *)c->s + c->pos, &k);
        c->pos += k;
    }
    return true;
}

static void fmt_fill(char ch, int64_t n)
{
    if (n <= 0) return;
    if (n > FMT_MAX_FILL) rt_fail("MemoryError", "");
    sb_grow((size_t)n);
    memset(g_sb.p + g_sb.len, ch, (size_t)n);
    g_sb.len += (size_t)n;
}

/* Write `str` for conversion `conv` with width, precision and flags (CPython's unicode_format_arg_output). `sign`: a number, whose text
 * may start with '-' and takes the + / blank flags, the 0x / 0o prefix and zero padding. Widths count code points. */
static void fmt_output(int conv, rt_str str, bool sign, unsigned flags, int64_t width, int64_t prec, bool bm)
{
    char fill = (sign && (flags & FMT_ZERO)) ? '0' : ' ';
    const char *p = str.p;
    int64_t blen = str.len;
    int64_t len = (sign || bm) ? str.len : rt_str_len(str);
    if (conv == 's' || conv == 'r' || conv == 'a') {
        if (prec >= 0 && len > prec) { len = prec; blen = bm ? prec : cp_to_off(str, prec); }
    }
    char signchar = 0;
    if (sign) {
        if (p[0] == '-' || p[0] == '+') { signchar = p[0]; len--; blen--; p++; }
        else if (flags & FMT_SIGN) signchar = '+';
        else if (flags & FMT_BLANK) signchar = ' ';
        else sign = false;
    }
    if (width < len) width = len;
    if (sign) {
        if (fill != ' ') sb_putc(signchar);
        if (width > len) width--;
    }
    bool prefix = (flags & FMT_ALT) && (conv == 'x' || conv == 'X' || conv == 'o');
    if (prefix) {
        if (fill != ' ') sb_put(p, 2);
        width -= 2;
        if (width < 0) width = 0;
        len -= 2;
        blen -= 2;
        p += 2;
    }
    if (width > len && !(flags & FMT_LJUST)) {
        fmt_fill(fill, width - len);
        width = len;
    }
    if (fill == ' ') {
        if (sign) sb_putc(signchar);
        if (prefix) sb_put(p - 2, 2);
    }
    if (blen > 0) sb_put(p, (size_t)blen);
    if (width > len) fmt_fill(' ', width - len);
}

/* sign, 0x / 0o prefix, zero padding to the precision, digits of v for %d %o %x %X (CPython's _PyUnicode_FormatLong). */
static size_t fmt_long(char *out, rt_int v, int conv, bool alt, int64_t prec)
{
    uint64_t mag = v < 0 ? (uint64_t)0 - (uint64_t)v : (uint64_t)v;
    unsigned base = conv == 'o' ? 8u : (conv == 'x' || conv == 'X') ? 16u : 10u;
    const char *digs = conv == 'X' ? "0123456789ABCDEF" : "0123456789abcdef";
    char tmp[24];
    int nd = 0;
    do { tmp[nd++] = digs[mag % base]; mag /= base; } while (mag);
    size_t o = 0;
    if (v < 0) out[o++] = '-';
    if (alt && (conv == 'o' || conv == 'x' || conv == 'X')) { out[o++] = '0'; out[o++] = (char)conv; }
    for (int64_t z = nd; z < prec; z++) out[o++] = '0';
    while (nd > 0) out[o++] = tmp[--nd];
    return o;
}
/* The same for an int beyond int64: `digits` are those of |v| in the base of conv (no sign, no prefix). */
static size_t fmt_long_big(char *out, rt_str digits, bool neg, int conv, bool alt, int64_t prec)
{
    size_t o = 0;
    if (neg) out[o++] = '-';
    if (alt && (conv == 'o' || conv == 'x' || conv == 'X')) { out[o++] = '0'; out[o++] = (char)conv; }
    for (int64_t z = digits.len; z < prec; z++) out[o++] = '0';
    memcpy(out + o, digits.p, (size_t)digits.len);
    return o + (size_t)digits.len;
}

/* %e %f %g and their capitals through the C library (exact decimal expansion, round half even, like CPython's dtoa); inf and nan
 * are spelled like CPython (no sign on nan). The text is in `small` or, when longer, in *heap (malloc, the caller frees). */
static rt_str fmt_double(double x, int conv, int64_t prec, bool alt, char *small, size_t cap, char **heap)
{
    bool upper = conv == 'E' || conv == 'F' || conv == 'G';
    if (isnan(x)) return upper ? RT_STR("NAN") : RT_STR("nan");
    if (isinf(x)) {
        if (x < 0) return upper ? RT_STR("-INF") : RT_STR("-inf");
        return upper ? RT_STR("INF") : RT_STR("inf");
    }
    char spec[8];
    size_t k = 0;
    spec[k++] = '%';
    if (alt) spec[k++] = '#';
    spec[k++] = '.';
    spec[k++] = '*';
    spec[k++] = (char)conv;
    spec[k] = 0;
    int p = prec < 0 ? 6 : (int)prec;
    int n = snprintf(small, cap, spec, p, x);
    if (n < 0) rt_fail("MemoryError", "");
    if ((size_t)n >= cap) {
        *heap = malloc((size_t)n + 1);
        if (!*heap) rt_fail("MemoryError", "");
        snprintf(*heap, (size_t)n + 1, spec, p, x);
        return (rt_str){ *heap, n };
    }
    return (rt_str){ small, n };
}

static int64_t fmt_star_int(fmt_ctx *c, bool is_width)   /* the argument of a `*` width or precision: an int or a bool (CPython 3.15's texts) */
{
    if (c->arglen < -1) FMT_POS_FAIL(c, "ValueError", "* cannot be used with a parenthesised mapping key at position %lld");
    rt_val v = fmt_next_arg(c, false);
    if (rt_val_is_big(v)) {
        if (is_width) FMT_ARG_FAIL(c, "OverflowError", "too big for width");
        FMT_ARG_FAIL(c, "OverflowError", "too big for precision");
    }
    if (!rt_val_is_int(v) && !rt_val_is_bool(v)) FMT_ARG_FAIL(c, "TypeError", "* requires int, not %s", tag_name(v));
    return rt_val_i48(v);
}

static void fmt_arg(fmt_ctx *c)                  /* one conversion; c->pos is just after the '%' */
{
    unsigned flags = 0;
    int64_t width = -1, prec = -1;
    c->ch = c->pos < c->n ? (unsigned char)c->s[c->pos] : 0;
    c->has_key = false;
    if (c->pos < c->n && c->s[c->pos] == '%') { c->pos++; sb_putc('%'); return; }

    if (c->pos < c->n && c->ch == '(') {                       /* %(key)... */
        if (!c->mapping) rt_fail_fmt("TypeError", "format requires a mapping, not %s", tag_name(c->args));
        c->pos++;
        int64_t keystart = c->pos;
        int pcount = 1;
        while (pcount > 0 && fmt_read(c)) {
            if (c->ch == ')') pcount--;
            else if (c->ch == '(') pcount++;
        }
        if (c->eof || pcount > 0) FMT_POS_FAIL(c, "ValueError", "stray %% or incomplete format key at position %lld");
        rt_val key = c->bm ? rt_bytes_from(c->s + keystart, c->pos - keystart - 1) : rt_val_str((rt_str){ c->s + keystart, c->pos - keystart - 1 });
        rt_val got = rt_val_is_dict(c->dict) ? rt_dict_get(rt_val_dict_ptr(c->dict), key) : rt_val_getitem(c->dict, key);
        c->args = got;
        c->arglen = -3;
        c->argidx = -4;
        c->has_key = true;
        c->key = key;
    } else if (c->arglen < -1) {
        FMT_POS_FAIL(c, "ValueError", "format requires a parenthesised mapping key at position %lld");
    }

    while (fmt_read(c)) {                                      /* flags */
        switch (c->ch) {
        case '-': flags |= FMT_LJUST; continue;
        case '+': flags |= FMT_SIGN; continue;
        case ' ': flags |= FMT_BLANK; continue;
        case '#': flags |= FMT_ALT; continue;
        case '0': flags |= FMT_ZERO; continue;
        default: break;
        }
        break;
    }

    if (c->ch == '*') {                                        /* width */
        width = fmt_star_int(c, true);
        if (width < 0) {
            flags |= FMT_LJUST;
            if (width == INT64_MIN) FMT_ARG_FAIL(c, "OverflowError", "too big for width");
            width = -width;
        }
        fmt_read(c);
    } else if (c->ch >= '0' && c->ch <= '9') {
        width = (int64_t)(c->ch - '0');
        while (fmt_read(c)) {
            if (c->ch < '0' || c->ch > '9') break;
            if (width > (INT64_MAX - (int64_t)(c->ch - '0')) / 10) FMT_POS_FAIL(c, "ValueError", "width too big at position %lld");
            width = width * 10 + (int64_t)(c->ch - '0');
        }
    }

    if (c->ch == '.') {                                        /* precision */
        prec = 0;
        fmt_read(c);
        if (c->ch == '*') {
            int64_t v = fmt_star_int(c, false);
            if (v > INT32_MAX || v < INT32_MIN) FMT_ARG_FAIL(c, "OverflowError", "too big for precision");
            prec = v < 0 ? 0 : v;
            fmt_read(c);
        } else if (c->ch >= '0' && c->ch <= '9') {
            prec = (int64_t)(c->ch - '0');
            while (fmt_read(c)) {
                if (c->ch < '0' || c->ch > '9') break;
                if (prec > (INT32_MAX - (int64_t)(c->ch - '0')) / 10) FMT_POS_FAIL(c, "ValueError", "precision too big at position %lld");
                prec = prec * 10 + (int64_t)(c->ch - '0');
            }
        }
    }

    if (!c->eof && (c->ch == 'h' || c->ch == 'l' || c->ch == 'L')) fmt_read(c);   /* length modifiers are accepted and ignored */
    if (c->eof) FMT_POS_FAIL(c, "ValueError", "stray %% at position %lld");

    rt_val v = fmt_next_arg(c, true);
    if (rt_val_is_obj(v) && rt_cls_ops && c->ch != 's' && c->ch != 'r' && c->ch != 'a' && c->ch != 'b') v = rt_cls_ops->pl_self(v);      /* a number or character conversion of an instance that derives from int, float or str uses its value */
    rt_str str = RT_STR("");
    bool sign = false;
    char small[96], cbuf[4];
    char *heap = NULL;
    uint32_t sw = (c->bm && c->ch == 'b') ? (uint32_t)'s' : c->ch;         /* bytes: %b is %s */
    int conv = (int)sw;
    switch (sw) {
    case 's':
        if (c->bm) {
            const unsigned char *bp;
            int64_t bn;
            if (!by_flat(v, &bp, &bn)) {                                   /* a strided memoryview is gathered, as CPython does */
                rt_val dv;
                if (!by_dunder_bytes(v, &dv)) FMT_ARG_FAIL(c, "TypeError", "%%b requires a bytes-like object, or an object that implements __bytes__, not %s", tag_name(v));
                by_buf(dv, &bp, &bn);
            }
            str = (rt_str){ (const char *)bp, bn };
            break;
        }
        str = rt_val_is_str(v) ? *rt_val_str_ptr(v) : rt_val_to_str(v);
        break;
    case 'r':
        str = c->bm ? rt_val_ascii(v) : rt_val_repr(v);                      /* bytes: %r is %a */
        break;
    case 'a':
        str = rt_val_ascii(v);
        break;
    case 'i': case 'd': case 'u': case 'o': case 'x': case 'X': {
        bool octhex = c->ch == 'o' || c->ch == 'x' || c->ch == 'X';
        rt_int n = 0;
        bool big = false, bneg = false;
        rt_str bds = RT_STR("");
        if (rt_val_is_int(v) || rt_val_is_bool(v)) n = rt_val_i48(v);
        else if (rt_val_is_big(v)) big = true;
        else if (!octhex && rt_val_is_float(v)) {
            rt_pint pv = rt_ifrom_float(rt_val_flt(v));
            if (rt_val_is_big(pv)) { v = pv; big = true; }
            else n = rt_val_i48(pv);
        }
        else if (octhex) FMT_ARG_FAIL(c, "TypeError", "%%%c requires an integer, not %s", (char)c->ch, tag_name(v));
        else FMT_ARG_FAIL(c, "TypeError", "%%%c requires a real number, not %s", (char)c->ch, tag_name(v));
        if (big) {
            bneg = rt_val_big_ptr(v)->neg;
            bds = conv == 'o' ? rt_big_to_pow2(v, 3, false) : ((conv == 'x' || conv == 'X') ? rt_big_to_pow2(v, 4, conv == 'X') : rt_big_to_str(v));
            if (bds.len > 0 && bds.p[0] == '-') { bds.p++; bds.len--; }
        }
        size_t need = 40 + (size_t)(prec > 0 ? prec : 0) + (size_t)bds.len;
        char *buf = small;
        if (need > sizeof small) {
            buf = heap = malloc(need);
            if (!heap) rt_fail("MemoryError", "");
        }
        size_t len = big ? fmt_long_big(buf, bds, bneg, conv, (flags & FMT_ALT) != 0, prec) : fmt_long(buf, n, conv, (flags & FMT_ALT) != 0, prec);
        str = (rt_str){ buf, (int64_t)len };
        sign = true;
        break;
    }
    case 'e': case 'E': case 'f': case 'F': case 'g': case 'G': {
        double x;
        if (rt_val_is_float(v)) x = rt_val_flt(v);
        else if (rt_val_is_int(v) || rt_val_is_bool(v)) x = (double)rt_val_i48(v);
        else if (rt_val_is_big(v)) x = rt_big_to_double(v);
        else FMT_ARG_FAIL(c, "TypeError", "%%%c requires a real number, not %s", (char)c->ch, tag_name(v));
        str = fmt_double(x, conv, prec, (flags & FMT_ALT) != 0, small, sizeof small, &heap);
        sign = true;
        break;
    }
    case 'c': {
        uint32_t cp = 0;
        if (c->bm) {
            const unsigned char *bp;
            int64_t bn;
            if ((rt_val_is_bytes(v) || rt_val_is_bytearray(v)) && by_buf(v, &bp, &bn) && bn == 1) cbuf[0] = (char)bp[0];
            else if (BY_ISINT(v) && rt_val_i48(v) >= 0 && rt_val_i48(v) <= 255) cbuf[0] = (char)rt_val_i48(v);
            else if ((rt_val_is_bytes(v) || rt_val_is_bytearray(v)) && by_buf(v, &bp, &bn)) FMT_ARG_FAIL(c, "TypeError", "%%c requires an integer in range(256) or a single byte, not a %s object of length %lld", rt_val_is_bytes(v) ? "bytes" : "bytearray", (long long)bn);
            else if (BY_ISINT(v) || rt_val_is_big(v)) FMT_ARG_FAIL(c, "OverflowError", "%%c argument not in range(256)");
            else FMT_ARG_FAIL(c, "TypeError", "%%c requires an integer in range(256) or a single byte, not %s", tag_name(v));
            str = (rt_str){ cbuf, 1 };
            break;
        }
        if (rt_val_is_str(v)) {
            if (rt_str_len(*rt_val_str_ptr(v)) != 1) FMT_ARG_FAIL(c, "TypeError", "%%c requires an integer or a unicode character, not a string of length %lld", (long long)rt_str_len(*rt_val_str_ptr(v)));
            int k;
            cp = u8_decode((const unsigned char *)rt_val_str_ptr(v)->p, &k);
        } else if (rt_val_is_big(v)) {
            FMT_ARG_FAIL(c, "OverflowError", "%%c argument not in range(0x110000)");
        } else if (rt_val_is_int(v) || rt_val_is_bool(v)) {
            if (rt_val_i48(v) < 0 || rt_val_i48(v) > 0x10FFFF) FMT_ARG_FAIL(c, "OverflowError", "%%c argument not in range(0x110000)");
            cp = (uint32_t)rt_val_i48(v);
        } else {
            FMT_ARG_FAIL(c, "TypeError", "%%c requires an integer or a unicode character, not %s", tag_name(v));
        }
        str = (rt_str){ cbuf, (int64_t)u8_encode(cp, cbuf) };
        break;
    }
    default: {
        int k = c->ch < 0x80 ? 1 : c->ch < 0x800 ? 2 : c->ch < 0x10000 ? 3 : 4;
        int64_t idx = c->bm ? c->pos - 1 : rt_str_len((rt_str){ c->s, c->pos - k });
        long long at = (long long)idx, st = (long long)fmt_cpos(c, c->start);
        unsigned ch = c->ch;
        if (ch < 128 && (ch | 32u) >= 'a' && (ch | 32u) <= 'z') rt_fail_fmt("ValueError", "unsupported format %%%c at position %lld", (int)ch, st);
        if (ch == '\'') rt_fail_fmt("ValueError", "stray %% at position %lld or unexpected format character \"'\" at position %lld", st, at);
        if (ch >= 32 && ch < 127) rt_fail_fmt("ValueError", "stray %% at position %lld or unexpected format character '%c' at position %lld", st, (int)ch, at);
        if (c->bm) rt_fail_fmt("ValueError", "stray %% at position %lld or unexpected format character with code 0x%02x at position %lld", st, ch, at);
        if (cp_printable(ch)) {
            char u[8];
            u[u8_encode(ch, u)] = 0;
            rt_fail_fmt("ValueError", "stray %% at position %lld or unexpected format character '%s' (U+%04X) at position %lld", st, u, ch, at);
        }
        rt_fail_fmt("ValueError", "stray %% at position %lld or unexpected format character U+%04X at position %lld", st, ch, at);
    }
    }
    fmt_output(conv, str, sign, flags, width, prec, c->bm);
    free(heap);
}

static rt_str fmt_run(rt_str fmt, rt_val args, bool bm)
{
    fmt_ctx c;
    memset(&c, 0, sizeof c);
    c.s = fmt.p;
    c.n = fmt.len;
    if (rt_val_is_obj(args) && rt_cls_ops) (void)rt_cls_ops->pl_unwrap_tag(&args, RT_T_TUPLE);
    c.args = args;
    c.dict = rt_val_none();
    c.bm = bm;
    if (rt_val_is_tuple(args)) { c.arglen = rt_val_tuple_ptr(args)->len; c.argidx = 0; }
    else { c.arglen = -1; c.argidx = -2; }
    if (fmt_is_mapping(args) || (!bm && RT_BYTES_P(args))) { c.mapping = true; c.dict = args; }   /* a bytes is a mapping for a str format, not for a bytes one */
    size_t mark = g_sb.len;
    int64_t i = 0;
    while (i < fmt.len) {
        if (fmt.p[i] != '%') {
            int64_t j = i;
            while (j < fmt.len && fmt.p[j] != '%') j++;
            sb_put(fmt.p + i, (size_t)(j - i));
            i = j;
            continue;
        }
        c.pos = i + 1;
        c.start = i;
        c.eof = false;
        fmt_arg(&c);
        i = c.pos;
    }
    if (c.argidx < c.arglen && !c.mapping) {
        long long req = c.arglen < 0 ? 0 : (long long)c.argidx, got = c.arglen < 0 ? 1 : (long long)c.arglen;
        if (bm) rt_fail_fmt("TypeError", "not all arguments converted during bytes formatting (required %lld, got %lld)", req, got);
        rt_fail_fmt("TypeError", "not all arguments converted during string formatting (required %lld, got %lld)", req, got);
    }
    return sb_take(mark);
}

rt_str rt_str_format(rt_str fmt, rt_val args) { return fmt_run(fmt, args, false); }

rt_val rt_bytes_format(rt_val fmt, rt_val args)
{
    rt_str r = fmt_run((rt_str){ (const char *)rt_val_bytes_ptr(fmt)->p, rt_val_bytes_ptr(fmt)->len }, args, true);
    return by_new(by_rtag(fmt), (const unsigned char *)r.p, r.len);
}

#include "rt_format.inc"
