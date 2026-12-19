/* canopy runtime: native core `array` (CPython 3.15.3 Modules/arraymodule.c).
 * Included by rt_core_array.c (and rt.c amalgamation). Decoupled via rt_reg_mod_array() so
 * programs that never import array link zero bytes of this translation unit.
 * Plain ISO C11 only: zero compiler extensions, warning-free under -std=c11 -pedantic-errors -Wall -Wextra -Werror. */

#include <limits.h>
#include <math.h>
#include <stddef.h>

typedef enum {
    ARR_TC_b = 0,
    ARR_TC_B,
    ARR_TC_u,
    ARR_TC_w,
    ARR_TC_h,
    ARR_TC_H,
    ARR_TC_i,
    ARR_TC_I,
    ARR_TC_l,
    ARR_TC_L,
    ARR_TC_q,
    ARR_TC_Q,
    ARR_TC_e,
    ARR_TC_f,
    ARR_TC_d,
    ARR_TC_Zf,
    ARR_TC_Zd,
    ARR_TC_COUNT
} arr_tc_id;

typedef struct {
    const char *code;
    int64_t itemsize;
    int is_unicode;
    int swap_unit; /* size of each scalar to byteswap (e.g. 4 for Zf, 8 for Zd) */
} arr_tc_desc;

static const arr_tc_desc arr_tcs[ARR_TC_COUNT] = {
    { "b",  (int64_t)sizeof(signed char),        0, (int)sizeof(signed char) },
    { "B",  (int64_t)sizeof(unsigned char),      0, (int)sizeof(unsigned char) },
    { "u",  (int64_t)sizeof(uint32_t),           1, (int)sizeof(uint32_t) },
    { "w",  (int64_t)sizeof(uint32_t),           1, (int)sizeof(uint32_t) },
    { "h",  (int64_t)sizeof(short),              0, (int)sizeof(short) },
    { "H",  (int64_t)sizeof(unsigned short),     0, (int)sizeof(unsigned short) },
    { "i",  (int64_t)sizeof(int),                0, (int)sizeof(int) },
    { "I",  (int64_t)sizeof(unsigned int),       0, (int)sizeof(unsigned int) },
    { "l",  (int64_t)sizeof(long),               0, (int)sizeof(long) },
    { "L",  (int64_t)sizeof(unsigned long),      0, (int)sizeof(unsigned long) },
    { "q",  (int64_t)sizeof(long long),          0, (int)sizeof(long long) },
    { "Q",  (int64_t)sizeof(unsigned long long), 0, (int)sizeof(unsigned long long) },
    { "e",  2,                                   0, 2 },
    { "f",  (int64_t)sizeof(float),              0, (int)sizeof(float) },
    { "d",  (int64_t)sizeof(double),             0, (int)sizeof(double) },
    { "Zf", (int64_t)(2 * sizeof(float)),        0, (int)sizeof(float) },
    { "Zd", (int64_t)(2 * sizeof(double)),       0, (int)sizeof(double) },
};

typedef struct rt_array_obj {
    rt_obj hdr;
    unsigned char *data;
    int64_t len;
    int64_t cap;
    int tc;
} rt_array_obj;

typedef struct rt_arr_iter {
    rt_obj hdr;
    rt_array_obj *arr;
    int64_t index;
} rt_arr_iter;

static rt_class arr_class;
static rt_class arr_iter_class;
static int arr_classes_ready;

static void arr_init_classes(void);

static int arr_find_tc(const char *s, int64_t len)
{
    for (int i = 0; i < ARR_TC_COUNT; i++) {
        size_t clen = strlen(arr_tcs[i].code);
        if ((int64_t)clen == len && memcmp(s, arr_tcs[i].code, clen) == 0) return i;
    }
    return -1;
}

static rt_array_obj *arr_self(rt_val *a, int64_t n, const char *meth)
{
    if (n < 1 || !rt_val_is_obj(a[0]) || !rt_class_is_subclass(rt_val_obj_ptr(a[0])->cls, &arr_class)) {
        rt_fail_fmt("TypeError", "descriptor '%s' requires an 'array.array' object", meth);
    }
    return (rt_array_obj *)rt_val_obj_ptr(a[0]);
}

static bool arr_is_array(rt_val v)
{
    return rt_val_is_obj(v) && rt_class_is_subclass(rt_val_obj_ptr(v)->cls, &arr_class);
}

static rt_array_obj *arr_alloc_new(int tc, int64_t cap)
{
    arr_init_classes();
    rt_array_obj *r = (rt_array_obj *)rt_obj_new(&arr_class, sizeof(rt_array_obj));
    r->tc = tc;
    r->len = 0;
    r->cap = 0;
    r->data = NULL;
    if (cap > 0) {
        int64_t isz = arr_tcs[tc].itemsize;
        if (cap > INT64_MAX / isz) rt_fail("MemoryError", "array too large");
        r->data = (unsigned char *)rt_alloc_atomic((size_t)(cap * isz));
        r->cap = cap;
    }
    return r;
}

static void arr_reserve(rt_array_obj *a, int64_t need)
{
    if (need <= a->cap) return;
    int64_t isz = arr_tcs[a->tc].itemsize;
    int64_t nc = a->cap ? a->cap : 8;
    while (nc < need) {
        if (nc > INT64_MAX / 2) { nc = need; break; }
        nc *= 2;
    }
    if (nc > INT64_MAX / isz) rt_fail("MemoryError", "array too large");
    unsigned char *nb = (unsigned char *)rt_alloc_atomic((size_t)(nc * isz));
    if (a->len > 0 && a->data) {
        memcpy(nb, a->data, (size_t)(a->len * isz));
    }
    a->data = nb;
    a->cap = nc;
}

/* ---------- IEEE-754 binary16 (half float) ---------- */

static uint16_t arr_double_to_half(double d)
{
    uint64_t u;
    memcpy(&u, &d, 8);
    uint16_t sign = (uint16_t)((u >> 48) & 0x8000u);
    int exp = (int)((u >> 52) & 0x7FFu);
    uint64_t frac = u & UINT64_C(0x000FFFFFFFFFFFFF);

    if (exp == 0x7FF) {
        if (frac == 0) return (uint16_t)(sign | 0x7C00u);
        return (uint16_t)(sign | 0x7E00u | (uint16_t)(frac >> 42));
    }
    if (exp == 0) return sign;

    int e = exp - 1023;
    if (e > 15) rt_fail("OverflowError", "float too large to pack with e format");

    uint64_t sig = (UINT64_C(1) << 52) | frac;
    if (e >= -14) {
        uint64_t mant = sig >> 42;
        uint64_t rem = sig & ((UINT64_C(1) << 42) - 1);
        uint64_t half_bit = UINT64_C(1) << 41;
        if (rem > half_bit || (rem == half_bit && (mant & 1u))) mant++;
        int hexp = e + 15;
        if (mant == 0x800u) {
            mant = 0x400u;
            hexp++;
        }
        if (hexp >= 31) rt_fail("OverflowError", "float too large to pack with e format");
        return (uint16_t)(sign | ((unsigned)hexp << 10) | (unsigned)(mant & 0x3FFu));
    }
    if (e >= -25) {
        int shift = -14 - e + 42;
        uint64_t mant = sig >> shift;
        uint64_t rem = sig & ((UINT64_C(1) << shift) - 1);
        uint64_t half_bit = UINT64_C(1) << (shift - 1);
        if (rem > half_bit || (rem == half_bit && (mant & 1u))) mant++;
        return (uint16_t)(sign | (uint16_t)mant);
    }
    return sign;
}

static double arr_half_to_double(uint16_t h)
{
    uint64_t sign = (uint64_t)(h & 0x8000u) << 48;
    int exp = (int)((h >> 10) & 0x1Fu);
    uint64_t frac = (uint64_t)(h & 0x03FFu);
    uint64_t u;
    if (exp == 0) {
        if (frac == 0) {
            u = sign;
        } else {
            int e = -14;
            while ((frac & 0x0400u) == 0) {
                frac <<= 1;
                e--;
            }
            frac &= 0x03FFu;
            u = sign | ((uint64_t)(e + 1023) << 52) | (frac << 42);
        }
    } else if (exp == 31) {
        u = sign | (UINT64_C(0x7FF) << 52) | (frac << 42);
    } else {
        u = sign | ((uint64_t)(exp - 15 + 1023) << 52) | (frac << 42);
    }
    double d;
    memcpy(&d, &u, 8);
    return d;
}

/* ---------- UTF-8 helpers for 'u' / 'w' ---------- */

static int64_t arr_utf8_encode_cp(uint32_t cp, char *out)
{
    if (cp < 0x80u) {
        out[0] = (char)cp;
        return 1;
    } else if (cp < 0x800u) {
        out[0] = (char)(0xC0u | (cp >> 6));
        out[1] = (char)(0x80u | (cp & 0x3Fu));
        return 2;
    } else if (cp < 0x10000u) {
        out[0] = (char)(0xE0u | (cp >> 12));
        out[1] = (char)(0x80u | ((cp >> 6) & 0x3Fu));
        out[2] = (char)(0x80u | (cp & 0x3Fu));
        return 3;
    } else {
        out[0] = (char)(0xF0u | (cp >> 18));
        out[1] = (char)(0x80u | ((cp >> 12) & 0x3Fu));
        out[2] = (char)(0x80u | ((cp >> 6) & 0x3Fu));
        out[3] = (char)(0x80u | (cp & 0x3Fu));
        return 4;
    }
}

static uint32_t arr_utf8_decode_one(const unsigned char *s, int64_t avail, int64_t *used)
{
    unsigned char c = s[0];
    if (c < 0x80u) { *used = 1; return (uint32_t)c; }
    if ((c & 0xE0u) == 0xC0u && avail >= 2) {
        *used = 2;
        return ((uint32_t)(c & 0x1Fu) << 6) | (uint32_t)(s[1] & 0x3Fu);
    }
    if ((c & 0xF0u) == 0xE0u && avail >= 3) {
        *used = 3;
        return ((uint32_t)(c & 0x0Fu) << 12) | ((uint32_t)(s[1] & 0x3Fu) << 6) | (uint32_t)(s[2] & 0x3Fu);
    }
    if ((c & 0xF8u) == 0xF0u && avail >= 4) {
        *used = 4;
        return ((uint32_t)(c & 0x07u) << 18) | ((uint32_t)(s[1] & 0x3Fu) << 12) |
               ((uint32_t)(s[2] & 0x3Fu) << 6) | (uint32_t)(s[3] & 0x3Fu);
    }
    *used = 1;
    return (uint32_t)c;
}

static int64_t arr_utf8_cp_len(const char *s, int64_t byte_len)
{
    int64_t pos = 0, cnt = 0;
    const unsigned char *p = (const unsigned char *)s;
    while (pos < byte_len) {
        int64_t u = 0;
        (void)arr_utf8_decode_one(p + pos, byte_len - pos, &u);
        pos += u;
        cnt++;
    }
    return cnt;
}

/* ---------- element conversion ---------- */

static rt_val arr_to_intlike(rt_val v)
{
    if (rt_val_is_int(v) || rt_val_is_bool(v) || rt_val_is_big(v)) return v;
    if (rt_val_is_obj(v)) {
        if (rt_cls_ops && rt_cls_ops->pl_unwrap_tag(&v, RT_T_INT)) return v;
        rt_val out;
        if (rt_obj_special(v, "__index__", NULL, 0, &out)) {
            if (!IS_INTLIKE(out)) rt_fail_fmt("TypeError", "__index__ returned non-int (type %s)", tag_name(out));
            return out;
        }
    }
    rt_fail_fmt("TypeError", "'%s' object cannot be interpreted as an integer", tag_name(v));
}

static int64_t arr_as_index(rt_val v)
{
    v = arr_to_intlike(v);
    rt_int out;
    if (rt_big_to_i64(v, &out)) return out;
    rt_fail("OverflowError", "Python int too large to convert to C ssize_t");
}

static int64_t arr_as_signed(rt_val v, int64_t lo, int64_t hi, const char *tname)
{
    v = arr_to_intlike(v);
    rt_int x;
    if (!rt_big_to_i64(v, &x)) {
        if (rt_val_big_ptr(v)->neg) rt_fail_fmt("OverflowError", "%s is less than minimum", tname);
        rt_fail_fmt("OverflowError", "%s is greater than maximum", tname);
    }
    if (x < lo) rt_fail_fmt("OverflowError", "%s is less than minimum", tname);
    if (x > hi) rt_fail_fmt("OverflowError", "%s is greater than maximum", tname);
    return x;
}

static uint64_t arr_as_unsigned(rt_val v, uint64_t hi, const char *tname)
{
    v = arr_to_intlike(v);
    if (rt_val_is_int(v) || rt_val_is_bool(v)) {
        if (rt_val_i48(v) < 0) rt_fail_fmt("OverflowError", "%s is less than minimum", tname);
        if ((uint64_t)rt_val_i48(v) > hi) rt_fail_fmt("OverflowError", "%s is greater than maximum", tname);
        return (uint64_t)rt_val_i48(v);
    }
    if (rt_val_big_ptr(v)->neg) rt_fail_fmt("OverflowError", "%s is less than minimum", tname);
    if (rt_val_big_ptr(v)->n <= 2) {
        uint64_t u = (uint64_t)rt_val_big_ptr(v)->d[0] | (rt_val_big_ptr(v)->n == 2 ? ((uint64_t)rt_val_big_ptr(v)->d[1] << 32) : UINT64_C(0));
        if (u <= hi) return u;
    }
    rt_fail_fmt("OverflowError", "%s is greater than maximum", tname);
}

static double arr_as_double(rt_val v)
{
    if (rt_val_is_float(v)) return rt_val_flt(v);
    if (rt_val_is_int(v) || rt_val_is_bool(v)) return (double)rt_val_i48(v);
    if (rt_val_is_big(v)) return rt_big_to_double(v);
    if (rt_val_is_obj(v)) {
        if (rt_cls_ops && rt_cls_ops->pl_unwrap_tag(&v, RT_T_FLOAT)) return rt_val_flt(v);
        if (rt_cls_ops && rt_cls_ops->pl_unwrap_tag(&v, RT_T_INT)) return rt_val_is_big(v) ? rt_big_to_double(v) : (double)rt_val_i48(v);
        rt_val out;
        if (rt_obj_special(v, "__float__", NULL, 0, &out) && rt_val_is_float(out)) return rt_val_flt(out);
        if (rt_obj_special(v, "__index__", NULL, 0, &out) && IS_INTLIKE(out)) {
            return rt_val_is_big(out) ? rt_big_to_double(out) : (double)rt_val_i48(out);
        }
    }
    rt_fail_fmt("TypeError", "must be real number, not %s", tag_name(v));
}

static void arr_as_complex(rt_val v, double *re, double *im)
{
    if (rt_val_is_complex(v)) {
        *re = rt_val_complex_ptr(v)->re;
        *im = rt_val_complex_ptr(v)->im;
        return;
    }
    if (rt_val_is_float(v) || rt_val_is_int(v) || rt_val_is_bool(v) || rt_val_is_big(v)) {
        *re = arr_as_double(v);
        *im = 0.0;
        return;
    }
    if (rt_val_is_obj(v)) {
        rt_val out;
        if (rt_obj_special(v, "__complex__", NULL, 0, &out) && rt_val_is_complex(out)) {
            *re = rt_val_complex_ptr(out)->re;
            *im = rt_val_complex_ptr(out)->im;
            return;
        }
        *re = arr_as_double(v);
        *im = 0.0;
        return;
    }
    rt_fail_fmt("TypeError", "must be real number or complex, not %s", tag_name(v));
}

static uint32_t arr_as_unicode_cp(rt_val v)
{
    if (!rt_val_is_str(v)) {
        rt_fail_fmt("TypeError", "array item must be a unicode character, not %s", tag_name(v));
    }
    int64_t cplen = arr_utf8_cp_len(rt_val_str_ptr(v)->p ? rt_val_str_ptr(v)->p : "", rt_val_str_ptr(v)->len);
    if (cplen != 1) {
        rt_fail_fmt("TypeError", "array item must be a unicode character, not a string of length %lld", (long long)cplen);
    }
    int64_t used = 0;
    return arr_utf8_decode_one((const unsigned char *)rt_val_str_ptr(v)->p, rt_val_str_ptr(v)->len, &used);
}

static void arr_store_elem(rt_array_obj *a, int64_t idx, rt_val v)
{
    unsigned char *dst = a->data + idx * arr_tcs[a->tc].itemsize;
    switch (a->tc) {
    case ARR_TC_b: {
        signed char x = (signed char)arr_as_signed(v, SCHAR_MIN, SCHAR_MAX, "signed char");
        memcpy(dst, &x, sizeof x);
        break;
    }
    case ARR_TC_B: {
        unsigned char x = (unsigned char)arr_as_unsigned(v, UCHAR_MAX, "unsigned byte integer");
        memcpy(dst, &x, sizeof x);
        break;
    }
    case ARR_TC_u:
    case ARR_TC_w: {
        uint32_t cp = arr_as_unicode_cp(v);
        memcpy(dst, &cp, sizeof cp);
        break;
    }
    case ARR_TC_h: {
        short x = (short)arr_as_signed(v, SHRT_MIN, SHRT_MAX, "signed short integer");
        memcpy(dst, &x, sizeof x);
        break;
    }
    case ARR_TC_H: {
        unsigned short x = (unsigned short)arr_as_unsigned(v, USHRT_MAX, "unsigned short");
        memcpy(dst, &x, sizeof x);
        break;
    }
    case ARR_TC_i: {
        int x = (int)arr_as_signed(v, INT_MIN, INT_MAX, "signed integer");
        memcpy(dst, &x, sizeof x);
        break;
    }
    case ARR_TC_I: {
        unsigned int x = (unsigned int)arr_as_unsigned(v, UINT_MAX, "unsigned int");
        memcpy(dst, &x, sizeof x);
        break;
    }
    case ARR_TC_l: {
        long x = (long)arr_as_signed(v, (int64_t)LONG_MIN, (int64_t)LONG_MAX, "signed long");
        memcpy(dst, &x, sizeof x);
        break;
    }
    case ARR_TC_L: {
        unsigned long x = (unsigned long)arr_as_unsigned(v, (uint64_t)ULONG_MAX, "unsigned long");
        memcpy(dst, &x, sizeof x);
        break;
    }
    case ARR_TC_q: {
        long long x = (long long)arr_as_signed(v, LLONG_MIN, LLONG_MAX, "signed long long");
        memcpy(dst, &x, sizeof x);
        break;
    }
    case ARR_TC_Q: {
        unsigned long long x = (unsigned long long)arr_as_unsigned(v, ULLONG_MAX, "unsigned long long");
        memcpy(dst, &x, sizeof x);
        break;
    }
    case ARR_TC_e: {
        uint16_t h = arr_double_to_half(arr_as_double(v));
        memcpy(dst, &h, sizeof h);
        break;
    }
    case ARR_TC_f: {
        float x = (float)arr_as_double(v);
        memcpy(dst, &x, sizeof x);
        break;
    }
    case ARR_TC_d: {
        double x = arr_as_double(v);
        memcpy(dst, &x, sizeof x);
        break;
    }
    case ARR_TC_Zf: {
        double re, im;
        arr_as_complex(v, &re, &im);
        float z[2];
        z[0] = (float)re;
        z[1] = (float)im;
        memcpy(dst, z, sizeof z);
        break;
    }
    case ARR_TC_Zd: {
        double z[2];
        arr_as_complex(v, &z[0], &z[1]);
        memcpy(dst, z, sizeof z);
        break;
    }
    default:
        break;
    }
}

static rt_val arr_u64_to_val(uint64_t u)
{
    if (u <= (uint64_t)INT64_MAX) return rt_val_int((int64_t)u);
    return rt_big_from_u64(u, 0);
}

static rt_val arr_load_elem(const rt_array_obj *a, int64_t idx)
{
    const unsigned char *src = a->data + idx * arr_tcs[a->tc].itemsize;
    switch (a->tc) {
    case ARR_TC_b: { signed char x; memcpy(&x, src, sizeof x); return rt_val_int((int64_t)x); }
    case ARR_TC_B: { unsigned char x; memcpy(&x, src, sizeof x); return rt_val_int((int64_t)x); }
    case ARR_TC_u:
    case ARR_TC_w: {
        uint32_t cp;
        memcpy(&cp, src, sizeof cp);
        char buf[4];
        int64_t n = arr_utf8_encode_cp(cp, buf);
        return rt_val_str(make_str(buf, n));
    }
    case ARR_TC_h: { short x; memcpy(&x, src, sizeof x); return rt_val_int((int64_t)x); }
    case ARR_TC_H: { unsigned short x; memcpy(&x, src, sizeof x); return rt_val_int((int64_t)x); }
    case ARR_TC_i: { int x; memcpy(&x, src, sizeof x); return rt_val_int((int64_t)x); }
    case ARR_TC_I: { unsigned int x; memcpy(&x, src, sizeof x); return arr_u64_to_val((uint64_t)x); }
    case ARR_TC_l: { long x; memcpy(&x, src, sizeof x); return rt_val_int((int64_t)x); }
    case ARR_TC_L: { unsigned long x; memcpy(&x, src, sizeof x); return arr_u64_to_val((uint64_t)x); }
    case ARR_TC_q: { long long x; memcpy(&x, src, sizeof x); return rt_val_int((int64_t)x); }
    case ARR_TC_Q: { unsigned long long x; memcpy(&x, src, sizeof x); return arr_u64_to_val((uint64_t)x); }
    case ARR_TC_e: { uint16_t h; memcpy(&h, src, sizeof h); return rt_val_float(arr_half_to_double(h)); }
    case ARR_TC_f: { float x; memcpy(&x, src, sizeof x); return rt_val_float((double)x); }
    case ARR_TC_d: { double x; memcpy(&x, src, sizeof x); return rt_val_float(x); }
    case ARR_TC_Zf: { float z[2]; memcpy(z, src, sizeof z); return rt_val_complex((double)z[0], (double)z[1]); }
    case ARR_TC_Zd: { double z[2]; memcpy(z, src, sizeof z); return rt_val_complex(z[0], z[1]); }
    default: return rt_val_none();
    }
}

static void arr_push_val(rt_array_obj *a, rt_val v)
{
    arr_reserve(a, a->len + 1);
    arr_store_elem(a, a->len, v);
    a->len++;
}

static void arr_append_bytes(rt_array_obj *a, rt_val buf)
{
    if (!RT_BYTESLIKE_P(buf)) {
        rt_fail_fmt("TypeError", "a bytes-like object is required, not '%s'", tag_name(buf));
    }
    int64_t blen = rt_val_bytes_ptr(buf)->len;
    int64_t isz = arr_tcs[a->tc].itemsize;
    if (blen % isz != 0) {
        rt_fail("ValueError", "bytes length not a multiple of item size");
    }
    int64_t add_items = blen / isz;
    if (add_items == 0) return;
    arr_reserve(a, a->len + add_items);
    unsigned char *dst = a->data + a->len * isz;
    if (by_strided(buf)) {
        for (int64_t i = 0; i < blen; i++) {
            dst[i] = rt_val_bytes_ptr(buf)->p[i * rt_val_bytes_ptr(buf)->stride];
        }
    } else {
        memcpy(dst, rt_val_bytes_ptr(buf)->p, (size_t)blen);
    }
    a->len += add_items;
}

static void arr_append_unicode(rt_array_obj *a, rt_val s)
{
    if (!arr_tcs[a->tc].is_unicode) {
        rt_fail("ValueError", "fromunicode() may only be called on unicode type arrays");
    }
    if (!rt_val_is_str(s)) {
        rt_fail_fmt("TypeError", "fromunicode() argument must be str, not %s", tag_name(s));
    }
    const unsigned char *p = (const unsigned char *)(rt_val_str_ptr(s)->p ? rt_val_str_ptr(s)->p : "");
    int64_t blen = rt_val_str_ptr(s)->len;
    int64_t add = arr_utf8_cp_len((const char *)p, blen);
    if (add == 0) return;
    arr_reserve(a, a->len + add);
    int64_t pos = 0;
    while (pos < blen) {
        int64_t used = 0;
        uint32_t cp = arr_utf8_decode_one(p + pos, blen - pos, &used);
        memcpy(a->data + a->len * (int64_t)sizeof(uint32_t), &cp, sizeof cp);
        a->len++;
        pos += used;
    }
}

static rt_str arr_to_unicode_str(const rt_array_obj *a)
{
    size_t mark = g_sb.len;
    char buf[4];
    for (int64_t i = 0; i < a->len; i++) {
        uint32_t cp;
        memcpy(&cp, a->data + i * (int64_t)sizeof(uint32_t), sizeof cp);
        int64_t n = arr_utf8_encode_cp(cp, buf);
        sb_put(buf, (size_t)n);
    }
    return sb_take(mark);
}

/* ---------- slice normalization ---------- */

static void arr_slice_indices(rt_val s0, rt_val s1, rt_val s2, int64_t len,
                              int64_t *out_start, int64_t *out_stop, int64_t *out_step, int64_t *out_slicelen)
{
    int64_t step = 1;
    if (!rt_val_is_none(s2)) {
        step = arr_as_index(s2);
        if (step == 0) rt_fail("ValueError", "slice step cannot be zero");
    }
    int64_t def_start = step < 0 ? len - 1 : 0;
    int64_t def_stop = step < 0 ? -1 : len;
    int64_t start, stop;
    if (rt_val_is_none(s0)) {
        start = def_start;
    } else {
        start = arr_as_index(s0);
        if (start < 0) {
            start += len;
            if (start < 0) start = step < 0 ? -1 : 0;
        } else if (start >= len) {
            start = step < 0 ? len - 1 : len;
        }
    }
    if (rt_val_is_none(s1)) {
        stop = def_stop;
    } else {
        stop = arr_as_index(s1);
        if (stop < 0) {
            stop += len;
            if (stop < 0) stop = step < 0 ? -1 : 0;
        } else if (stop >= len) {
            stop = step < 0 ? len - 1 : len;
        }
    }
    int64_t slen = 0;
    if (step > 0 && start < stop) {
        slen = (stop - start - 1) / step + 1;
    } else if (step < 0 && start > stop) {
        slen = (start - stop - 1) / (-step) + 1;
    }
    *out_start = start;
    *out_stop = stop;
    *out_step = step;
    *out_slicelen = slen;
}

/* ---------- array.__init__ / construct ---------- */

static rt_val arr_construct(rt_val *a, int64_t n)
{
    if (n < 1 || n > 2) {
        rt_fail_fmt("TypeError", "array() takes at least 1 argument (%lld given)", (long long)n);
    }
    if (!rt_val_is_str(a[0])) {
        rt_fail_fmt("TypeError", "array() argument 1 must be str, not %s", tag_name(a[0]));
    }
    int tc = arr_find_tc(rt_val_str_ptr(a[0])->p ? rt_val_str_ptr(a[0])->p : "", rt_val_str_ptr(a[0])->len);
    if (tc < 0) {
        rt_fail("ValueError", "bad typecode (must be b, B, u, w, h, H, i, I, l, L, q, Q, e, f, d, Zf or Zd)");
    }
    rt_array_obj *arr = arr_alloc_new(tc, 0);
    if (n == 2) {
        rt_val init = a[1];
        if (rt_val_is_str(init)) {
            if (!arr_tcs[tc].is_unicode) {
                rt_fail_fmt("TypeError", "cannot use a str to initialize an array with typecode '%s'", arr_tcs[tc].code);
            }
            arr_append_unicode(arr, init);
        } else if (RT_BYTESLIKE_P(init)) {
            arr_append_bytes(arr, init);
        } else if (arr_is_array(init)) {
            rt_array_obj *src = (rt_array_obj *)rt_val_obj_ptr(init);
            if (src->tc == tc) {
                if (src->len > 0) {
                    arr_reserve(arr, src->len);
                    memcpy(arr->data, src->data, (size_t)(src->len * arr_tcs[tc].itemsize));
                    arr->len = src->len;
                }
            } else {
                arr_reserve(arr, src->len);
                for (int64_t i = 0; i < src->len; i++) arr_push_val(arr, arr_load_elem(src, i));
            }
        } else {
            rt_iter it = rt_val_iter(init);
            rt_val item;
            while (rt_iter_next(&it, &item)) arr_push_val(arr, item);
        }
    }
    return rt_val_obj(&arr->hdr);
}

/* ---------- iterator ---------- */

static rt_val arr_iter_iter(rt_val *a, int64_t n)
{
    if (n != 1) rt_fail("TypeError", "__iter__ takes 1 argument");
    return a[0];
}

static rt_val arr_iter_next(rt_val *a, int64_t n)
{
    if (n != 1 || !rt_val_is_obj(a[0]) || rt_val_obj_ptr(a[0])->cls != &arr_iter_class) {
        rt_fail("TypeError", "expected arrayiterator");
    }
    rt_arr_iter *it = (rt_arr_iter *)rt_val_obj_ptr(a[0]);
    if (!it->arr || it->index >= it->arr->len) {
        it->arr = NULL;
        rt_fail("StopIteration", "");
    }
    return arr_load_elem(it->arr, it->index++);
}

static rt_val arr_iter_len_hint(rt_val *a, int64_t n)
{
    if (n != 1 || !rt_val_is_obj(a[0]) || rt_val_obj_ptr(a[0])->cls != &arr_iter_class) {
        rt_fail("TypeError", "expected arrayiterator");
    }
    rt_arr_iter *it = (rt_arr_iter *)rt_val_obj_ptr(a[0]);
    if (!it->arr || it->index >= it->arr->len) return rt_val_int(0);
    return rt_val_int(it->arr->len - it->index);
}

static rt_val arr_iter(rt_val *a, int64_t n)
{
    rt_array_obj *arr = arr_self(a, n, "__iter__");
    arr_init_classes();
    rt_arr_iter *it = (rt_arr_iter *)rt_obj_new(&arr_iter_class, sizeof(rt_arr_iter));
    it->arr = arr;
    it->index = 0;
    return rt_val_obj(&it->hdr);
}

/* ---------- sequence / container methods ---------- */

static rt_val arr_len(rt_val *a, int64_t n)
{
    return rt_val_int(arr_self(a, n, "__len__")->len);
}

static rt_val arr_bool(rt_val *a, int64_t n)
{
    return rt_val_bool(arr_self(a, n, "__bool__")->len > 0);
}

static rt_val arr_contains(rt_val *a, int64_t n)
{
    rt_array_obj *arr = arr_self(a, n, "__contains__");
    if (n != 2) rt_fail("TypeError", "__contains__ takes 2 arguments");
    for (int64_t i = 0; i < arr->len; i++) {
        if (rt_val_eq(arr_load_elem(arr, i), a[1])) return rt_val_bool(true);
    }
    return rt_val_bool(false);
}

static rt_val arr_getitem(rt_val *a, int64_t n)
{
    rt_array_obj *arr = arr_self(a, n, "__getitem__");
    if (n != 2) rt_fail("TypeError", "__getitem__ takes 2 arguments");
    rt_val s0, s1, s2;
    if (rt_slice_unpack(a[1], &s0, &s1, &s2)) {
        int64_t start, stop, step, slen;
        arr_slice_indices(s0, s1, s2, arr->len, &start, &stop, &step, &slen);
        rt_array_obj *res = arr_alloc_new(arr->tc, slen);
        int64_t isz = arr_tcs[arr->tc].itemsize;
        if (slen > 0) {
            if (step == 1) {
                memcpy(res->data, arr->data + start * isz, (size_t)(slen * isz));
            } else {
                for (int64_t i = 0, cur = start; i < slen; i++, cur += step) {
                    memcpy(res->data + i * isz, arr->data + cur * isz, (size_t)isz);
                }
            }
            res->len = slen;
        }
        return rt_val_obj(&res->hdr);
    }
    int64_t idx = arr_as_index(a[1]);
    if (idx < 0) idx += arr->len;
    if (idx < 0 || idx >= arr->len) rt_fail("IndexError", "array index out of range");
    return arr_load_elem(arr, idx);
}

static rt_val arr_setitem(rt_val *a, int64_t n)
{
    rt_array_obj *arr = arr_self(a, n, "__setitem__");
    if (n != 3) rt_fail("TypeError", "__setitem__ takes 3 arguments");
    rt_val s0, s1, s2;
    if (rt_slice_unpack(a[1], &s0, &s1, &s2)) {
        if (!arr_is_array(a[2])) {
            rt_fail_fmt("TypeError", "can only assign array (not \"%s\") to array slice", tag_name(a[2]));
        }
        rt_array_obj *src = (rt_array_obj *)rt_val_obj_ptr(a[2]);
        if (src->tc != arr->tc) {
            rt_fail("TypeError", "bad argument type for built-in operation");
        }
        int64_t start, stop, step, slen;
        arr_slice_indices(s0, s1, s2, arr->len, &start, &stop, &step, &slen);
        int64_t isz = arr_tcs[arr->tc].itemsize;
        int64_t srclen = src->len;
        unsigned char *src_copy = NULL;
        const unsigned char *src_data = src->data;
        if (src == arr && srclen > 0) {
            src_copy = (unsigned char *)rt_alloc_atomic((size_t)(srclen * isz));
            memcpy(src_copy, src->data, (size_t)(srclen * isz));
            src_data = src_copy;
        }
        if (step == 1) {
            if (stop < start) stop = start;
            int64_t diff = srclen - slen;
            int64_t newlen = arr->len + diff;
            if (diff > 0) arr_reserve(arr, newlen);
            int64_t tail = arr->len - (start + slen);
            if (tail > 0 && diff != 0) {
                memmove(arr->data + (start + srclen) * isz,
                        arr->data + (start + slen) * isz,
                        (size_t)(tail * isz));
            }
            if (srclen > 0) {
                memcpy(arr->data + start * isz, src_data, (size_t)(srclen * isz));
            }
            arr->len = newlen;
        } else {
            if (srclen != slen) {
                rt_fail_fmt("ValueError", "attempt to assign array of size %lld to extended slice of size %lld",
                            (long long)srclen, (long long)slen);
            }
            for (int64_t i = 0, cur = start; i < slen; i++, cur += step) {
                memcpy(arr->data + cur * isz, src_data + i * isz, (size_t)isz);
            }
        }
        return rt_val_none();
    }
    int64_t idx = arr_as_index(a[1]);
    if (idx < 0) idx += arr->len;
    if (idx < 0 || idx >= arr->len) rt_fail("IndexError", "array assignment index out of range");
    arr_store_elem(arr, idx, a[2]);
    return rt_val_none();
}

static rt_val arr_delitem(rt_val *a, int64_t n)
{
    rt_array_obj *arr = arr_self(a, n, "__delitem__");
    if (n != 2) rt_fail("TypeError", "__delitem__ takes 2 arguments");
    rt_val s0, s1, s2;
    int64_t isz = arr_tcs[arr->tc].itemsize;
    if (rt_slice_unpack(a[1], &s0, &s1, &s2)) {
        int64_t start, stop, step, slen;
        arr_slice_indices(s0, s1, s2, arr->len, &start, &stop, &step, &slen);
        if (slen == 0) return rt_val_none();
        if (step == 1) {
            int64_t tail = arr->len - (start + slen);
            if (tail > 0) {
                memmove(arr->data + start * isz,
                        arr->data + (start + slen) * isz,
                        (size_t)(tail * isz));
            }
            arr->len -= slen;
        } else {
            if (step < 0) {
                stop = start + 1;
                start = start + step * (slen - 1);
                step = -step;
            }
            int64_t write_idx = start;
            int64_t next_del = start;
            int64_t deleted = 0;
            for (int64_t read_idx = start; read_idx < arr->len; read_idx++) {
                if (deleted < slen && read_idx == next_del) {
                    deleted++;
                    next_del += step;
                } else {
                    if (write_idx != read_idx) {
                        memcpy(arr->data + write_idx * isz, arr->data + read_idx * isz, (size_t)isz);
                    }
                    write_idx++;
                }
            }
            arr->len -= slen;
        }
        return rt_val_none();
    }
    int64_t idx = arr_as_index(a[1]);
    if (idx < 0) idx += arr->len;
    if (idx < 0 || idx >= arr->len) rt_fail("IndexError", "array assignment index out of range");
    int64_t tail = arr->len - idx - 1;
    if (tail > 0) {
        memmove(arr->data + idx * isz, arr->data + (idx + 1) * isz, (size_t)(tail * isz));
    }
    arr->len--;
    return rt_val_none();
}

/* ---------- comparisons ---------- */

static rt_val arr_cmp(rt_val *a, int64_t n, int op)
{
    rt_array_obj *lhs = arr_self(a, n, "cmp");
    if (n != 2 || !arr_is_array(a[1])) return rt_not_implemented();
    rt_array_obj *rhs = (rt_array_obj *)rt_val_obj_ptr(a[1]);
    if (op == 0 || op == 1) {
        if (lhs->len != rhs->len) return rt_val_bool(op == 1);
        for (int64_t i = 0; i < lhs->len; i++) {
            if (!rt_val_eq(arr_load_elem(lhs, i), arr_load_elem(rhs, i))) {
                return rt_val_bool(op == 1);
            }
        }
        return rt_val_bool(op == 0);
    }
    int64_t minlen = lhs->len < rhs->len ? lhs->len : rhs->len;
    for (int64_t i = 0; i < minlen; i++) {
        rt_val lv = arr_load_elem(lhs, i);
        rt_val rv = arr_load_elem(rhs, i);
        if (!rt_val_eq(lv, rv)) {
            switch (op) {
            case 2: return rt_val_bool(rt_val_lt(lv, rv));
            case 3: return rt_val_bool(rt_val_le(lv, rv));
            case 4: return rt_val_bool(rt_val_gt(lv, rv));
            default: return rt_val_bool(rt_val_ge(lv, rv));
            }
        }
    }
    switch (op) {
    case 2: return rt_val_bool(lhs->len < rhs->len);
    case 3: return rt_val_bool(lhs->len <= rhs->len);
    case 4: return rt_val_bool(lhs->len > rhs->len);
    default: return rt_val_bool(lhs->len >= rhs->len);
    }
}

static rt_val arr_eq(rt_val *a, int64_t n) { return arr_cmp(a, n, 0); }
static rt_val arr_ne(rt_val *a, int64_t n) { return arr_cmp(a, n, 1); }
static rt_val arr_lt(rt_val *a, int64_t n) { return arr_cmp(a, n, 2); }
static rt_val arr_le(rt_val *a, int64_t n) { return arr_cmp(a, n, 3); }
static rt_val arr_gt(rt_val *a, int64_t n) { return arr_cmp(a, n, 4); }
static rt_val arr_ge(rt_val *a, int64_t n) { return arr_cmp(a, n, 5); }

/* ---------- concatenation & repetition ---------- */

static rt_val arr_add(rt_val *a, int64_t n)
{
    rt_array_obj *lhs = arr_self(a, n, "__add__");
    if (n != 2) rt_fail("TypeError", "__add__ takes 2 arguments");
    if (!arr_is_array(a[1])) {
        rt_fail_fmt("TypeError", "can only append array (not \"%s\") to array", tag_name(a[1]));
    }
    rt_array_obj *rhs = (rt_array_obj *)rt_val_obj_ptr(a[1]);
    if (lhs->tc != rhs->tc) {
        rt_fail("TypeError", "bad argument type for built-in operation");
    }
    int64_t isz = arr_tcs[lhs->tc].itemsize;
    rt_array_obj *res = arr_alloc_new(lhs->tc, lhs->len + rhs->len);
    if (lhs->len > 0) memcpy(res->data, lhs->data, (size_t)(lhs->len * isz));
    if (rhs->len > 0) memcpy(res->data + lhs->len * isz, rhs->data, (size_t)(rhs->len * isz));
    res->len = lhs->len + rhs->len;
    return rt_val_obj(&res->hdr);
}

static rt_val arr_iadd(rt_val *a, int64_t n)
{
    rt_array_obj *lhs = arr_self(a, n, "__iadd__");
    if (n != 2) rt_fail("TypeError", "__iadd__ takes 2 arguments");
    if (!arr_is_array(a[1])) {
        rt_fail_fmt("TypeError", "can only extend array with array (not \"%s\")", tag_name(a[1]));
    }
    rt_array_obj *rhs = (rt_array_obj *)rt_val_obj_ptr(a[1]);
    if (lhs->tc != rhs->tc) {
        rt_fail("TypeError", "can only extend with array of same kind");
    }
    int64_t isz = arr_tcs[lhs->tc].itemsize;
    int64_t rlen = rhs->len;
    if (rlen > 0) {
        arr_reserve(lhs, lhs->len + rlen);
        memmove(lhs->data + lhs->len * isz, rhs->data, (size_t)(rlen * isz));
        lhs->len += rlen;
    }
    return a[0];
}

static rt_val arr_mul(rt_val *a, int64_t n)
{
    rt_array_obj *lhs = arr_self(a, n, "__mul__");
    if (n != 2) rt_fail("TypeError", "__mul__ takes 2 arguments");
    int64_t k = arr_as_index(a[1]);
    if (k <= 0 || lhs->len == 0) {
        return rt_val_obj(&arr_alloc_new(lhs->tc, 0)->hdr);
    }
    if (lhs->len > INT64_MAX / k) rt_fail("OverflowError", "repeated bytes are too long");
    int64_t total = lhs->len * k;
    int64_t isz = arr_tcs[lhs->tc].itemsize;
    rt_array_obj *res = arr_alloc_new(lhs->tc, total);
    size_t chunk = (size_t)(lhs->len * isz);
    for (int64_t i = 0; i < k; i++) {
        memcpy(res->data + (size_t)i * chunk, lhs->data, chunk);
    }
    res->len = total;
    return rt_val_obj(&res->hdr);
}

static rt_val arr_imul(rt_val *a, int64_t n)
{
    rt_array_obj *lhs = arr_self(a, n, "__imul__");
    if (n != 2) rt_fail("TypeError", "__imul__ takes 2 arguments");
    int64_t k = arr_as_index(a[1]);
    if (k <= 0) {
        lhs->len = 0;
        return a[0];
    }
    if (k == 1 || lhs->len == 0) return a[0];
    if (lhs->len > INT64_MAX / k) rt_fail("OverflowError", "repeated bytes are too long");
    int64_t total = lhs->len * k;
    int64_t isz = arr_tcs[lhs->tc].itemsize;
    size_t chunk = (size_t)(lhs->len * isz);
    arr_reserve(lhs, total);
    for (int64_t i = 1; i < k; i++) {
        memcpy(lhs->data + (size_t)i * chunk, lhs->data, chunk);
    }
    lhs->len = total;
    return a[0];
}

/* ---------- mutation & query methods ---------- */

static rt_val arr_append(rt_val *a, int64_t n)
{
    rt_array_obj *arr = arr_self(a, n, "append");
    if (n != 2) rt_fail_fmt("TypeError", "array.append() takes exactly one argument (%lld given)", (long long)(n - 1));
    arr_push_val(arr, a[1]);
    return rt_val_none();
}

static rt_val arr_extend(rt_val *a, int64_t n)
{
    rt_array_obj *arr = arr_self(a, n, "extend");
    if (n != 2) rt_fail_fmt("TypeError", "array.extend() takes exactly one argument (%lld given)", (long long)(n - 1));
    if (arr_is_array(a[1])) {
        rt_array_obj *src = (rt_array_obj *)rt_val_obj_ptr(a[1]);
        if (src->tc != arr->tc) rt_fail("TypeError", "can only extend with array of same kind");
        int64_t isz = arr_tcs[arr->tc].itemsize;
        int64_t slen = src->len;
        if (slen > 0) {
            arr_reserve(arr, arr->len + slen);
            memmove(arr->data + arr->len * isz, src->data, (size_t)(slen * isz));
            arr->len += slen;
        }
        return rt_val_none();
    }
    rt_iter it = rt_val_iter(a[1]);
    rt_val item;
    while (rt_iter_next(&it, &item)) arr_push_val(arr, item);
    return rt_val_none();
}

static rt_val arr_insert(rt_val *a, int64_t n)
{
    rt_array_obj *arr = arr_self(a, n, "insert");
    if (n != 3) rt_fail_fmt("TypeError", "insert() takes exactly 2 arguments (%lld given)", (long long)(n - 1));
    int64_t idx = arr_as_index(a[1]);
    if (idx < 0) {
        idx += arr->len;
        if (idx < 0) idx = 0;
    } else if (idx > arr->len) {
        idx = arr->len;
    }
    arr_reserve(arr, arr->len + 1);
    int64_t isz = arr_tcs[arr->tc].itemsize;
    arr_store_elem(arr, arr->len, a[2]);
    if (idx < arr->len) {
        unsigned char tmp[16];
        memcpy(tmp, arr->data + arr->len * isz, (size_t)isz);
        memmove(arr->data + (idx + 1) * isz, arr->data + idx * isz, (size_t)((arr->len - idx) * isz));
        memcpy(arr->data + idx * isz, tmp, (size_t)isz);
    }
    arr->len++;
    return rt_val_none();
}

static rt_val arr_pop(rt_val *a, int64_t n)
{
    rt_array_obj *arr = arr_self(a, n, "pop");
    if (n < 1 || n > 2) rt_fail_fmt("TypeError", "pop expected at most 1 argument, got %lld", (long long)(n - 1));
    if (arr->len == 0) rt_fail("IndexError", "pop from empty array");
    int64_t idx = n == 2 ? arr_as_index(a[1]) : -1;
    if (idx < 0) idx += arr->len;
    if (idx < 0 || idx >= arr->len) rt_fail("IndexError", "pop index out of range");
    rt_val res = arr_load_elem(arr, idx);
    int64_t isz = arr_tcs[arr->tc].itemsize;
    int64_t tail = arr->len - idx - 1;
    if (tail > 0) {
        memmove(arr->data + idx * isz, arr->data + (idx + 1) * isz, (size_t)(tail * isz));
    }
    arr->len--;
    return res;
}

static rt_val arr_remove(rt_val *a, int64_t n)
{
    rt_array_obj *arr = arr_self(a, n, "remove");
    if (n != 2) rt_fail_fmt("TypeError", "array.remove() takes exactly one argument (%lld given)", (long long)(n - 1));
    int64_t isz = arr_tcs[arr->tc].itemsize;
    for (int64_t i = 0; i < arr->len; i++) {
        if (rt_val_eq(arr_load_elem(arr, i), a[1])) {
            int64_t tail = arr->len - i - 1;
            if (tail > 0) {
                memmove(arr->data + i * isz, arr->data + (i + 1) * isz, (size_t)(tail * isz));
            }
            arr->len--;
            return rt_val_none();
        }
    }
    rt_fail("ValueError", "array.remove(x): x not in array");
}

static rt_val arr_index(rt_val *a, int64_t n)
{
    rt_array_obj *arr = arr_self(a, n, "index");
    if (n < 2 || n > 4) rt_fail_fmt("TypeError", "index expected at least 1 argument, got %lld", (long long)(n - 1));
    int64_t start = 0, stop = arr->len;
    if (n >= 3) {
        start = arr_as_index(a[2]);
        if (start < 0) { start += arr->len; if (start < 0) start = 0; }
        if (start > arr->len) start = arr->len;
    }
    if (n >= 4) {
        stop = arr_as_index(a[3]);
        if (stop < 0) { stop += arr->len; if (stop < 0) stop = 0; }
        if (stop > arr->len) stop = arr->len;
    }
    for (int64_t i = start; i < stop; i++) {
        if (rt_val_eq(arr_load_elem(arr, i), a[1])) return rt_val_int(i);
    }
    rt_fail("ValueError", "array.index(x): x not in array");
}

static rt_val arr_count(rt_val *a, int64_t n)
{
    rt_array_obj *arr = arr_self(a, n, "count");
    if (n != 2) rt_fail_fmt("TypeError", "array.count() takes exactly one argument (%lld given)", (long long)(n - 1));
    int64_t c = 0;
    for (int64_t i = 0; i < arr->len; i++) {
        if (rt_val_eq(arr_load_elem(arr, i), a[1])) c++;
    }
    return rt_val_int(c);
}

static rt_val arr_clear(rt_val *a, int64_t n)
{
    rt_array_obj *arr = arr_self(a, n, "clear");
    if (n != 1) rt_fail_fmt("TypeError", "clear() takes no arguments (%lld given)", (long long)(n - 1));
    arr->len = 0;
    return rt_val_none();
}

static rt_val arr_reverse(rt_val *a, int64_t n)
{
    rt_array_obj *arr = arr_self(a, n, "reverse");
    if (n != 1) rt_fail_fmt("TypeError", "reverse() takes no arguments (%lld given)", (long long)(n - 1));
    int64_t isz = arr_tcs[arr->tc].itemsize;
    unsigned char tmp[16];
    for (int64_t i = 0, j = arr->len - 1; i < j; i++, j--) {
        memcpy(tmp, arr->data + i * isz, (size_t)isz);
        memcpy(arr->data + i * isz, arr->data + j * isz, (size_t)isz);
        memcpy(arr->data + j * isz, tmp, (size_t)isz);
    }
    return rt_val_none();
}

static rt_val arr_byteswap(rt_val *a, int64_t n)
{
    rt_array_obj *arr = arr_self(a, n, "byteswap");
    if (n != 1) rt_fail_fmt("TypeError", "byteswap() takes no arguments (%lld given)", (long long)(n - 1));
    int64_t isz = arr_tcs[arr->tc].itemsize;
    int unit = arr_tcs[arr->tc].swap_unit;
    if (unit <= 1) return rt_val_none();
    int64_t total_units = (arr->len * isz) / unit;
    for (int64_t k = 0; k < total_units; k++) {
        unsigned char *p = arr->data + k * unit;
        for (int i = 0, j = unit - 1; i < j; i++, j--) {
            unsigned char t = p[i];
            p[i] = p[j];
            p[j] = t;
        }
    }
    return rt_val_none();
}

static rt_val arr_tolist(rt_val *a, int64_t n)
{
    rt_array_obj *arr = arr_self(a, n, "tolist");
    if (n != 1) rt_fail_fmt("TypeError", "tolist() takes no arguments (%lld given)", (long long)(n - 1));
    rt_list *l = rt_list_new();
    for (int64_t i = 0; i < arr->len; i++) rt_list_append(l, arr_load_elem(arr, i));
    return rt_val_list(l);
}

static rt_val arr_tobytes(rt_val *a, int64_t n)
{
    rt_array_obj *arr = arr_self(a, n, "tobytes");
    if (n != 1) rt_fail_fmt("TypeError", "tobytes() takes no arguments (%lld given)", (long long)(n - 1));
    int64_t blen = arr->len * arr_tcs[arr->tc].itemsize;
    return rt_bytes_from(arr->data ? (const void *)arr->data : "", blen);
}

static rt_val arr_frombytes(rt_val *a, int64_t n)
{
    rt_array_obj *arr = arr_self(a, n, "frombytes");
    if (n != 2) rt_fail_fmt("TypeError", "array.frombytes() takes exactly one argument (%lld given)", (long long)(n - 1));
    arr_append_bytes(arr, a[1]);
    return rt_val_none();
}

static rt_val arr_fromlist(rt_val *a, int64_t n)
{
    rt_array_obj *arr = arr_self(a, n, "fromlist");
    if (n != 2) rt_fail_fmt("TypeError", "array.fromlist() takes exactly one argument (%lld given)", (long long)(n - 1));
    if (!rt_val_is_list(a[1])) rt_fail("TypeError", "arg must be list");
    rt_list *lst = rt_val_list_ptr(a[1]);
    int64_t old_len = arr->len;
    rt_try t;
    rt_try_push(&t);
    if (RT_SETJMP(t.jb) == 0) {
        arr_reserve(arr, arr->len + lst->len);
        for (int64_t i = 0; i < lst->len; i++) arr_push_val(arr, rt_list_get(lst, i));
        rt_try_pop(&t);
    } else {
        rt_val exc = rt_try_caught(&t);
        arr->len = old_len;
        rt_raise_val(exc);
    }
    return rt_val_none();
}

static rt_val arr_fromunicode(rt_val *a, int64_t n)
{
    rt_array_obj *arr = arr_self(a, n, "fromunicode");
    if (n != 2) rt_fail_fmt("TypeError", "array.fromunicode() takes exactly one argument (%lld given)", (long long)(n - 1));
    arr_append_unicode(arr, a[1]);
    return rt_val_none();
}

static rt_val arr_tounicode(rt_val *a, int64_t n)
{
    rt_array_obj *arr = arr_self(a, n, "tounicode");
    if (n != 1) rt_fail_fmt("TypeError", "tounicode() takes no arguments (%lld given)", (long long)(n - 1));
    if (!arr_tcs[arr->tc].is_unicode) {
        rt_fail("ValueError", "tounicode() may only be called on unicode type arrays");
    }
    return rt_val_str(arr_to_unicode_str(arr));
}

static rt_val arr_tofile(rt_val *a, int64_t n)
{
    rt_array_obj *arr = arr_self(a, n, "tofile");
    if (n != 2) rt_fail_fmt("TypeError", "array.tofile() takes exactly one argument (%lld given)", (long long)(n - 1));
    rt_val write_fn = rt_val_getattr(a[1], rt_name_c("write"));
    rt_val b = arr_tobytes(a, 1);
    (void)arr;
    (void)rt_val_call(write_fn, &b, 1);
    return rt_val_none();
}

static rt_val arr_fromfile(rt_val *a, int64_t n)
{
    rt_array_obj *arr = arr_self(a, n, "fromfile");
    if (n != 3) rt_fail_fmt("TypeError", "array.fromfile() takes exactly 2 arguments (%lld given)", (long long)(n - 1));
    int64_t count = arr_as_index(a[2]);
    if (count < 0) rt_fail("ValueError", "negative count");
    if (count == 0) return rt_val_none();
    int64_t isz = arr_tcs[arr->tc].itemsize;
    if (count > INT64_MAX / isz) rt_fail("OverflowError", "count too large");
    rt_val read_fn = rt_val_getattr(a[1], rt_name_c("read"));
    rt_val nbytes_v = rt_val_int(count * isz);
    rt_val data = rt_val_call(read_fn, &nbytes_v, 1);
    if (!RT_BYTESLIKE_P(data)) rt_fail("TypeError", "read() didn't return bytes");
    int64_t got = rt_val_bytes_ptr(data)->len;
    int64_t full = got / isz;
    if (full > 0) {
        arr_reserve(arr, arr->len + full);
        memcpy(arr->data + arr->len * isz, rt_val_bytes_ptr(data)->p, (size_t)(full * isz));
        arr->len += full;
    }
    if (full < count) {
        rt_fail("EOFError", "read() didn't return enough bytes");
    }
    return rt_val_none();
}

static rt_val arr_buffer_info(rt_val *a, int64_t n)
{
    rt_array_obj *arr = arr_self(a, n, "buffer_info");
    if (n != 1) rt_fail_fmt("TypeError", "buffer_info() takes no arguments (%lld given)", (long long)(n - 1));
    rt_val items[2];
    items[0] = arr_u64_to_val((uint64_t)(uintptr_t)arr->data);
    items[1] = rt_val_int(arr->len);
    return rt_val_tuple(rt_tuple_from(2, items));
}

static rt_val arr_copy(rt_val *a, int64_t n)
{
    rt_array_obj *arr = arr_self(a, n, "__copy__");
    rt_array_obj *res = arr_alloc_new(arr->tc, arr->len);
    if (arr->len > 0) {
        memcpy(res->data, arr->data, (size_t)(arr->len * arr_tcs[arr->tc].itemsize));
        res->len = arr->len;
    }
    return rt_val_obj(&res->hdr);
}

static rt_val arr_repr(rt_val *a, int64_t n)
{
    rt_array_obj *arr = arr_self(a, n, "__repr__");
    size_t mark = g_sb.len;
    sb_puts("array('");
    sb_puts(arr_tcs[arr->tc].code);
    sb_putc('\'');
    if (arr->len > 0) {
        sb_puts(", ");
        if (arr_tcs[arr->tc].is_unicode) {
            rt_str u = arr_to_unicode_str(arr);
            rt_str r = rt_val_repr(rt_val_str(u));
            sb_put(r.p, (size_t)r.len);
        } else {
            sb_putc('[');
            for (int64_t i = 0; i < arr->len; i++) {
                if (i) sb_puts(", ");
                rt_str r = rt_val_repr(arr_load_elem(arr, i));
                sb_put(r.p, (size_t)r.len);
            }
            sb_putc(']');
        }
    }
    sb_putc(')');
    return rt_val_str(sb_take(mark));
}

static rt_val arr_typecode_get(rt_val *a, int64_t n)
{
    rt_array_obj *arr = arr_self(a, n, "typecode");
    return sys_cstr(arr_tcs[arr->tc].code);
}

static rt_val arr_itemsize_get(rt_val *a, int64_t n)
{
    rt_array_obj *arr = arr_self(a, n, "itemsize");
    return rt_val_int(arr_tcs[arr->tc].itemsize);
}

static rt_val arr_reconstructor(rt_val *a, int64_t n)
{
    if (n != 4) rt_fail_fmt("TypeError", "_array_reconstructor() takes exactly 4 arguments (%lld given)", (long long)n);
    rt_val ctor_args[2] = { a[1], a[3] };
    return rt_val_call(a[0], ctor_args, 2);
}

/* ---------- class & module registration ---------- */

SYS_FUNC(arrf_iter_iter, arr_iter_iter, "arrayiterator.__iter__");
SYS_FUNC(arrf_iter_next, arr_iter_next, "arrayiterator.__next__");
SYS_FUNC(arrf_iter_len_hint, arr_iter_len_hint, "arrayiterator.__length_hint__");

static rt_slot arr_iter_slots[] = {
    IOS("__iter__", arrf_iter_iter),
    IOS("__next__", arrf_iter_next),
    IOS("__length_hint__", arrf_iter_len_hint),
};

static rt_class arr_iter_class = {
    .name = "arrayiterator",
    .slots = arr_iter_slots,
    .nslots = (int32_t)(sizeof arr_iter_slots / sizeof arr_iter_slots[0]),
    .size = sizeof(rt_arr_iter),
};

SYS_FUNC(arrf_len, arr_len, "array.__len__");
SYS_FUNC(arrf_bool, arr_bool, "array.__bool__");
SYS_FUNC(arrf_iter, arr_iter, "array.__iter__");
SYS_FUNC(arrf_contains, arr_contains, "array.__contains__");
SYS_FUNC(arrf_getitem, arr_getitem, "array.__getitem__");
SYS_FUNC(arrf_setitem, arr_setitem, "array.__setitem__");
SYS_FUNC(arrf_delitem, arr_delitem, "array.__delitem__");
SYS_FUNC(arrf_eq, arr_eq, "array.__eq__");
SYS_FUNC(arrf_ne, arr_ne, "array.__ne__");
SYS_FUNC(arrf_lt, arr_lt, "array.__lt__");
SYS_FUNC(arrf_le, arr_le, "array.__le__");
SYS_FUNC(arrf_gt, arr_gt, "array.__gt__");
SYS_FUNC(arrf_ge, arr_ge, "array.__ge__");
SYS_FUNC(arrf_add, arr_add, "array.__add__");
SYS_FUNC(arrf_iadd, arr_iadd, "array.__iadd__");
SYS_FUNC(arrf_mul, arr_mul, "array.__mul__");
SYS_FUNC(arrf_imul, arr_imul, "array.__imul__");
SYS_FUNC(arrf_append, arr_append, "array.append");
SYS_FUNC(arrf_extend, arr_extend, "array.extend");
SYS_FUNC(arrf_insert, arr_insert, "array.insert");
SYS_FUNC(arrf_pop, arr_pop, "array.pop");
SYS_FUNC(arrf_remove, arr_remove, "array.remove");
SYS_FUNC(arrf_index, arr_index, "array.index");
SYS_FUNC(arrf_count, arr_count, "array.count");
SYS_FUNC(arrf_clear, arr_clear, "array.clear");
SYS_FUNC(arrf_reverse, arr_reverse, "array.reverse");
SYS_FUNC(arrf_byteswap, arr_byteswap, "array.byteswap");
SYS_FUNC(arrf_tolist, arr_tolist, "array.tolist");
SYS_FUNC(arrf_tobytes, arr_tobytes, "array.tobytes");
SYS_FUNC(arrf_frombytes, arr_frombytes, "array.frombytes");
SYS_FUNC(arrf_fromlist, arr_fromlist, "array.fromlist");
SYS_FUNC(arrf_fromunicode, arr_fromunicode, "array.fromunicode");
SYS_FUNC(arrf_tounicode, arr_tounicode, "array.tounicode");
SYS_FUNC(arrf_tofile, arr_tofile, "array.tofile");
SYS_FUNC(arrf_fromfile, arr_fromfile, "array.fromfile");
SYS_FUNC(arrf_buffer_info, arr_buffer_info, "array.buffer_info");
SYS_FUNC(arrf_copy, arr_copy, "array.__copy__");
SYS_FUNC(arrf_repr, arr_repr, "array.__repr__");
SYS_FUNC(arrf_typecode, arr_typecode_get, "array.typecode");
SYS_FUNC(arrf_itemsize, arr_itemsize_get, "array.itemsize");
SYS_FUNC(arrf_reconstructor, arr_reconstructor, "_array_reconstructor");

static rt_slot arr_slots[] = {
    IOS("__len__", arrf_len),
    IOS("__bool__", arrf_bool),
    IOS("__iter__", arrf_iter),
    IOS("__contains__", arrf_contains),
    IOS("__getitem__", arrf_getitem),
    IOS("__setitem__", arrf_setitem),
    IOS("__delitem__", arrf_delitem),
    IOS("__eq__", arrf_eq),
    IOS("__ne__", arrf_ne),
    IOS("__lt__", arrf_lt),
    IOS("__le__", arrf_le),
    IOS("__gt__", arrf_gt),
    IOS("__ge__", arrf_ge),
    IOS("__add__", arrf_add),
    IOS("__iadd__", arrf_iadd),
    IOS("__mul__", arrf_mul),
    IOS("__rmul__", arrf_mul),
    IOS("__imul__", arrf_imul),
    IOS("append", arrf_append),
    IOS("extend", arrf_extend),
    IOS("insert", arrf_insert),
    IOS("pop", arrf_pop),
    IOS("remove", arrf_remove),
    IOS("index", arrf_index),
    IOS("count", arrf_count),
    IOS("clear", arrf_clear),
    IOS("reverse", arrf_reverse),
    IOS("byteswap", arrf_byteswap),
    IOS("tolist", arrf_tolist),
    IOS("tobytes", arrf_tobytes),
    IOS("frombytes", arrf_frombytes),
    IOS("fromlist", arrf_fromlist),
    IOS("fromunicode", arrf_fromunicode),
    IOS("tounicode", arrf_tounicode),
    IOS("tofile", arrf_tofile),
    IOS("fromfile", arrf_fromfile),
    IOS("buffer_info", arrf_buffer_info),
    IOS("__copy__", arrf_copy),
    IOS("__deepcopy__", arrf_copy),
    IOS("__repr__", arrf_repr),
};

static rt_class arr_class = {
    .name = "array.array",
    .slots = arr_slots,
    .nslots = (int32_t)(sizeof arr_slots / sizeof arr_slots[0]),
    .size = sizeof(rt_array_obj),
    .construct = arr_construct,
};

static void arr_init_classes(void)
{
    if (arr_classes_ready) return;
    arr_classes_ready = 1;
    rt_cls_enable();
    rt_class_init(&arr_iter_class);
    rt_class_init(&arr_class);
    io_set_prop(&arr_class, "typecode", &arrf_typecode);
    io_set_prop(&arr_class, "itemsize", &arrf_itemsize);
}

static void nm_build_array(rt_obj *m)
{
    arr_init_classes();
    rt_val cls_v = rt_val_class(&arr_class);
    nm_set(m, "array", cls_v);
    nm_set(m, "ArrayType", cls_v);
    rt_tuple *tcs = rt_tuple_new(ARR_TC_COUNT);
    for (int i = 0; i < ARR_TC_COUNT; i++) {
        tcs->items[i] = sys_cstr(arr_tcs[i].code);
    }
    nm_set(m, "typecodes", rt_val_tuple(tcs));
    nm_set(m, "_array_reconstructor", sys_func_val(&arrf_reconstructor));
}

void rt_reg_mod_array(void) { rt_native_register("array", nm_build_array); }
