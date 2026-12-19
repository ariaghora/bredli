/* canopy runtime: native core `_struct` (CPython 3.15.3 Modules/_struct.c).
 * Included by rt_core_struct.c (and rt.c amalgamation). Decoupled via rt_reg_mod__struct() so
 * programs that never import _struct or struct link zero bytes of this translation unit.
 * Plain ISO C11 only: zero compiler extensions, warning-free under -std=c11 -pedantic-errors -Wall -Wextra -Werror. */

#include <limits.h>
#include <math.h>
#include <stddef.h>

#define ST_MAXCACHE 100

typedef struct st_code {
    int64_t offset;
    int64_t count;
    int64_t item_size;
    char code;
    unsigned char le;
    unsigned char native;
} st_code;

typedef struct rt_struct_obj {
    rt_obj hdr;
    rt_str fmt_str;
    int64_t size;
    int64_t len;
    int64_t ncodes;
    st_code *codes;
} rt_struct_obj;

typedef struct rt_st_iter {
    rt_obj hdr;
    rt_struct_obj *st;
    rt_val buf;
    int64_t index;
    int64_t buf_len;
} rt_st_iter;

static rt_class st_error_class;
static rt_class st_struct_class;
static rt_class st_iter_class;
static int st_classes_ready;

static rt_dict *st_cache;
static int st_roots_registered;

static void st_init_classes(void);

static void st_ensure_roots(void)
{
    if (st_roots_registered) return;
    st_roots_registered = 1;
    rt_gc_add_root(&st_cache, sizeof st_cache);
}

static int st_host_little_endian(void)
{
    uint16_t u = 1;
    unsigned char b[2];
    memcpy(b, &u, 2);
    return b[0] == 1;
}

static _Noreturn void st_error(const char *msg)
{
    st_init_classes();
    rt_val arg = sys_cstr(msg);
    rt_raise_val(exc_new_instance(&st_error_class, &arg, 1));
}

static _Noreturn void st_error_fmt(const char *fmt, ...)
{
    char buf[1024];
    va_list ap;
    va_start(ap, fmt);
    int n = vsnprintf(buf, sizeof buf, fmt, ap);
    va_end(ap);
    if (n < 0) buf[0] = '\0';
    st_error(buf);
}

/* ---------- IEEE-754 binary16 (half-precision float) in plain ISO C11 ---------- */

static uint16_t st_double_to_half(double d)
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

static double st_half_to_double(uint16_t h)
{
    uint64_t sign = ((uint64_t)(h & 0x8000u)) << 48;
    unsigned exp = (h >> 10) & 0x1Fu;
    unsigned frac = h & 0x3FFu;
    uint64_t u;

    if (exp == 0) {
        if (frac == 0) {
            u = sign;
        } else {
            int e = -14;
            while ((frac & 0x400u) == 0) {
                frac <<= 1;
                e--;
            }
            frac &= 0x3FFu;
            u = sign | ((uint64_t)(e + 1023) << 52) | ((uint64_t)frac << 42);
        }
    } else if (exp == 31) {
        u = sign | (UINT64_C(0x7FF) << 52) | ((uint64_t)frac << 42);
    } else {
        u = sign | ((uint64_t)(exp - 15 + 1023) << 52) | ((uint64_t)frac << 42);
    }

    double d;
    memcpy(&d, &u, 8);
    return d;
}

/* ---------- endian byte serialization ---------- */

static void st_put_u(unsigned char *dst, uint64_t u, int64_t nbytes, int le)
{
    if (le) {
        for (int64_t i = 0; i < nbytes; i++) {
            dst[i] = (unsigned char)(u & 0xFFu);
            u >>= 8;
        }
    } else {
        for (int64_t i = nbytes - 1; i >= 0; i--) {
            dst[i] = (unsigned char)(u & 0xFFu);
            u >>= 8;
        }
    }
}

static uint64_t st_get_u(const unsigned char *src, int64_t nbytes, int le)
{
    uint64_t u = 0;
    if (le) {
        for (int64_t i = nbytes - 1; i >= 0; i--) {
            u = (u << 8) | (uint64_t)src[i];
        }
    } else {
        for (int64_t i = 0; i < nbytes; i++) {
            u = (u << 8) | (uint64_t)src[i];
        }
    }
    return u;
}

/* ---------- argument conversions ---------- */

static rt_val st_to_intlike(rt_val v)
{
    if (rt_val_is_obj(v)) {
        if (rt_cls_ops && rt_cls_ops->pl_unwrap_tag(&v, RT_T_INT)) {
            return v;
        }
        rt_val out;
        if (rt_obj_special(v, "__index__", NULL, 0, &out)) {
            if (!IS_INTLIKE(out)) {
                rt_fail_fmt("TypeError", "__index__ returned non-int (type %s)", tag_name(out));
            }
            return out;
        }
        st_error("required argument is not an integer");
    }
    if (!IS_INTLIKE(v)) st_error("required argument is not an integer");
    return v;
}

static int64_t st_as_offset(rt_val v)
{
    if (rt_val_is_obj(v)) {
        if (rt_cls_ops && rt_cls_ops->pl_unwrap_tag(&v, RT_T_INT)) {
            /* unwrapped int subclass */
        } else {
            rt_val out;
            if (rt_obj_special(v, "__index__", NULL, 0, &out)) {
                if (!IS_INTLIKE(out)) {
                    rt_fail_fmt("TypeError", "__index__ returned non-int (type %s)", tag_name(out));
                }
                v = out;
            } else {
                rt_fail_fmt("TypeError", "'%s' object cannot be interpreted as an integer", tag_name(v));
            }
        }
    }
    rt_int out;
    if (rt_big_to_i64(v, &out)) return out;
    if (rt_val_is_big(v)) rt_fail("OverflowError", "Python int too large to convert to C ssize_t");
    rt_fail_fmt("TypeError", "'%s' object cannot be interpreted as an integer", tag_name(v));
}

static int64_t st_as_signed(rt_val v, int64_t lo, int64_t hi, char code)
{
    v = st_to_intlike(v);
    int64_t x;
    if (!rt_big_to_i64(v, &x)) {
        st_error_fmt("'%c' format requires %lld <= number <= %lld", code, (long long)lo, (long long)hi);
    }
    if (x < lo || x > hi) {
        st_error_fmt("'%c' format requires %lld <= number <= %lld", code, (long long)lo, (long long)hi);
    }
    return x;
}

static uint64_t st_as_unsigned(rt_val v, uint64_t hi, char code)
{
    v = st_to_intlike(v);
    if (rt_val_is_int(v) || rt_val_is_bool(v)) {
        if (rt_val_i48(v) < 0 || (uint64_t)rt_val_i48(v) > hi) {
            st_error_fmt("'%c' format requires 0 <= number <= %llu", code, (unsigned long long)hi);
        }
        return (uint64_t)rt_val_i48(v);
    }
    /* RT_T_BIG */
    if (!rt_val_big_ptr(v)->neg && rt_val_big_ptr(v)->n <= 2) {
        uint64_t u = (uint64_t)rt_val_big_ptr(v)->d[0] | (rt_val_big_ptr(v)->n == 2 ? ((uint64_t)rt_val_big_ptr(v)->d[1] << 32) : UINT64_C(0));
        if (u <= hi) return u;
    }
    st_error_fmt("'%c' format requires 0 <= number <= %llu", code, (unsigned long long)hi);
}

static double st_big_to_double_safe(rt_val v)
{
    rt_try t;
    rt_try_push(&t);
    if (RT_SETJMP(t.jb) == 0) {
        double d = rt_big_to_double(v);
        rt_try_pop(&t);
        return d;
    } else {
        (void)rt_try_caught(&t);
        st_error("required argument is not a float");
    }
}

static double st_as_double(rt_val v)
{
    if (rt_val_is_float(v)) return rt_val_flt(v);
    if (rt_val_is_int(v) || rt_val_is_bool(v)) return (double)rt_val_i48(v);
    if (rt_val_is_big(v)) return st_big_to_double_safe(v);
    if (rt_val_is_obj(v)) {
        if (rt_cls_ops && rt_cls_ops->pl_unwrap_tag(&v, RT_T_FLOAT)) return rt_val_flt(v);
        if (rt_cls_ops && rt_cls_ops->pl_unwrap_tag(&v, RT_T_INT)) {
            return rt_val_is_big(v) ? st_big_to_double_safe(v) : (double)rt_val_i48(v);
        }
        rt_val r;
        if (rt_obj_special(v, "__float__", NULL, 0, &r)) {
            if (rt_val_is_float(r)) return rt_val_flt(r);
            if (rt_val_is_obj(r) && rt_cls_ops && rt_cls_ops->pl_unwrap_tag(&r, RT_T_FLOAT)) return rt_val_flt(r);
            rt_fail_fmt("TypeError", "%s.__float__() must return a float, not %s", tag_name(v), tag_name(r));
        }
        if (rt_obj_special(v, "__index__", NULL, 0, &r)) {
            if (rt_val_is_int(r) || rt_val_is_bool(r)) return (double)rt_val_i48(r);
            if (rt_val_is_big(r)) return st_big_to_double_safe(r);
            rt_fail_fmt("TypeError", "__index__ returned non-int (type %s)", tag_name(r));
        }
    }
    st_error("required argument is not a float");
}

static void st_as_complex(rt_val v, double *re_out, double *im_out)
{
    if (rt_val_is_complex(v)) {
        *re_out = rt_val_complex_ptr(v)->re;
        *im_out = rt_val_complex_ptr(v)->im;
        return;
    }
    if (rt_val_is_obj(v)) {
        if (rt_cls_ops && rt_cls_ops->pl_unwrap_tag(&v, RT_T_COMPLEX)) {
            *re_out = rt_val_complex_ptr(v)->re;
            *im_out = rt_val_complex_ptr(v)->im;
            return;
        }
        rt_val r;
        if (rt_obj_special(v, "__complex__", NULL, 0, &r)) {
            if (rt_val_is_complex(r)) {
                *re_out = rt_val_complex_ptr(r)->re;
                *im_out = rt_val_complex_ptr(r)->im;
                return;
            }
            if (rt_val_is_obj(r) && rt_cls_ops && rt_cls_ops->pl_unwrap_tag(&r, RT_T_COMPLEX)) {
                *re_out = rt_val_complex_ptr(r)->re;
                *im_out = rt_val_complex_ptr(r)->im;
                return;
            }
            rt_fail_fmt("TypeError", "__complex__ returned non-complex (type %s)", tag_name(r));
        }
    }
    *re_out = st_as_double(v);
    *im_out = 0.0;
}

static void st_bounds_signed(int64_t nbytes, int64_t *lo, int64_t *hi)
{
    if (nbytes == 1) { *lo = -128; *hi = 127; }
    else if (nbytes == 2) { *lo = -32768; *hi = 32767; }
    else if (nbytes == 4) { *lo = -INT64_C(2147483648); *hi = INT64_C(2147483647); }
    else { *lo = INT64_MIN; *hi = INT64_MAX; }
}

static uint64_t st_bound_unsigned(int64_t nbytes)
{
    if (nbytes == 1) return UINT64_C(0xFF);
    if (nbytes == 2) return UINT64_C(0xFFFF);
    if (nbytes == 4) return UINT64_C(0xFFFFFFFF);
    return UINT64_MAX;
}

/* ---------- format string parsing & compilation ---------- */

static int st_is_ws(char c)
{
    return c == ' ' || c == '\t' || c == '\n' || c == '\r' || c == '\v' || c == '\f';
}

static int st_lookup_code(char c, int native, int64_t *size_out, int64_t *align_out)
{
    int64_t sz = 0;
    int64_t al = 1;
    switch (c) {
    case 'x': sz = 1; al = 1; break;
    case 'c': sz = 1; al = 1; break;
    case 's': sz = 1; al = 1; break;
    case 'p': sz = 1; al = 1; break;
    case 'b': sz = native ? (int64_t)sizeof(signed char) : 1; al = native ? (int64_t)_Alignof(signed char) : 1; break;
    case 'B': sz = native ? (int64_t)sizeof(unsigned char) : 1; al = native ? (int64_t)_Alignof(unsigned char) : 1; break;
    case '?': sz = native ? (int64_t)sizeof(_Bool) : 1; al = native ? (int64_t)_Alignof(_Bool) : 1; break;
    case 'h': sz = native ? (int64_t)sizeof(short) : 2; al = native ? (int64_t)_Alignof(short) : 1; break;
    case 'H': sz = native ? (int64_t)sizeof(unsigned short) : 2; al = native ? (int64_t)_Alignof(unsigned short) : 1; break;
    case 'i': sz = native ? (int64_t)sizeof(int) : 4; al = native ? (int64_t)_Alignof(int) : 1; break;
    case 'I': sz = native ? (int64_t)sizeof(unsigned int) : 4; al = native ? (int64_t)_Alignof(unsigned int) : 1; break;
    case 'l': sz = native ? (int64_t)sizeof(long) : 4; al = native ? (int64_t)_Alignof(long) : 1; break;
    case 'L': sz = native ? (int64_t)sizeof(unsigned long) : 4; al = native ? (int64_t)_Alignof(unsigned long) : 1; break;
    case 'q': sz = native ? (int64_t)sizeof(long long) : 8; al = native ? (int64_t)_Alignof(long long) : 1; break;
    case 'Q': sz = native ? (int64_t)sizeof(unsigned long long) : 8; al = native ? (int64_t)_Alignof(unsigned long long) : 1; break;
    case 'n':
        if (!native) return 0;
        sz = (int64_t)sizeof(ptrdiff_t);
        al = (int64_t)_Alignof(ptrdiff_t);
        break;
    case 'N':
        if (!native) return 0;
        sz = (int64_t)sizeof(size_t);
        al = (int64_t)_Alignof(size_t);
        break;
    case 'P':
        if (!native) return 0;
        sz = (int64_t)sizeof(void *);
        al = (int64_t)_Alignof(void *);
        break;
    case 'e': sz = 2; al = native ? 2 : 1; break;
    case 'f': sz = native ? (int64_t)sizeof(float) : 4; al = native ? (int64_t)_Alignof(float) : 1; break;
    case 'd': sz = native ? (int64_t)sizeof(double) : 8; al = native ? (int64_t)_Alignof(double) : 1; break;
    case 'F': sz = native ? (int64_t)(2 * sizeof(float)) : 8; al = native ? (int64_t)_Alignof(float) : 1; break;
    case 'D': sz = native ? (int64_t)(2 * sizeof(double)) : 16; al = native ? (int64_t)_Alignof(double) : 1; break;
    default: return 0;
    }
    *size_out = sz;
    *align_out = al;
    return 1;
}

static rt_str st_extract_fmt(rt_val fmt_v)
{
    const char *raw = NULL;
    int64_t raw_len = 0;
    rt_val u = fmt_v;
    if (rt_val_is_obj(u) && rt_cls_ops) {
        if (!rt_cls_ops->pl_unwrap_tag(&u, RT_T_STR)) {
            rt_cls_ops->pl_unwrap_tag(&u, RT_T_BYTES);
        }
    }
    if (rt_val_is_str(u)) {
        raw = rt_val_str_ptr(u)->p;
        raw_len = rt_val_str_ptr(u)->len;
    } else if (rt_val_is_bytes(u)) {
        raw = (const char *)rt_val_bytes_ptr(u)->p;
        raw_len = rt_val_bytes_ptr(u)->len;
    } else {
        rt_fail_fmt("TypeError", "Struct() argument 1 must be a str or bytes object, not %s", tag_name(fmt_v));
    }
    for (int64_t i = 0; i < raw_len; i++) {
        if (((unsigned char)raw[i]) >= 0x80u) {
            rt_fail("ValueError", "non-ASCII character in struct format");
        }
    }
    return make_str(raw, (size_t)raw_len);
}

static void st_compile_str(rt_struct_obj *s, rt_str fmt)
{
    const char *p = fmt.p ? fmt.p : "";
    int64_t n = fmt.len;
    int host_le = st_host_little_endian();
    int native = 1;
    int le = host_le;
    int64_t pos = 0;

    if (n > 0) {
        switch (p[0]) {
        case '@': native = 1; le = host_le; pos = 1; break;
        case '=': native = 0; le = host_le; pos = 1; break;
        case '<': native = 0; le = 1; pos = 1; break;
        case '>': case '!': native = 0; le = 0; pos = 1; break;
        default: break;
        }
    }

    int64_t cap = 8;
    int64_t ncodes = 0;
    st_code *codes = rt_alloc_atomic((size_t)cap * sizeof(st_code));
    int64_t cur_size = 0;
    int64_t cur_len = 0;

    while (pos < n) {
        while (pos < n && st_is_ws(p[pos])) pos++;
        if (pos >= n) break;

        int64_t count = 1;
        if (p[pos] >= '0' && p[pos] <= '9') {
            count = 0;
            while (pos < n && p[pos] >= '0' && p[pos] <= '9') {
                int d = p[pos] - '0';
                if (count > (INT64_MAX - d) / 10) st_error("total struct size too long");
                count = count * 10 + d;
                pos++;
            }
            if (pos >= n) st_error("repeat count given without format specifier");
        }

        char c = p[pos++];
        if (c == 'Z' && pos < n && (p[pos] == 'f' || p[pos] == 'd')) {
            c = (p[pos++] == 'f') ? 'F' : 'D';
        }
        int64_t item_sz = 0, align = 1;
        if (!st_lookup_code(c, native, &item_sz, &align)) {
            st_error("bad char in struct format");
        }

        if (align > 1) {
            int64_t rem = cur_size % align;
            if (rem != 0) {
                int64_t pad = align - rem;
                if (cur_size > INT64_MAX - pad) st_error("total struct size too long");
                cur_size += pad;
            }
        }

        if (count > 0 && item_sz > 0) {
            if (count > (INT64_MAX - cur_size) / item_sz) st_error("total struct size too long");
        }

        int64_t total_bytes = count * item_sz;
        int64_t item_add = 0;
        if (c == 's' || c == 'p') item_add = 1;
        else if (c == 'x') item_add = 0;
        else item_add = count;

        if (cur_len > INT64_MAX - item_add) st_error("total struct size too long");

        if (count > 0 || c == 's' || c == 'p') {
            if (ncodes >= cap) {
                int64_t ncap = cap * 2;
                st_code *nc = rt_alloc_atomic((size_t)ncap * sizeof(st_code));
                memcpy(nc, codes, (size_t)ncodes * sizeof(st_code));
                codes = nc;
                cap = ncap;
            }
            codes[ncodes].offset = cur_size;
            codes[ncodes].count = count;
            codes[ncodes].item_size = item_sz;
            codes[ncodes].code = c;
            codes[ncodes].le = (unsigned char)le;
            codes[ncodes].native = (unsigned char)native;
            ncodes++;
        }

        cur_size += total_bytes;
        cur_len += item_add;
    }

    s->fmt_str = fmt;
    s->size = cur_size;
    s->len = cur_len;
    s->ncodes = ncodes;
    s->codes = codes;
}

static rt_struct_obj *st_get_cached(rt_val fmt_v)
{
    st_init_classes();
    st_ensure_roots();
    rt_str fmt = st_extract_fmt(fmt_v);
    rt_val key = rt_val_str(fmt);

    if (!st_cache) st_cache = rt_dict_new();
    rt_val found;
    if (rt_dict_lookup(st_cache, key, &found)) {
        return (rt_struct_obj *)rt_val_obj_ptr(found);
    }

    rt_struct_obj *s = (rt_struct_obj *)rt_obj_new(&st_struct_class, sizeof(rt_struct_obj));
    st_compile_str(s, fmt);

    if (st_cache->len >= ST_MAXCACHE) {
        st_cache = rt_dict_new();
    }
    rt_dict_set(st_cache, key, rt_val_obj(&s->hdr));
    return s;
}

/* ---------- packing ---------- */

static void st_pack_one_bytes(unsigned char *dst, rt_val v, int64_t count, char code)
{
    rt_val u = v;
    if (rt_val_is_obj(u) && rt_cls_ops) {
        if (!rt_cls_ops->pl_unwrap_tag(&u, RT_T_BYTES)) {
            rt_cls_ops->pl_unwrap_tag(&u, RT_T_BYTEARRAY);
        }
    }
    if (!rt_val_is_bytes(u) && !rt_val_is_bytearray(u)) {
        st_error("argument for 's' must be a bytes object");
    }
    const unsigned char *src = rt_val_bytes_ptr(u)->p;
    int64_t slen = rt_val_bytes_ptr(u)->len;

    if (code == 's') {
        int64_t copy_n = slen < count ? slen : count;
        if (copy_n > 0) memcpy(dst, src, (size_t)copy_n);
        if (count > copy_n) memset(dst + copy_n, 0, (size_t)(count - copy_n));
    } else {
        /* 'p': Pascal string */
        if (count <= 0) return;
        int64_t max_payload = count - 1;
        int64_t copy_n = slen < max_payload ? slen : max_payload;
        unsigned char len_byte = (unsigned char)(copy_n > 255 ? 255 : copy_n);
        dst[0] = len_byte;
        if (copy_n > 0) memcpy(dst + 1, src, (size_t)copy_n);
        if (max_payload > copy_n) memset(dst + 1 + copy_n, 0, (size_t)(max_payload - copy_n));
    }
}

static void st_pack_buf(const rt_struct_obj *s, unsigned char *out, rt_val *vals, int64_t nvals)
{
    if (nvals != s->len) {
        st_error_fmt("pack expected %lld items for packing (got %lld)", (long long)s->len, (long long)nvals);
    }
    int64_t arg_i = 0;
    int64_t prev_end = 0;

    for (int64_t ci = 0; ci < s->ncodes; ci++) {
        const st_code *e = &s->codes[ci];
        if (e->offset > prev_end) {
            memset(out + prev_end, 0, (size_t)(e->offset - prev_end));
        }
        unsigned char *dst = out + e->offset;
        int le = e->le;
        int64_t isz = e->item_size;

        switch (e->code) {
        case 'x':
            if (e->count > 0) memset(dst, 0, (size_t)e->count);
            break;
        case 's':
        case 'p':
            st_pack_one_bytes(dst, vals[arg_i++], e->count, e->code);
            break;
        case 'c':
            for (int64_t k = 0; k < e->count; k++) {
                rt_val v = vals[arg_i++];
                if (rt_val_is_obj(v) && rt_cls_ops) rt_cls_ops->pl_unwrap_tag(&v, RT_T_BYTES);
                if (!rt_val_is_bytes(v) || rt_val_bytes_ptr(v)->len != 1) {
                    st_error("char format requires a bytes object of length 1");
                }
                dst[k] = rt_val_bytes_ptr(v)->p[0];
            }
            break;
        case '?':
            for (int64_t k = 0; k < e->count; k++) {
                unsigned char b = rt_val_truthy(vals[arg_i++]) ? 1u : 0u;
                memset(dst + k * isz, 0, (size_t)isz);
                dst[k * isz] = b;
            }
            break;
        case 'b':
        case 'h':
        case 'i':
        case 'l':
        case 'q':
        case 'n': {
            int64_t lo, hi;
            st_bounds_signed(isz, &lo, &hi);
            for (int64_t k = 0; k < e->count; k++) {
                int64_t sv = st_as_signed(vals[arg_i++], lo, hi, e->code);
                uint64_t uv;
                memcpy(&uv, &sv, 8);
                st_put_u(dst + k * isz, uv, isz, le);
            }
            break;
        }
        case 'B':
        case 'H':
        case 'I':
        case 'L':
        case 'Q':
        case 'N':
        case 'P': {
            uint64_t hi = st_bound_unsigned(isz);
            for (int64_t k = 0; k < e->count; k++) {
                uint64_t uv = st_as_unsigned(vals[arg_i++], hi, e->code);
                st_put_u(dst + k * isz, uv, isz, le);
            }
            break;
        }
        case 'e':
            for (int64_t k = 0; k < e->count; k++) {
                double d = st_as_double(vals[arg_i++]);
                uint16_t h = st_double_to_half(d);
                st_put_u(dst + k * 2, (uint64_t)h, 2, le);
            }
            break;
        case 'f':
            for (int64_t k = 0; k < e->count; k++) {
                double d = st_as_double(vals[arg_i++]);
                float f = (float)d;
                if (isfinite(d) && !isfinite(f)) {
                    rt_fail("OverflowError", "float too large to pack with f format");
                }
                uint32_t bits;
                memcpy(&bits, &f, 4);
                st_put_u(dst + k * 4, (uint64_t)bits, 4, le);
            }
            break;
        case 'd':
            for (int64_t k = 0; k < e->count; k++) {
                double d = st_as_double(vals[arg_i++]);
                uint64_t bits;
                memcpy(&bits, &d, 8);
                st_put_u(dst + k * 8, bits, 8, le);
            }
            break;
        case 'F':
            for (int64_t k = 0; k < e->count; k++) {
                double re, im;
                st_as_complex(vals[arg_i++], &re, &im);
                float fre = (float)re;
                float fim = (float)im;
                uint32_t bre, bim;
                memcpy(&bre, &fre, 4);
                memcpy(&bim, &fim, 4);
                st_put_u(dst + k * 8, (uint64_t)bre, 4, le);
                st_put_u(dst + k * 8 + 4, (uint64_t)bim, 4, le);
            }
            break;
        case 'D':
            for (int64_t k = 0; k < e->count; k++) {
                double re, im;
                st_as_complex(vals[arg_i++], &re, &im);
                uint64_t bre, bim;
                memcpy(&bre, &re, 8);
                memcpy(&bim, &im, 8);
                st_put_u(dst + k * 16, bre, 8, le);
                st_put_u(dst + k * 16 + 8, bim, 8, le);
            }
            break;
        default:
            break;
        }
        prev_end = e->offset + e->count * isz;
    }

    if (s->size > prev_end) {
        memset(out + prev_end, 0, (size_t)(s->size - prev_end));
    }
}

static rt_val st_do_pack(const rt_struct_obj *s, rt_val *vals, int64_t nvals)
{
    if (nvals != s->len) {
        st_error_fmt("pack expected %lld items for packing (got %lld)", (long long)s->len, (long long)nvals);
    }
    if (s->size == 0) {
        /* Still validate arguments (e.g. '0s' requires bytes) */
        unsigned char dummy = 0;
        st_pack_buf(s, &dummy, vals, nvals);
        return rt_bytes_from("", 0);
    }
    unsigned char *buf = rt_alloc_atomic((size_t)s->size);
    st_pack_buf(s, buf, vals, nvals);
    return rt_bytes_from(buf, s->size);
}

static rt_val st_do_pack_into(const rt_struct_obj *s, rt_val buf_v, rt_val off_v, rt_val *vals, int64_t nvals, int arg_idx)
{
    if (!rt_val_is_bytearray(buf_v) && !(rt_val_is_memview(buf_v) && !rt_val_bytes_ptr(buf_v)->ro && !by_strided(buf_v))) {
        rt_fail_fmt("TypeError", "pack_into() argument %d must be read-write bytes-like object, not %s", arg_idx, tag_name(buf_v));
    }
    unsigned char *dst = rt_val_bytes_ptr(buf_v)->p;
    int64_t buf_len = rt_val_bytes_ptr(buf_v)->len;
    int64_t orig_offset = st_as_offset(off_v);
    int64_t offset = orig_offset;
    if (offset < 0) offset += buf_len;
    if (offset < 0) {
        st_error_fmt("offset %lld out of range for %lld-byte buffer", (long long)orig_offset, (long long)buf_len);
    }
    if (offset > buf_len || buf_len - offset < s->size) {
        if (orig_offset < 0) {
            st_error_fmt("no space to pack %lld bytes at offset %lld", (long long)s->size, (long long)orig_offset);
        }
        int64_t needed = (s->size > INT64_MAX - offset) ? INT64_MAX : (offset + s->size);
        st_error_fmt("pack_into requires a buffer of at least %lld bytes for packing %lld bytes at offset %lld (actual buffer size is %lld)",
            (long long)needed, (long long)s->size, (long long)orig_offset, (long long)buf_len);
    }
    if (nvals != s->len) {
        st_error_fmt("pack_into expected %lld items for packing (got %lld)", (long long)s->len, (long long)nvals);
    }
    if (s->size == 0) {
        unsigned char dummy = 0;
        st_pack_buf(s, &dummy, vals, nvals);
    } else {
        st_pack_buf(s, dst + offset, vals, nvals);
    }
    return rt_val_none();
}

/* ---------- unpacking ---------- */

static void st_need_ro_buf(rt_val v, const unsigned char **p_out, int64_t *n_out)
{
    if (!RT_BYTESLIKE_P(v)) {
        rt_fail_fmt("TypeError", "a bytes-like object is required, not '%s'", tag_name(v));
    }
    if (by_strided(v)) by_not_contiguous();
    *p_out = rt_val_bytes_ptr(v)->p;
    *n_out = rt_val_bytes_ptr(v)->len;
}

static rt_val st_unpack_buf(const rt_struct_obj *s, const unsigned char *in)
{
    rt_tuple *res = rt_tuple_new(s->len);
    int64_t out_i = 0;

    for (int64_t ci = 0; ci < s->ncodes; ci++) {
        const st_code *e = &s->codes[ci];
        const unsigned char *src = in + e->offset;
        int le = e->le;
        int64_t isz = e->item_size;

        switch (e->code) {
        case 'x':
            break;
        case 's':
            res->items[out_i++] = rt_bytes_from(src, e->count);
            break;
        case 'p': {
            if (e->count <= 1) {
                res->items[out_i++] = rt_bytes_from("", 0);
            } else {
                int64_t plen = (int64_t)src[0];
                if (plen > e->count - 1) plen = e->count - 1;
                res->items[out_i++] = rt_bytes_from(src + 1, plen);
            }
            break;
        }
        case 'c':
            for (int64_t k = 0; k < e->count; k++) {
                res->items[out_i++] = rt_bytes_from(src + k, 1);
            }
            break;
        case '?':
            for (int64_t k = 0; k < e->count; k++) {
                int nonzero = 0;
                for (int64_t j = 0; j < isz; j++) {
                    if (src[k * isz + j] != 0) { nonzero = 1; break; }
                }
                res->items[out_i++] = rt_val_bool(nonzero);
            }
            break;
        case 'b':
        case 'h':
        case 'i':
        case 'l':
        case 'q':
        case 'n':
            for (int64_t k = 0; k < e->count; k++) {
                uint64_t u = st_get_u(src + k * isz, isz, le);
                if (isz < 8) {
                    uint64_t sbit = UINT64_C(1) << (isz * 8 - 1);
                    if (u & sbit) u |= ~((sbit << 1) - 1);
                }
                int64_t sv;
                memcpy(&sv, &u, 8);
                res->items[out_i++] = rt_val_int(sv);
            }
            break;
        case 'B':
        case 'H':
        case 'I':
        case 'L':
        case 'Q':
        case 'N':
        case 'P':
            for (int64_t k = 0; k < e->count; k++) {
                uint64_t u = st_get_u(src + k * isz, isz, le);
                if (u <= (uint64_t)INT64_MAX) {
                    res->items[out_i++] = rt_val_int((rt_int)u);
                } else {
                    res->items[out_i++] = rt_big_from_u64(u, 0);
                }
            }
            break;
        case 'e':
            for (int64_t k = 0; k < e->count; k++) {
                uint16_t h = (uint16_t)st_get_u(src + k * 2, 2, le);
                res->items[out_i++] = rt_val_float(st_half_to_double(h));
            }
            break;
        case 'f':
            for (int64_t k = 0; k < e->count; k++) {
                uint32_t bits = (uint32_t)st_get_u(src + k * 4, 4, le);
                float f;
                memcpy(&f, &bits, 4);
                res->items[out_i++] = rt_val_float((double)f);
            }
            break;
        case 'd':
            for (int64_t k = 0; k < e->count; k++) {
                uint64_t bits = st_get_u(src + k * 8, 8, le);
                double d;
                memcpy(&d, &bits, 8);
                res->items[out_i++] = rt_val_float(d);
            }
            break;
        case 'F':
            for (int64_t k = 0; k < e->count; k++) {
                uint32_t bre = (uint32_t)st_get_u(src + k * 8, 4, le);
                uint32_t bim = (uint32_t)st_get_u(src + k * 8 + 4, 4, le);
                float fre, fim;
                memcpy(&fre, &bre, 4);
                memcpy(&fim, &bim, 4);
                res->items[out_i++] = rt_val_complex((double)fre, (double)fim);
            }
            break;
        case 'D':
            for (int64_t k = 0; k < e->count; k++) {
                uint64_t bre = st_get_u(src + k * 16, 8, le);
                uint64_t bim = st_get_u(src + k * 16 + 8, 8, le);
                double re, im;
                memcpy(&re, &bre, 8);
                memcpy(&im, &bim, 8);
                res->items[out_i++] = rt_val_complex(re, im);
            }
            break;
        default:
            break;
        }
    }

    return rt_val_tuple(res);
}

static rt_val st_do_unpack(const rt_struct_obj *s, rt_val buf_v)
{
    const unsigned char *p;
    int64_t n;
    st_need_ro_buf(buf_v, &p, &n);
    if (n != s->size) {
        st_error_fmt("unpack requires a buffer of %lld bytes", (long long)s->size);
    }
    return st_unpack_buf(s, p);
}

static rt_val st_do_unpack_from(const rt_struct_obj *s, rt_val buf_v, rt_val off_v)
{
    const unsigned char *p;
    int64_t buf_len;
    st_need_ro_buf(buf_v, &p, &buf_len);
    int64_t orig_offset = st_as_offset(off_v);
    int64_t offset = orig_offset;
    if (offset < 0) offset += buf_len;
    if (offset < 0) {
        st_error_fmt("offset %lld out of range for %lld-byte buffer", (long long)orig_offset, (long long)buf_len);
    }
    if (offset > buf_len || buf_len - offset < s->size) {
        if (orig_offset < 0) {
            st_error_fmt("not enough data to unpack %lld bytes at offset %lld", (long long)s->size, (long long)orig_offset);
        }
        int64_t needed = (s->size > INT64_MAX - offset) ? INT64_MAX : (offset + s->size);
        st_error_fmt("unpack_from requires a buffer of at least %lld bytes for unpacking %lld bytes at offset %lld (actual buffer size is %lld)",
            (long long)needed, (long long)s->size, (long long)orig_offset, (long long)buf_len);
    }
    return st_unpack_buf(s, p + offset);
}

/* ---------- unpack_iterator ---------- */

static rt_st_iter *st_iter_self(rt_val *a, int64_t n, const char *meth)
{
    if (n < 1 || !rt_val_is_obj(a[0]) || !rt_class_is_subclass(rt_val_obj_ptr(a[0])->cls, &st_iter_class)) {
        rt_fail_fmt("TypeError", "descriptor '%s' requires a '_struct.unpack_iterator' object", meth);
    }
    return (rt_st_iter *)rt_val_obj_ptr(a[0]);
}

static rt_val st_iter_iter(rt_val *a, int64_t n)
{
    (void)st_iter_self(a, n, "__iter__");
    return a[0];
}

static rt_val st_iter_next(rt_val *a, int64_t n)
{
    rt_st_iter *it = st_iter_self(a, n, "__next__");
    if (!it->st || it->index >= it->buf_len) {
        rt_fail("StopIteration", "");
    }
    const unsigned char *p = rt_val_bytes_ptr(it->buf)->p;
    int64_t cur_len = rt_val_bytes_ptr(it->buf)->len;
    if (it->index + it->st->size > cur_len) {
        it->index = it->buf_len;
        rt_fail("StopIteration", "");
    }
    rt_val res = st_unpack_buf(it->st, p + it->index);
    it->index += it->st->size;
    return res;
}

static rt_val st_iter_length_hint(rt_val *a, int64_t n)
{
    rt_st_iter *it = st_iter_self(a, n, "__length_hint__");
    if (!it->st || it->st->size <= 0 || it->index >= it->buf_len) {
        return rt_val_int(0);
    }
    return rt_val_int((it->buf_len - it->index) / it->st->size);
}

static rt_val st_do_iter_unpack(rt_struct_obj *s, rt_val buf_v)
{
    if (s->size == 0) {
        st_error("cannot iteratively unpack with a struct of length 0");
    }
    const unsigned char *p;
    int64_t n;
    st_need_ro_buf(buf_v, &p, &n);
    (void)p;
    if (n % s->size != 0) {
        st_error_fmt("iterative unpacking requires a buffer of a multiple of %lld bytes", (long long)s->size);
    }
    st_init_classes();
    rt_st_iter *it = (rt_st_iter *)rt_obj_new(&st_iter_class, sizeof(rt_st_iter));
    it->st = s;
    it->buf = buf_v;
    it->index = 0;
    it->buf_len = n;
    return rt_val_obj(&it->hdr);
}

/* ---------- Struct methods & properties ---------- */

static rt_struct_obj *st_struct_self(rt_val *a, int64_t n, const char *meth)
{
    if (n < 1 || !rt_val_is_obj(a[0]) || !rt_class_is_subclass(rt_val_obj_ptr(a[0])->cls, &st_struct_class)) {
        rt_fail_fmt("TypeError", "descriptor '%s' requires a '_struct.Struct' object", meth);
    }
    return (rt_struct_obj *)rt_val_obj_ptr(a[0]);
}

static rt_val st_s_init(rt_val *a, int64_t n)
{
    rt_struct_obj *s = st_struct_self(a, n, "__init__");
    if (n != 2) rt_fail_fmt("TypeError", "Struct() takes exactly 1 argument (%lld given)", (long long)(n - 1));
    rt_str fmt = st_extract_fmt(a[1]);
    st_compile_str(s, fmt);
    return rt_val_none();
}

static rt_val st_s_format(rt_val *a, int64_t n)
{
    rt_struct_obj *s = st_struct_self(a, n, "format");
    return rt_val_str(s->fmt_str);
}

static rt_val st_s_size(rt_val *a, int64_t n)
{
    rt_struct_obj *s = st_struct_self(a, n, "size");
    return rt_val_int(s->size);
}

static rt_val st_s_pack(rt_val *a, int64_t n)
{
    rt_struct_obj *s = st_struct_self(a, n, "pack");
    return st_do_pack(s, a + 1, n - 1);
}

static rt_val st_s_pack_into(rt_val *a, int64_t n)
{
    rt_struct_obj *s = st_struct_self(a, n, "pack_into");
    if (n < 3) st_error("pack_into expected at least 2 arguments");
    return st_do_pack_into(s, a[1], a[2], a + 3, n - 3, 1);
}

static rt_val st_s_unpack(rt_val *a, int64_t n)
{
    rt_struct_obj *s = st_struct_self(a, n, "unpack");
    if (n != 2) rt_fail_fmt("TypeError", "unpack() takes exactly one argument (%lld given)", (long long)(n - 1));
    return st_do_unpack(s, a[1]);
}

static rt_val st_s_unpack_from(rt_val *a, int64_t n)
{
    /* rt_sig: (self, /, buffer, offset=0) */
    rt_struct_obj *s = st_struct_self(a, n, "unpack_from");
    return st_do_unpack_from(s, a[1], a[2]);
}

static rt_val st_s_iter_unpack(rt_val *a, int64_t n)
{
    rt_struct_obj *s = st_struct_self(a, n, "iter_unpack");
    if (n != 2) rt_fail_fmt("TypeError", "iter_unpack() takes exactly one argument (%lld given)", (long long)(n - 1));
    return st_do_iter_unpack(s, a[1]);
}

static rt_val st_s_repr(rt_val *a, int64_t n)
{
    rt_struct_obj *s = st_struct_self(a, n, "__repr__");
    rt_str r = rt_val_repr(rt_val_str(s->fmt_str));
    size_t total = 7 + (size_t)r.len + 1;
    char *buf = rt_alloc_atomic(total + 1);
    memcpy(buf, "Struct(", 7);
    if (r.len > 0) memcpy(buf + 7, r.p, (size_t)r.len);
    buf[7 + (size_t)r.len] = ')';
    buf[total] = '\0';
    return rt_val_str((rt_str){ buf, (int64_t)total });
}

static rt_val st_s_sizeof(rt_val *a, int64_t n)
{
    rt_struct_obj *s = st_struct_self(a, n, "__sizeof__");
    int64_t sz = (int64_t)(sizeof(rt_struct_obj) + (size_t)s->ncodes * sizeof(st_code));
    return rt_val_int(sz);
}

/* ---------- module-level functions ---------- */

static rt_val st_mod_calcsize(rt_val *a, int64_t n)
{
    if (n != 1) rt_fail_fmt("TypeError", "calcsize() takes exactly one argument (%lld given)", (long long)n);
    rt_struct_obj *s = st_get_cached(a[0]);
    return rt_val_int(s->size);
}

static rt_val st_mod_pack(rt_val *a, int64_t n)
{
    if (n < 1) rt_fail("TypeError", "pack expected at least 1 argument, got 0");
    rt_struct_obj *s = st_get_cached(a[0]);
    return st_do_pack(s, a + 1, n - 1);
}

static rt_val st_mod_pack_into(rt_val *a, int64_t n)
{
    if (n < 3) rt_fail_fmt("TypeError", "pack_into expected at least 3 arguments, got %lld", (long long)n);
    rt_struct_obj *s = st_get_cached(a[0]);
    return st_do_pack_into(s, a[1], a[2], a + 3, n - 3, 2);
}

static rt_val st_mod_unpack(rt_val *a, int64_t n)
{
    if (n != 2) rt_fail_fmt("TypeError", "unpack expected 2 arguments, got %lld", (long long)n);
    rt_struct_obj *s = st_get_cached(a[0]);
    return st_do_unpack(s, a[1]);
}

static rt_val st_mod_unpack_from(rt_val *a, int64_t n)
{
    /* rt_sig: (format, /, buffer, offset=0) */
    (void)n;
    rt_struct_obj *s = st_get_cached(a[0]);
    return st_do_unpack_from(s, a[1], a[2]);
}

static rt_val st_mod_iter_unpack(rt_val *a, int64_t n)
{
    if (n != 2) rt_fail_fmt("TypeError", "iter_unpack expected 2 arguments, got %lld", (long long)n);
    rt_struct_obj *s = st_get_cached(a[0]);
    return st_do_iter_unpack(s, a[1]);
}

static rt_val st_mod_clearcache(rt_val *a, int64_t n)
{
    (void)a;
    if (n != 0) rt_fail_fmt("TypeError", "_clearcache() takes no arguments (%lld given)", (long long)n);
    st_ensure_roots();
    st_cache = NULL;
    return rt_val_none();
}

/* ---------- class descriptors & module registration ---------- */

static rt_val st_zero_default[1] = { RT_VAL_INT_INIT(0) };
static const rt_sig st_pos1_sig = { .nposonly = 1, .nkwonly = 0, .varargs = 0, .varkw = 0 };

static const char *const st_init_pnames[] = { "self", "format" };
static rt_func stf_s_init = {
    .fn = st_s_init, .name = "Struct.__init__", .nparams = 2, .ndefaults = 0, .defaults = NULL, .pnames = st_init_pnames
};
SYS_FUNC(stf_s_format, st_s_format, "Struct.format");
SYS_FUNC(stf_s_size, st_s_size, "Struct.size");
SYS_FUNC(stf_s_pack, st_s_pack, "Struct.pack");
SYS_FUNC(stf_s_pack_into, st_s_pack_into, "Struct.pack_into");
SYS_FUNC(stf_s_unpack, st_s_unpack, "Struct.unpack");
static const char *const st_s_unpack_from_pnames[] = { "self", "buffer", "offset" };
static rt_func stf_s_unpack_from = {
    .fn = st_s_unpack_from, .name = "Struct.unpack_from", .nparams = 3, .ndefaults = 1, .defaults = st_zero_default,
    .pnames = st_s_unpack_from_pnames, .sig = &st_pos1_sig
};
SYS_FUNC(stf_s_iter_unpack, st_s_iter_unpack, "Struct.iter_unpack");
SYS_FUNC(stf_s_repr, st_s_repr, "Struct.__repr__");
SYS_FUNC(stf_s_sizeof, st_s_sizeof, "Struct.__sizeof__");

static rt_slot st_struct_slots[] = {
    IOS("__init__", stf_s_init),
    IOS("pack", stf_s_pack),
    IOS("pack_into", stf_s_pack_into),
    IOS("unpack", stf_s_unpack),
    IOS("unpack_from", stf_s_unpack_from),
    IOS("iter_unpack", stf_s_iter_unpack),
    IOS("__repr__", stf_s_repr),
    IOS("__sizeof__", stf_s_sizeof),
};

SYS_FUNC(stf_iter_iter, st_iter_iter, "unpack_iterator.__iter__");
SYS_FUNC(stf_iter_next, st_iter_next, "unpack_iterator.__next__");
SYS_FUNC(stf_iter_length_hint, st_iter_length_hint, "unpack_iterator.__length_hint__");

static rt_slot st_iter_slots[] = {
    IOS("__iter__", stf_iter_iter),
    IOS("__next__", stf_iter_next),
    IOS("__length_hint__", stf_iter_length_hint),
};

static rt_class *st_err_bases[1] = { &rt_exc_Exception };

static rt_class st_error_class = {
    .name = "error",
    .size = sizeof(struct rt_exc),
    .bases = st_err_bases,
    .nbases = 1,
};

static rt_class st_struct_class = {
    .name = "Struct",
    .slots = st_struct_slots,
    .nslots = (int32_t)(sizeof st_struct_slots / sizeof st_struct_slots[0]),
    .size = sizeof(rt_struct_obj),
};

static rt_class st_iter_class = {
    .name = "unpack_iterator",
    .slots = st_iter_slots,
    .nslots = (int32_t)(sizeof st_iter_slots / sizeof st_iter_slots[0]),
    .size = sizeof(rt_st_iter),
};

static rt_func stf_calcsize = { .fn = st_mod_calcsize, .name = "calcsize", .nparams = -1, .has_env = RT_FUNC_NOBIND };
static rt_func stf_pack = { .fn = st_mod_pack, .name = "pack", .nparams = -1, .has_env = RT_FUNC_NOBIND };
static rt_func stf_pack_into = { .fn = st_mod_pack_into, .name = "pack_into", .nparams = -1, .has_env = RT_FUNC_NOBIND };
static rt_func stf_unpack = { .fn = st_mod_unpack, .name = "unpack", .nparams = -1, .has_env = RT_FUNC_NOBIND };
static const char *const st_mod_unpack_from_pnames[] = { "format", "buffer", "offset" };
static rt_func stf_unpack_from = {
    .fn = st_mod_unpack_from, .name = "unpack_from", .nparams = 3, .ndefaults = 1, .defaults = st_zero_default,
    .pnames = st_mod_unpack_from_pnames, .has_env = RT_FUNC_NOBIND, .sig = &st_pos1_sig
};
static rt_func stf_iter_unpack = { .fn = st_mod_iter_unpack, .name = "iter_unpack", .nparams = -1, .has_env = RT_FUNC_NOBIND };
static rt_func stf_clearcache = { .fn = st_mod_clearcache, .name = "_clearcache", .nparams = -1, .has_env = RT_FUNC_NOBIND };

static void st_init_classes(void)
{
    if (st_classes_ready) return;
    st_classes_ready = 1;
    st_ensure_roots();
    rt_class_init(&st_error_class);
    rt_class_init(&st_struct_class);
    rt_class_init(&st_iter_class);
    io_set_prop(&st_struct_class, "format", &stf_s_format);
    io_set_prop(&st_struct_class, "size", &stf_s_size);
    ntab_put((ntab **)&st_error_class.extra, rt_name_c("__module__"), sys_cstr("struct"));
    ntab_put((ntab **)&st_struct_class.extra, rt_name_c("__module__"), sys_cstr("_struct"));
    ntab_put((ntab **)&st_iter_class.extra, rt_name_c("__module__"), sys_cstr("_struct"));
}

static void nm_build__struct(rt_obj *m)
{
    static const char doc[] =
        "Functions to convert between Python values and C structs.\n"
        "Python bytes objects are used to hold the data representing the C struct.\n"
        "The format string (explained below) describes the layout of data\n"
        "in the C struct.\n"
        "\n"
        "The optional first format char indicates byte order, size and alignment:\n"
        "  @: native order, size & alignment (default)\n"
        "  =: native order, std. size & alignment\n"
        "  <: little-endian, std. size & alignment\n"
        "  >: big-endian, std. size & alignment\n"
        "  !: same as >\n"
        "\n"
        "The remaining characters indicate types of args and must match exactly;\n"
        "these can be preceded by a decimal repeat count:\n"
        "  x: pad byte (no data); c: char; b: signed byte; B: unsigned byte;\n"
        "  ?: _Bool; h: short; H: unsigned short; i: int; I: unsigned int;\n"
        "  l: long; L: unsigned long; q: long long; Q: unsigned long long;\n"
        "  f: float; d: double; e: half-float;\n"
        "  F: float complex; D: double complex.\n"
        "Special cases (preceding decimal count indicates length):\n"
        "  s: byte string (array of char); p: Pascal string (with count byte).\n"
        "Special cases (only available in native format):\n"
        "  n: ssize_t; N: size_t;\n"
        "  P: an integer type that is wide enough to hold a pointer.\n"
        "Whitespace between formats is ignored.\n"
        "\n"
        "The variable struct.error is an exception raised on errors.\n";
    st_init_classes();
    nm_set(m, "__doc__", rt_val_str((rt_str){ doc, (int64_t)(sizeof doc - 1) }));
    nm_set(m, "Struct", rt_val_class(&st_struct_class));
    nm_set(m, "error", rt_val_class(&st_error_class));
    nm_set(m, "calcsize", sys_func_val(&stf_calcsize));
    nm_set(m, "pack", sys_func_val(&stf_pack));
    nm_set(m, "pack_into", sys_func_val(&stf_pack_into));
    nm_set(m, "unpack", sys_func_val(&stf_unpack));
    nm_set(m, "unpack_from", sys_func_val(&stf_unpack_from));
    nm_set(m, "iter_unpack", sys_func_val(&stf_iter_unpack));
    nm_set(m, "_clearcache", sys_func_val(&stf_clearcache));
}

void rt_reg_mod__struct(void)
{
    rt_native_register("_struct", nm_build__struct);
}
