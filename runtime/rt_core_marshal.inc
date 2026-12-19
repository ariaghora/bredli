/* canopy runtime: native core `marshal` (CPython 3.15.3 Python/marshal.c).
 * Included by rt_core_marshal.c (and rt.c amalgamation). Decoupled via rt_reg_mod_marshal() so
 * programs that never import marshal or importlib link zero bytes of this translation unit.
 * Plain ISO C11 only: zero compiler extensions, warning-free under -std=c11 -pedantic-errors -Wall -Wextra -Werror. */

#include <limits.h>
#include <math.h>
#include <stddef.h>

#define MAR_VERSION 6
#define MAR_MAX_DEPTH 2000
#define MAR_FLAG_REF 0x80

enum {
    MAR_TYPE_NULL                 = '0',
    MAR_TYPE_NONE                 = 'N',
    MAR_TYPE_FALSE                = 'F',
    MAR_TYPE_TRUE                 = 'T',
    MAR_TYPE_STOPITER             = 'S',
    MAR_TYPE_ELLIPSIS             = '.',
    MAR_TYPE_INT                  = 'i',
    MAR_TYPE_INT64                = 'I',
    MAR_TYPE_FLOAT                = 'f',
    MAR_TYPE_BINARY_FLOAT         = 'g',
    MAR_TYPE_COMPLEX              = 'x',
    MAR_TYPE_BINARY_COMPLEX       = 'y',
    MAR_TYPE_LONG                 = 'l',
    MAR_TYPE_STRING               = 's',
    MAR_TYPE_INTERNED             = 't',
    MAR_TYPE_REF                  = 'r',
    MAR_TYPE_TUPLE                = '(',
    MAR_TYPE_LIST                 = '[',
    MAR_TYPE_DICT                 = '{',
    MAR_TYPE_CODE                 = 'c',
    MAR_TYPE_UNICODE              = 'u',
    MAR_TYPE_UNKNOWN              = '?',
    MAR_TYPE_SET                  = '<',
    MAR_TYPE_FROZENSET            = '>',
    MAR_TYPE_ASCII                = 'a',
    MAR_TYPE_ASCII_INTERNED       = 'A',
    MAR_TYPE_SMALL_TUPLE          = ')',
    MAR_TYPE_SHORT_ASCII          = 'z',
    MAR_TYPE_SHORT_ASCII_INTERNED = 'Z'
};

/* ---------- writer ---------- */

typedef struct {
    unsigned char *buf;
    int64_t len;
    int64_t cap;
    int version;
    int depth;
    int allow_code;
} mar_writer;

static void mar_w_reserve(mar_writer *w, int64_t add)
{
    if (w->len + add <= w->cap) return;
    int64_t nc = w->cap ? w->cap * 2 : 64;
    while (nc < w->len + add) nc *= 2;
    unsigned char *nb = (unsigned char *)rt_alloc_atomic((size_t)nc);
    if (w->len > 0 && w->buf) memcpy(nb, w->buf, (size_t)w->len);
    w->buf = nb;
    w->cap = nc;
}

static void mar_w_byte(mar_writer *w, unsigned char b)
{
    mar_w_reserve(w, 1);
    w->buf[w->len++] = b;
}

static void mar_w_bytes(mar_writer *w, const void *src, int64_t n)
{
    if (n <= 0) return;
    mar_w_reserve(w, n);
    memcpy(w->buf + w->len, src, (size_t)n);
    w->len += n;
}

static void mar_w_u16(mar_writer *w, uint16_t x)
{
    unsigned char b[2];
    b[0] = (unsigned char)(x & 0xFFu);
    b[1] = (unsigned char)((x >> 8) & 0xFFu);
    mar_w_bytes(w, b, 2);
}

static void mar_w_u32(mar_writer *w, uint32_t x)
{
    unsigned char b[4];
    b[0] = (unsigned char)(x & 0xFFu);
    b[1] = (unsigned char)((x >> 8) & 0xFFu);
    b[2] = (unsigned char)((x >> 16) & 0xFFu);
    b[3] = (unsigned char)((x >> 24) & 0xFFu);
    mar_w_bytes(w, b, 4);
}

static void mar_w_double_le(mar_writer *w, double d)
{
    uint64_t u;
    memcpy(&u, &d, 8);
    unsigned char b[8];
    for (int i = 0; i < 8; i++) b[i] = (unsigned char)((u >> (8 * i)) & 0xFFu);
    mar_w_bytes(w, b, 8);
}

static void mar_w_float_ascii(mar_writer *w, double d)
{
    char buf[64];
    int l = snprintf(buf, sizeof buf, "%.17g", d);
    if (l < 0) l = 0;
    if (l > 255) l = 255;
    mar_w_byte(w, (unsigned char)l);
    mar_w_bytes(w, buf, (int64_t)l);
}

static void mar_w_long_limbs(mar_writer *w, const uint32_t *limbs, int64_t nlimbs, int neg)
{
    /* Compute exact bit length */
    while (nlimbs > 0 && limbs[nlimbs - 1] == 0) nlimbs--;
    if (nlimbs == 0) {
        mar_w_byte(w, (unsigned char)MAR_TYPE_LONG);
        mar_w_u32(w, 0u);
        return;
    }
    uint32_t top = limbs[nlimbs - 1];
    int64_t top_bits = 0;
    while (top != 0) { top_bits++; top >>= 1; }
    int64_t total_bits = (nlimbs - 1) * 32 + top_bits;
    int64_t ndigits = (total_bits + 14) / 15;
    if (ndigits > INT32_MAX) rt_fail("OverflowError", "int too large to marshal");

    mar_w_byte(w, (unsigned char)MAR_TYPE_LONG);
    int32_t signed_n = neg ? -(int32_t)ndigits : (int32_t)ndigits;
    mar_w_u32(w, (uint32_t)signed_n);

    for (int64_t k = 0; k < ndigits; k++) {
        int64_t bitpos = k * 15;
        int64_t limb_i = bitpos / 32;
        int shift = (int)(bitpos % 32);
        uint32_t lo = (limb_i < nlimbs) ? (limbs[limb_i] >> shift) : 0u;
        uint32_t hi = 0u;
        if (shift > 17 && (limb_i + 1) < nlimbs) {
            hi = limbs[limb_i + 1] << (32 - shift);
        }
        uint16_t digit = (uint16_t)((lo | hi) & 0x7FFFu);
        mar_w_u16(w, digit);
    }
}

static int mar_str_is_ascii(const char *s, int64_t len)
{
    for (int64_t i = 0; i < len; i++) {
        if ((unsigned char)s[i] >= 0x80u) return 0;
    }
    return 1;
}

static void mar_w_object(mar_writer *w, rt_val v)
{
    if (++w->depth > MAR_MAX_DEPTH) {
        rt_fail("ValueError", "Maximum marshal depth exceeded");
    }

    switch (rt_val_tag(v)) {
    case RT_T_NONE:
        mar_w_byte(w, (unsigned char)MAR_TYPE_NONE);
        break;
    case RT_T_BOOL:
        mar_w_byte(w, (unsigned char)(rt_val_i48(v) ? MAR_TYPE_TRUE : MAR_TYPE_FALSE));
        break;
    case RT_T_INT: {
        int64_t x = rt_val_i48(v);
        if (x >= INT32_MIN && x <= INT32_MAX) {
            mar_w_byte(w, (unsigned char)MAR_TYPE_INT);
            mar_w_u32(w, (uint32_t)(int32_t)x);
        } else {
            int neg = x < 0;
            uint64_t mag = neg ? ((uint64_t)(-(x + 1)) + 1u) : (uint64_t)x;
            uint32_t limbs[2];
            limbs[0] = (uint32_t)(mag & UINT32_C(0xFFFFFFFF));
            limbs[1] = (uint32_t)(mag >> 32);
            mar_w_long_limbs(w, limbs, limbs[1] ? 2 : 1, neg);
        }
        break;
    }
    case RT_T_BIG: {
        mar_w_long_limbs(w, rt_val_big_ptr(v)->d, rt_val_big_ptr(v)->n, rt_val_big_ptr(v)->neg);
        break;
    }
    case RT_T_FLOAT: {
        if (w->version > 1) {
            mar_w_byte(w, (unsigned char)MAR_TYPE_BINARY_FLOAT);
            mar_w_double_le(w, rt_val_flt(v));
        } else {
            mar_w_byte(w, (unsigned char)MAR_TYPE_FLOAT);
            mar_w_float_ascii(w, rt_val_flt(v));
        }
        break;
    }
    case RT_T_COMPLEX: {
        if (w->version > 1) {
            mar_w_byte(w, (unsigned char)MAR_TYPE_BINARY_COMPLEX);
            mar_w_double_le(w, rt_val_complex_ptr(v)->re);
            mar_w_double_le(w, rt_val_complex_ptr(v)->im);
        } else {
            mar_w_byte(w, (unsigned char)MAR_TYPE_COMPLEX);
            mar_w_float_ascii(w, rt_val_complex_ptr(v)->re);
            mar_w_float_ascii(w, rt_val_complex_ptr(v)->im);
        }
        break;
    }
    case RT_T_BYTES:
    case RT_T_BYTEARRAY:
    case RT_T_MEMVIEW: {
        int64_t blen = rt_val_bytes_ptr(v)->len;
        if (blen > INT32_MAX) rt_fail("ValueError", "bytes too large to marshal");
        mar_w_byte(w, (unsigned char)MAR_TYPE_STRING);
        mar_w_u32(w, (uint32_t)blen);
        if (by_strided(v)) {
            for (int64_t i = 0; i < blen; i++) {
                mar_w_byte(w, rt_val_bytes_ptr(v)->p[i * rt_val_bytes_ptr(v)->stride]);
            }
        } else {
            mar_w_bytes(w, rt_val_bytes_ptr(v)->p, blen);
        }
        break;
    }
    case RT_T_STR: {
        const char *p = rt_val_str_ptr(v)->p ? rt_val_str_ptr(v)->p : "";
        int64_t len = rt_val_str_ptr(v)->len;
        if (len > INT32_MAX) rt_fail("ValueError", "str too large to marshal");
        if (w->version >= 3 && mar_str_is_ascii(p, len)) {
            if (len < 256) {
                mar_w_byte(w, (unsigned char)MAR_TYPE_SHORT_ASCII);
                mar_w_byte(w, (unsigned char)len);
            } else {
                mar_w_byte(w, (unsigned char)MAR_TYPE_ASCII);
                mar_w_u32(w, (uint32_t)len);
            }
        } else {
            mar_w_byte(w, (unsigned char)MAR_TYPE_UNICODE);
            mar_w_u32(w, (uint32_t)len);
        }
        mar_w_bytes(w, p, len);
        break;
    }
    case RT_T_TUPLE: {
        int64_t len = rt_val_tuple_ptr(v)->len;
        if (len > INT32_MAX) rt_fail("ValueError", "tuple too large to marshal");
        if (w->version >= 4 && len < 256) {
            mar_w_byte(w, (unsigned char)MAR_TYPE_SMALL_TUPLE);
            mar_w_byte(w, (unsigned char)len);
        } else {
            mar_w_byte(w, (unsigned char)MAR_TYPE_TUPLE);
            mar_w_u32(w, (uint32_t)len);
        }
        for (int64_t i = 0; i < len; i++) {
            mar_w_object(w, rt_val_tuple_ptr(v)->items[i]);
        }
        break;
    }
    case RT_T_LIST: {
        int64_t len = rt_val_list_ptr(v)->len;
        if (len > INT32_MAX) rt_fail("ValueError", "list too large to marshal");
        mar_w_byte(w, (unsigned char)MAR_TYPE_LIST);
        mar_w_u32(w, (uint32_t)len);
        for (int64_t i = 0; i < len; i++) {
            mar_w_object(w, rt_list_get(rt_val_list_ptr(v), i));
        }
        break;
    }
    case RT_T_DICT: {
        mar_w_byte(w, (unsigned char)MAR_TYPE_DICT);
        rt_dict *d = rt_val_dict_ptr(v);
        for (int64_t i = 0; i < d->nent; i++) {
            if (rt_val_is_dummy(d->ent[i].key)) continue;
            mar_w_object(w, d->ent[i].key);
            mar_w_object(w, d->ent[i].value);
        }
        mar_w_byte(w, (unsigned char)MAR_TYPE_NULL);
        break;
    }
    case RT_T_SET: {
        rt_set *st = rt_val_set_ptr(v);
        int64_t len = st->used;
        if (len > INT32_MAX) rt_fail("ValueError", "set too large to marshal");
        mar_w_byte(w, (unsigned char)(st->frozen ? MAR_TYPE_FROZENSET : MAR_TYPE_SET));
        mar_w_u32(w, (uint32_t)len);
        rt_iter it = rt_set_iter(st);
        rt_val item;
        while (rt_set_iter_next(&it, &item)) {
            mar_w_object(w, item);
        }
        break;
    }
    case RT_T_CLASS: {
        if (rt_val_class_ptr(v) == &rt_exc_StopIteration) {
            mar_w_byte(w, (unsigned char)MAR_TYPE_STOPITER);
            break;
        }
        rt_fail("ValueError", "unmarshallable object");
    }
    case RT_T_OBJ: {
        if (rt_is_ellipsis(v)) {
            mar_w_byte(w, (unsigned char)MAR_TYPE_ELLIPSIS);
            break;
        }
        if (rt_val_obj_ptr(v)->cls == &rt_type_code) {
            if (!w->allow_code) rt_fail("ValueError", "marshalling code objects is disallowed");
            rt_fail("ValueError", "unmarshallable object");
        }
        rt_fail("ValueError", "unmarshallable object");
    }
    default:
        rt_fail("ValueError", "unmarshallable object");
    }

    w->depth--;
}

/* ---------- reader ---------- */

typedef struct {
    const unsigned char *buf;
    int64_t len;
    int64_t pos;
    int from_file;
    rt_val read_fn;
    rt_val *refs;
    int64_t nrefs;
    int64_t caprefs;
    int depth;
    int allow_code;
} mar_reader;

static void mar_r_read_exact(mar_reader *r, unsigned char *dst, int64_t n)
{
    if (n <= 0) return;
    if (!r->from_file) {
        if (n > r->len - r->pos) rt_fail("EOFError", "marshal data too short");
        memcpy(dst, r->buf + r->pos, (size_t)n);
        r->pos += n;
        return;
    }
    rt_val nv = rt_val_int(n);
    rt_val data = rt_val_call(r->read_fn, &nv, 1);
    if (!RT_BYTESLIKE_P(data)) {
        rt_fail_fmt("TypeError", "f.read() returned not bytes, got '%s'", tag_name(data));
    }
    if (rt_val_bytes_ptr(data)->len < n) {
        rt_fail("EOFError", "EOF read where object expected");
    }
    memcpy(dst, rt_val_bytes_ptr(data)->p, (size_t)n);
}

static unsigned char mar_r_byte(mar_reader *r)
{
    unsigned char b = 0;
    mar_r_read_exact(r, &b, 1);
    return b;
}

static uint16_t mar_r_u16(mar_reader *r)
{
    unsigned char b[2];
    mar_r_read_exact(r, b, 2);
    return (uint16_t)((uint16_t)b[0] | ((uint16_t)b[1] << 8));
}

static uint32_t mar_r_u32(mar_reader *r)
{
    unsigned char b[4];
    mar_r_read_exact(r, b, 4);
    return (uint32_t)b[0] | ((uint32_t)b[1] << 8) | ((uint32_t)b[2] << 16) | ((uint32_t)b[3] << 24);
}

static int64_t mar_r_i64(mar_reader *r)
{
    unsigned char b[8];
    mar_r_read_exact(r, b, 8);
    uint64_t u = 0;
    for (int i = 0; i < 8; i++) u |= ((uint64_t)b[i] << (8 * i));
    int64_t x;
    memcpy(&x, &u, 8);
    return x;
}

static double mar_r_double_le(mar_reader *r)
{
    unsigned char b[8];
    mar_r_read_exact(r, b, 8);
    uint64_t u = 0;
    for (int i = 0; i < 8; i++) u |= ((uint64_t)b[i] << (8 * i));
    double d;
    memcpy(&d, &u, 8);
    return d;
}

static double mar_r_float_ascii(mar_reader *r)
{
    unsigned char l = mar_r_byte(r);
    char buf[256];
    mar_r_read_exact(r, (unsigned char *)buf, (int64_t)l);
    buf[l] = '\0';
    return strtod(buf, NULL);
}

static int64_t mar_r_ref_reserve(mar_reader *r)
{
    if (r->nrefs >= r->caprefs) {
        int64_t nc = r->caprefs ? r->caprefs * 2 : 16;
        rt_val *nr = (rt_val *)rt_alloc((size_t)nc * sizeof(rt_val));
        if (r->nrefs > 0 && r->refs) memcpy(nr, r->refs, (size_t)r->nrefs * sizeof(rt_val));
        r->refs = nr;
        r->caprefs = nc;
    }
    int64_t idx = r->nrefs++;
    r->refs[idx] = rt_val_none();
    return idx;
}

static rt_val mar_r_object(mar_reader *r, int allow_null)
{
    if (++r->depth > MAR_MAX_DEPTH) {
        rt_fail("ValueError", "recursion limit exceeded in marshal.loads");
    }
    unsigned char code = mar_r_byte(r);
    int flag = (code & MAR_FLAG_REF) != 0;
    int type = (int)(code & 0x7Fu);
    rt_val res = rt_val_none();

    switch (type) {
    case MAR_TYPE_NULL:
        if (allow_null) {
            r->depth--;
            res = rt_val_dummy();
            return res;
        }
        rt_fail("ValueError", "bad marshal data (NULL)");
    case MAR_TYPE_NONE:
        res = rt_val_none();
        break;
    case MAR_TYPE_FALSE:
        res = rt_val_bool(false);
        break;
    case MAR_TYPE_TRUE:
        res = rt_val_bool(true);
        break;
    case MAR_TYPE_STOPITER:
        res = rt_val_class(&rt_exc_StopIteration);
        break;
    case MAR_TYPE_ELLIPSIS:
        res = rt_ellipsis();
        break;
    case MAR_TYPE_INT: {
        int32_t x = (int32_t)mar_r_u32(r);
        res = rt_val_int((int64_t)x);
        if (flag) { int64_t idx = mar_r_ref_reserve(r); r->refs[idx] = res; }
        break;
    }
    case MAR_TYPE_INT64: {
        int64_t x = mar_r_i64(r);
        res = rt_val_int(x);
        if (flag) { int64_t idx = mar_r_ref_reserve(r); r->refs[idx] = res; }
        break;
    }
    case MAR_TYPE_LONG: {
        int32_t n_signed = (int32_t)mar_r_u32(r);
        int neg = n_signed < 0;
        int64_t nd = neg ? -(int64_t)n_signed : (int64_t)n_signed;
        if (nd == 0) {
            res = rt_val_int(0);
        } else {
            uint16_t *digs = (uint16_t *)rt_alloc_atomic((size_t)nd * sizeof(uint16_t));
            for (int64_t i = 0; i < nd; i++) {
                uint16_t d = mar_r_u16(r);
                if (d >= 32768u) rt_fail("ValueError", "bad marshal data (digit out of range in long)");
                digs[i] = d;
            }
            rt_val acc = rt_val_int(0);
            rt_val sh = rt_val_int(15);
            for (int64_t i = nd - 1; i >= 0; i--) {
                acc = rt_big_shl(acc, sh);
                acc = rt_big_add(acc, rt_val_int((int64_t)digs[i]));
            }
            res = neg ? rt_big_neg(acc) : acc;
        }
        if (flag) { int64_t idx = mar_r_ref_reserve(r); r->refs[idx] = res; }
        break;
    }
    case MAR_TYPE_FLOAT: {
        res = rt_val_float(mar_r_float_ascii(r));
        if (flag) { int64_t idx = mar_r_ref_reserve(r); r->refs[idx] = res; }
        break;
    }
    case MAR_TYPE_BINARY_FLOAT: {
        res = rt_val_float(mar_r_double_le(r));
        if (flag) { int64_t idx = mar_r_ref_reserve(r); r->refs[idx] = res; }
        break;
    }
    case MAR_TYPE_COMPLEX: {
        double re = mar_r_float_ascii(r);
        double im = mar_r_float_ascii(r);
        res = rt_val_complex(re, im);
        if (flag) { int64_t idx = mar_r_ref_reserve(r); r->refs[idx] = res; }
        break;
    }
    case MAR_TYPE_BINARY_COMPLEX: {
        double re = mar_r_double_le(r);
        double im = mar_r_double_le(r);
        res = rt_val_complex(re, im);
        if (flag) { int64_t idx = mar_r_ref_reserve(r); r->refs[idx] = res; }
        break;
    }
    case MAR_TYPE_STRING: {
        int32_t slen = (int32_t)mar_r_u32(r);
        if (slen < 0) rt_fail("ValueError", "bad marshal data (string size out of range)");
        unsigned char *tmp = slen > 0 ? (unsigned char *)rt_alloc_atomic((size_t)slen) : NULL;
        if (slen > 0) mar_r_read_exact(r, tmp, (int64_t)slen);
        res = rt_bytes_from(tmp ? (const void *)tmp : "", (int64_t)slen);
        if (flag) { int64_t idx = mar_r_ref_reserve(r); r->refs[idx] = res; }
        break;
    }
    case MAR_TYPE_INTERNED:
    case MAR_TYPE_UNICODE:
    case MAR_TYPE_ASCII:
    case MAR_TYPE_ASCII_INTERNED: {
        int32_t slen = (int32_t)mar_r_u32(r);
        if (slen < 0) rt_fail("ValueError", "bad marshal data (string size out of range)");
        char *tmp = slen > 0 ? (char *)rt_alloc_atomic((size_t)slen + 1) : "";
        if (slen > 0) {
            mar_r_read_exact(r, (unsigned char *)tmp, (int64_t)slen);
            tmp[slen] = '\0';
        }
        res = rt_val_str(make_str(tmp, (int64_t)slen));
        if (flag) { int64_t idx = mar_r_ref_reserve(r); r->refs[idx] = res; }
        break;
    }
    case MAR_TYPE_SHORT_ASCII:
    case MAR_TYPE_SHORT_ASCII_INTERNED: {
        int64_t slen = (int64_t)mar_r_byte(r);
        char *tmp = slen > 0 ? (char *)rt_alloc_atomic((size_t)slen + 1) : "";
        if (slen > 0) {
            mar_r_read_exact(r, (unsigned char *)tmp, slen);
            tmp[slen] = '\0';
        }
        res = rt_val_str(make_str(tmp, slen));
        if (flag) { int64_t idx = mar_r_ref_reserve(r); r->refs[idx] = res; }
        break;
    }
    case MAR_TYPE_SMALL_TUPLE:
    case MAR_TYPE_TUPLE: {
        int64_t tlen = (type == MAR_TYPE_SMALL_TUPLE) ? (int64_t)mar_r_byte(r) : (int64_t)(int32_t)mar_r_u32(r);
        if (tlen < 0) rt_fail("ValueError", "bad marshal data (tuple size out of range)");
        int64_t ridx = flag ? mar_r_ref_reserve(r) : -1;
        rt_tuple *t = rt_tuple_new(tlen);
        res = rt_val_tuple(t);
        if (ridx >= 0) r->refs[ridx] = res;
        for (int64_t i = 0; i < tlen; i++) {
            t->items[i] = mar_r_object(r, 0);
        }
        break;
    }
    case MAR_TYPE_LIST: {
        int32_t llen = (int32_t)mar_r_u32(r);
        if (llen < 0) rt_fail("ValueError", "bad marshal data (list size out of range)");
        int64_t ridx = flag ? mar_r_ref_reserve(r) : -1;
        rt_list *l = rt_list_new();
        res = rt_val_list(l);
        if (ridx >= 0) r->refs[ridx] = res;
        for (int64_t i = 0; i < (int64_t)llen; i++) {
            rt_list_append(l, mar_r_object(r, 0));
        }
        break;
    }
    case MAR_TYPE_DICT: {
        int64_t ridx = flag ? mar_r_ref_reserve(r) : -1;
        rt_dict *d = rt_dict_new();
        res = rt_val_dict(d);
        if (ridx >= 0) r->refs[ridx] = res;
        for (;;) {
            rt_val k = mar_r_object(r, 1);
            if (rt_val_is_dummy(k)) break;
            rt_val val = mar_r_object(r, 0);
            rt_dict_set(d, k, val);
        }
        break;
    }
    case MAR_TYPE_SET:
    case MAR_TYPE_FROZENSET: {
        int32_t slen = (int32_t)mar_r_u32(r);
        if (slen < 0) rt_fail("ValueError", "bad marshal data (set size out of range)");
        int64_t ridx = flag ? mar_r_ref_reserve(r) : -1;
        int frozen = (type == MAR_TYPE_FROZENSET);
        rt_val s = rt_set_empty(0);
        if (ridx >= 0 && !frozen) r->refs[ridx] = s;
        for (int64_t i = 0; i < (int64_t)slen; i++) {
            rt_set_add(rt_val_set_ptr(s), mar_r_object(r, 0));
        }
        if (frozen) rt_val_set_ptr(s)->frozen = 1;
        res = s;
        if (ridx >= 0) r->refs[ridx] = res;
        break;
    }
    case MAR_TYPE_REF: {
        uint32_t idx = mar_r_u32(r);
        if ((int64_t)idx >= r->nrefs) {
            rt_fail("ValueError", "bad marshal data (invalid reference)");
        }
        res = r->refs[idx];
        break;
    }
    case MAR_TYPE_CODE: {
        if (!r->allow_code) {
            rt_fail("ValueError", "unmarshalling code objects is disallowed");
        }
        rt_fail("ValueError", "bad marshal data (unsupported code object)");
    }
    default:
        rt_fail_fmt("ValueError", "bad marshal data (unknown type code %d)", type);
    }

    r->depth--;
    return res;
}

/* ---------- public API ---------- */

static rt_val mar_dumps(rt_val *a, int64_t n)
{
    if (n < 1 || n > 3) rt_fail_fmt("TypeError", "dumps() takes 1 or 2 positional arguments (%lld given)", (long long)n);
    int version = MAR_VERSION;
    if (n >= 2 && !rt_val_is_dummy(a[1])) version = (int)tm_int_arg(a[1]);
    int allow_code = 1;
    if (n >= 3 && !rt_val_is_dummy(a[2])) allow_code = rt_val_truthy(a[2]);

    mar_writer w;
    memset(&w, 0, sizeof w);
    w.version = version;
    w.allow_code = allow_code;
    mar_w_object(&w, a[0]);
    return rt_bytes_from(w.buf ? (const void *)w.buf : "", w.len);
}

static rt_val mar_loads(rt_val *a, int64_t n)
{
    if (n < 1 || n > 2) rt_fail_fmt("TypeError", "loads() takes 1 positional argument (%lld given)", (long long)n);
    if (!RT_BYTESLIKE_P(a[0])) {
        rt_fail_fmt("TypeError", "a bytes-like object is required, not '%s'", tag_name(a[0]));
    }
    int allow_code = 1;
    if (n >= 2 && !rt_val_is_dummy(a[1])) allow_code = rt_val_truthy(a[1]);

    mar_reader r;
    memset(&r, 0, sizeof r);
    r.allow_code = allow_code;
    if (by_strided(a[0])) {
        int64_t blen = rt_val_bytes_ptr(a[0])->len;
        unsigned char *tmp = blen > 0 ? (unsigned char *)rt_alloc_atomic((size_t)blen) : NULL;
        for (int64_t i = 0; i < blen; i++) tmp[i] = rt_val_bytes_ptr(a[0])->p[i * rt_val_bytes_ptr(a[0])->stride];
        r.buf = tmp;
        r.len = blen;
    } else {
        r.buf = rt_val_bytes_ptr(a[0])->p;
        r.len = rt_val_bytes_ptr(a[0])->len;
    }
    return mar_r_object(&r, 0);
}

static rt_val mar_dump(rt_val *a, int64_t n)
{
    if (n < 2 || n > 4) rt_fail_fmt("TypeError", "dump() takes 2 or 3 positional arguments (%lld given)", (long long)n);
    int version = MAR_VERSION;
    if (n >= 3 && !rt_val_is_dummy(a[2])) version = (int)tm_int_arg(a[2]);
    int allow_code = 1;
    if (n >= 4 && !rt_val_is_dummy(a[3])) allow_code = rt_val_truthy(a[3]);

    rt_val write_fn = rt_val_getattr(a[1], rt_name_c("write"));
    mar_writer w;
    memset(&w, 0, sizeof w);
    w.version = version;
    w.allow_code = allow_code;
    mar_w_object(&w, a[0]);
    rt_val data = rt_bytes_from(w.buf ? (const void *)w.buf : "", w.len);
    (void)rt_val_call(write_fn, &data, 1);
    return rt_val_none();
}

static rt_val mar_load(rt_val *a, int64_t n)
{
    if (n < 1 || n > 2) rt_fail_fmt("TypeError", "load() takes 1 positional argument (%lld given)", (long long)n);
    int allow_code = 1;
    if (n >= 2 && !rt_val_is_dummy(a[1])) allow_code = rt_val_truthy(a[1]);

    rt_val read_fn = rt_val_getattr(a[0], rt_name_c("read"));
    mar_reader r;
    memset(&r, 0, sizeof r);
    r.from_file = 1;
    r.read_fn = read_fn;
    r.allow_code = allow_code;
    return mar_r_object(&r, 0);
}

static const char *const mar_dumps_pnames[] = { "value", "version", "allow_code" };
static rt_val mar_dumps_defaults[] = { RT_VAL_INT_INIT(MAR_VERSION) };
static const uint8_t mar_kwdef1[] = { 1 };
static const rt_sig mar_dumps_sig = { .nposonly = 2, .nkwonly = 1, .kwhasdef = mar_kwdef1 };
static rt_func marf_dumps = {
    .fn = mar_dumps, .name = "dumps", .nparams = 2, .ndefaults = 1,
    .defaults = mar_dumps_defaults, .pnames = mar_dumps_pnames, .sig = &mar_dumps_sig,
};

static const char *const mar_loads_pnames[] = { "bytes", "allow_code" };
static const rt_sig mar_loads_sig = { .nposonly = 1, .nkwonly = 1, .kwhasdef = mar_kwdef1 };
static rt_func marf_loads = {
    .fn = mar_loads, .name = "loads", .nparams = 1, .ndefaults = 0,
    .defaults = NULL, .pnames = mar_loads_pnames, .sig = &mar_loads_sig,
};

static const char *const mar_dump_pnames[] = { "value", "file", "version", "allow_code" };
static rt_val mar_dump_defaults[] = { RT_VAL_INT_INIT(MAR_VERSION) };
static const rt_sig mar_dump_sig = { .nposonly = 3, .nkwonly = 1, .kwhasdef = mar_kwdef1 };
static rt_func marf_dump = {
    .fn = mar_dump, .name = "dump", .nparams = 3, .ndefaults = 1,
    .defaults = mar_dump_defaults, .pnames = mar_dump_pnames, .sig = &mar_dump_sig,
};

static const char *const mar_load_pnames[] = { "file", "allow_code" };
static const rt_sig mar_load_sig = { .nposonly = 1, .nkwonly = 1, .kwhasdef = mar_kwdef1 };
static rt_func marf_load = {
    .fn = mar_load, .name = "load", .nparams = 1, .ndefaults = 0,
    .defaults = NULL, .pnames = mar_load_pnames, .sig = &mar_load_sig,
};

static void nm_build_marshal(rt_obj *m)
{
    nm_set(m, "dumps", sys_func_val(&marf_dumps));
    nm_set(m, "loads", sys_func_val(&marf_loads));
    nm_set(m, "dump", sys_func_val(&marf_dump));
    nm_set(m, "load", sys_func_val(&marf_load));
    nm_set(m, "version", rt_val_int(MAR_VERSION));
}

void rt_reg_mod_marshal(void) { rt_native_register("marshal", nm_build_marshal); }
