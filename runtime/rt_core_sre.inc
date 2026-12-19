/* canopy runtime: native core `_sre` (CPython 3.15.3 SRE regex engine in plain ISO C11).
 * Included by rt_core_sre.c (and rt.c amalgamation). Decoupled via rt_reg_mod__sre() so
 * programs that do not import _sre pull in zero bytes of _sre code or Unicode tables. */

/* ---------- CPython 3.15.3 SRE constants (Lib/re/_constants.py) ---------- */

#define SRE_CODESIZE    4
#define SRE_MAGIC       20230612
#define SRE_MAXREPEAT   0xFFFFFFFFu
#define SRE_MAXGROUPS   0x3FFFFFFFu

/* Opcodes */
enum {
    SRE_OP_FAILURE = 0,
    SRE_OP_SUCCESS = 1,
    SRE_OP_ANY = 2,
    SRE_OP_ANY_ALL = 3,
    SRE_OP_ASSERT = 4,
    SRE_OP_ASSERT_NOT = 5,
    SRE_OP_AT = 6,
    SRE_OP_BRANCH = 7,
    SRE_OP_CATEGORY = 8,
    SRE_OP_CHARSET = 9,
    SRE_OP_BIGCHARSET = 10,
    SRE_OP_GROUPREF = 11,
    SRE_OP_GROUPREF_EXISTS = 12,
    SRE_OP_IN = 13,
    SRE_OP_INFO = 14,
    SRE_OP_JUMP = 15,
    SRE_OP_LITERAL = 16,
    SRE_OP_MARK = 17,
    SRE_OP_MAX_UNTIL = 18,
    SRE_OP_MIN_UNTIL = 19,
    SRE_OP_NOT_LITERAL = 20,
    SRE_OP_NEGATE = 21,
    SRE_OP_RANGE = 22,
    SRE_OP_REPEAT = 23,
    SRE_OP_REPEAT_ONE = 24,
    SRE_OP_SUBPATTERN = 25,
    SRE_OP_MIN_REPEAT_ONE = 26,
    SRE_OP_ATOMIC_GROUP = 27,
    SRE_OP_POSSESSIVE_REPEAT = 28,
    SRE_OP_POSSESSIVE_REPEAT_ONE = 29,
    SRE_OP_GROUPREF_IGNORE = 30,
    SRE_OP_IN_IGNORE = 31,
    SRE_OP_LITERAL_IGNORE = 32,
    SRE_OP_NOT_LITERAL_IGNORE = 33,
    SRE_OP_GROUPREF_LOC_IGNORE = 34,
    SRE_OP_IN_LOC_IGNORE = 35,
    SRE_OP_LITERAL_LOC_IGNORE = 36,
    SRE_OP_NOT_LITERAL_LOC_IGNORE = 37,
    SRE_OP_GROUPREF_UNI_IGNORE = 38,
    SRE_OP_IN_UNI_IGNORE = 39,
    SRE_OP_LITERAL_UNI_IGNORE = 40,
    SRE_OP_NOT_LITERAL_UNI_IGNORE = 41,
    SRE_OP_RANGE_UNI_IGNORE = 42
};

/* AT codes */
enum {
    SRE_AT_BEGINNING = 0,
    SRE_AT_BEGINNING_LINE = 1,
    SRE_AT_BEGINNING_STRING = 2,
    SRE_AT_BOUNDARY = 3,
    SRE_AT_NON_BOUNDARY = 4,
    SRE_AT_END = 5,
    SRE_AT_END_LINE = 6,
    SRE_AT_END_STRING = 7,
    SRE_AT_LOC_BOUNDARY = 8,
    SRE_AT_LOC_NON_BOUNDARY = 9,
    SRE_AT_UNI_BOUNDARY = 10,
    SRE_AT_UNI_NON_BOUNDARY = 11
};

/* CATEGORY codes */
enum {
    SRE_CAT_DIGIT = 0,
    SRE_CAT_NOT_DIGIT = 1,
    SRE_CAT_SPACE = 2,
    SRE_CAT_NOT_SPACE = 3,
    SRE_CAT_WORD = 4,
    SRE_CAT_NOT_WORD = 5,
    SRE_CAT_LINEBREAK = 6,
    SRE_CAT_NOT_LINEBREAK = 7,
    SRE_CAT_LOC_WORD = 8,
    SRE_CAT_LOC_NOT_WORD = 9,
    SRE_CAT_UNI_DIGIT = 10,
    SRE_CAT_UNI_NOT_DIGIT = 11,
    SRE_CAT_UNI_SPACE = 12,
    SRE_CAT_UNI_NOT_SPACE = 13,
    SRE_CAT_UNI_WORD = 14,
    SRE_CAT_UNI_NOT_WORD = 15,
    SRE_CAT_UNI_LINEBREAK = 16,
    SRE_CAT_UNI_NOT_LINEBREAK = 17
};

/* Flags */
#define SRE_FLAG_IGNORECASE 2
#define SRE_FLAG_LOCALE     4
#define SRE_FLAG_MULTILINE  8
#define SRE_FLAG_DOTALL     16
#define SRE_FLAG_UNICODE    32
#define SRE_FLAG_VERBOSE    64
#define SRE_FLAG_DEBUG      128
#define SRE_FLAG_ASCII      256

/* Info flags */
#define SRE_INFO_PREFIX     1
#define SRE_INFO_LITERAL    2
#define SRE_INFO_CHARSET    4

/* ---------- character helpers (ASCII / LOCALE / Unicode) ---------- */

static inline uint32_t sre_ascii_tolower_cp(uint32_t c)
{
    return (c >= 'A' && c <= 'Z') ? (c + 32u) : c;
}

static inline int sre_ascii_iscased_cp(uint32_t c)
{
    return (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z');
}

static inline uint32_t sre_loc_tolower_cp(uint32_t c)
{
    return c < 256u ? (uint32_t)tolower((unsigned char)c) : c;
}

static inline uint32_t sre_uni_tolower_cp(uint32_t c)
{
    if (c < 0x80u) return (c >= 'A' && c <= 'Z') ? (c + 32u) : c;
    if (c > 0x10FFFFu) return c;
    uint32_t out[3];
    int n = rt_uni_case_lower(c, out);
    return n > 0 ? out[0] : c;
}

static inline uint32_t sre_uni_toupper_cp(uint32_t c)
{
    if (c < 0x80u) return (c >= 'a' && c <= 'z') ? (c - 32u) : c;
    if (c > 0x10FFFFu) return c;
    uint32_t out[3];
    int n = rt_uni_case_upper(c, out);
    return n > 0 ? out[0] : c;
}

static inline int sre_uni_iscased_cp(uint32_t c)
{
    if (c < 0x80u) return (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z');
    if (c > 0x10FFFFu) return 0;
    uint32_t out[3];
    return rt_uni_case_lower(c, out) > 0 || rt_uni_case_upper(c, out) > 0;
}

static inline int sre_ascii_is_word(uint32_t c)
{
    return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || (c >= '0' && c <= '9') || c == '_';
}

static inline int sre_loc_is_word(uint32_t c)
{
    return c < 256u && (isalnum((unsigned char)c) || c == '_');
}

static inline int sre_uni_is_digit(uint32_t c)
{
    if (c < 0x80u) return c >= '0' && c <= '9';
    return rt_uni_is_decimal(c) ? 1 : 0;
}

static inline int sre_uni_is_space(uint32_t c)
{
    if (c < 0x80u) return c == ' ' || (c >= 9u && c <= 13u) || (c >= 0x1cu && c <= 0x1fu);
    return c == 0x85u || c == 0xA0u || c == 0x1680u || (c >= 0x2000u && c <= 0x200Au)
        || c == 0x2028u || c == 0x2029u || c == 0x202Fu || c == 0x205Fu || c == 0x3000u;
}

static inline int sre_uni_is_word(uint32_t c)
{
    if (c < 0x80u) return sre_ascii_is_word(c);
    return (rt_uni_is_alpha(c) || rt_uni_is_decimal(c) || rt_uni_is_digit(c) || rt_uni_is_numeric(c)) ? 1 : 0;
}

static inline int sre_uni_is_linebreak(uint32_t c)
{
    return (c >= 0x0Au && c <= 0x0Du) || (c >= 0x1Cu && c <= 0x1Eu) || c == 0x85u || c == 0x2028u || c == 0x2029u;
}

static int sre_category(uint32_t cat, uint32_t c)
{
    switch (cat) {
    case SRE_CAT_DIGIT:             return c >= '0' && c <= '9';
    case SRE_CAT_NOT_DIGIT:         return !(c >= '0' && c <= '9');
    case SRE_CAT_SPACE:             return c == ' ' || (c >= 9u && c <= 13u);
    case SRE_CAT_NOT_SPACE:         return !(c == ' ' || (c >= 9u && c <= 13u));
    case SRE_CAT_WORD:              return sre_ascii_is_word(c);
    case SRE_CAT_NOT_WORD:          return !sre_ascii_is_word(c);
    case SRE_CAT_LINEBREAK:         return c == '\n';
    case SRE_CAT_NOT_LINEBREAK:     return c != '\n';
    case SRE_CAT_LOC_WORD:          return sre_loc_is_word(c);
    case SRE_CAT_LOC_NOT_WORD:      return !sre_loc_is_word(c);
    case SRE_CAT_UNI_DIGIT:         return sre_uni_is_digit(c);
    case SRE_CAT_UNI_NOT_DIGIT:     return !sre_uni_is_digit(c);
    case SRE_CAT_UNI_SPACE:         return sre_uni_is_space(c);
    case SRE_CAT_UNI_NOT_SPACE:     return !sre_uni_is_space(c);
    case SRE_CAT_UNI_WORD:          return sre_uni_is_word(c);
    case SRE_CAT_UNI_NOT_WORD:      return !sre_uni_is_word(c);
    case SRE_CAT_UNI_LINEBREAK:     return sre_uni_is_linebreak(c);
    case SRE_CAT_UNI_NOT_LINEBREAK: return !sre_uni_is_linebreak(c);
    default:                        return 0;
    }
}

/* ---------- object structs ---------- */

typedef struct rt_sre_pattern {
    rt_obj hdr;
    rt_val pattern;      /* str, bytes, or None */
    int64_t flags;
    int64_t groups;      /* number of capturing groups (excluding group 0) */
    int is_bytes;        /* -1 = None (either), 0 = str, 1 = bytes */
    rt_dict *groupindex; /* mappingproxy (proxy = 1) */
    rt_tuple *indexgroup;/* tuple of length groups+1 (or NULL) */
    uint32_t *code;      /* GC-allocated atomic array of uint32_t */
    size_t code_len;
} rt_sre_pattern;

typedef struct rt_sre_match {
    rt_obj hdr;
    rt_sre_pattern *pat;
    rt_val string;
    int64_t pos;
    int64_t endpos;
    int64_t lastindex;   /* 1..groups, or -1 */
    int64_t groups;
    int64_t *mark;       /* GC-allocated atomic: 2*(groups+1) code-point/byte indices (-1 = unset) */
    int64_t *bmark;      /* NULL if is_ascii; else 2*(groups+1) UTF-8 byte offsets (-1 = unset) */
    int is_bytes;
    int is_ascii;
} rt_sre_match;

typedef struct rt_sre_scanner {
    rt_obj hdr;
    rt_sre_pattern *pat;
    rt_val string;
    int64_t start_pos;
    int64_t pos;
    int64_t endpos;
    int must_advance;
    int is_bytes;
    int is_ascii;
    int64_t char_len;
    uint32_t *cps;
    int64_t *offs;
} rt_sre_scanner;

typedef struct rt_sre_finditer {
    rt_obj hdr;
    rt_sre_pattern *pat;
    rt_val string;
    int64_t start_pos;
    int64_t pos;
    int64_t endpos;
    int must_advance;
    int done;
    int is_bytes;
    int is_ascii;
    int64_t char_len;
    uint32_t *cps;
    int64_t *offs;
} rt_sre_finditer;

typedef struct rt_sre_template {
    rt_obj hdr;
    rt_sre_pattern *pat;
    rt_val items;
} rt_sre_template;

static rt_class sre_pattern_class;
static rt_class sre_match_class;
static rt_class sre_scanner_class;
static rt_class sre_finditer_class;
static rt_class sre_template_class;
static int sre_classes_ready;

/* ---------- input abstraction (O(1) ASCII/bytes fast path + cached UTF-8 codepoint table) ---------- */

typedef struct sre_input {
    int is_bytes;
    int is_ascii;
    const unsigned char *raw;
    int64_t raw_len;
    int64_t char_len;
    uint32_t *cps;  /* NULL when is_ascii; GC-allocated atomic when non-ASCII */
    int64_t *offs;  /* NULL when is_ascii; GC-allocated atomic when non-ASCII */
} sre_input;

static inline uint32_t sre_char_at(const sre_input *in, int64_t idx)
{
    return in->is_ascii ? (uint32_t)in->raw[idx] : in->cps[idx];
}

static void sre_input_init(sre_input *in, const rt_sre_pattern *pat, rt_val str_val)
{
    in->cps = NULL;
    in->offs = NULL;
    if (rt_val_is_obj(str_val) && rt_cls_ops) {
        rt_cls_ops->pl_unwrap_tag(&str_val, RT_T_STR);
        if (rt_val_is_obj(str_val)) rt_cls_ops->pl_unwrap_tag(&str_val, RT_T_BYTES);
        if (rt_val_is_obj(str_val)) rt_cls_ops->pl_unwrap_tag(&str_val, RT_T_BYTEARRAY);
    }
    if (rt_val_is_str(str_val)) {
        if (pat->is_bytes == 1)
            rt_fail("TypeError", "cannot use a bytes pattern on a string-like object");
        in->is_bytes = 0;
        in->raw = (const unsigned char *)rt_val_str_ptr(str_val)->p;
        in->raw_len = rt_val_str_ptr(str_val)->len;
        int ascii = 1;
        for (int64_t i = 0; i < in->raw_len; i++) {
            if (in->raw[i] >= 0x80u) { ascii = 0; break; }
        }
        in->is_ascii = ascii;
        if (ascii) {
            in->char_len = in->raw_len;
            return;
        }
        /* Count code points first, then decode into GC-allocated atomic arrays. */
        int64_t ncp = 0;
        for (int64_t i = 0; i < in->raw_len; ) {
            i += u8_lead_len(in->raw[i]);
            ncp++;
        }
        in->char_len = ncp;
        in->cps = (uint32_t *)rt_alloc_atomic((size_t)(ncp > 0 ? ncp : 1) * sizeof(uint32_t));
        in->offs = (int64_t *)rt_alloc_atomic((size_t)(ncp + 1) * sizeof(int64_t));
        int64_t k = 0;
        for (int64_t i = 0; i < in->raw_len; ) {
            int step = 1;
            in->offs[k] = i;
            in->cps[k] = u8_decode(in->raw + i, &step);
            i += step;
            k++;
        }
        in->offs[ncp] = in->raw_len;
        return;
    }
    const unsigned char *bp = NULL;
    int64_t blen = 0;
    if (by_buf(str_val, &bp, &blen)) {
        if (pat->is_bytes == 0)
            rt_fail("TypeError", "cannot use a string pattern on a bytes-like object");
        in->is_bytes = 1;
        in->is_ascii = 1;
        in->raw = bp;
        in->raw_len = blen;
        in->char_len = blen;
        return;
    }
    rt_fail_fmt("TypeError", "expected string or bytes-like object, got '%s'", tag_name(str_val));
}

static void sre_input_refresh_raw(sre_input *in, rt_val str_val)
{
    if (rt_val_is_obj(str_val) && rt_cls_ops) {
        rt_cls_ops->pl_unwrap_tag(&str_val, RT_T_STR);
        if (rt_val_is_obj(str_val)) rt_cls_ops->pl_unwrap_tag(&str_val, RT_T_BYTES);
        if (rt_val_is_obj(str_val)) rt_cls_ops->pl_unwrap_tag(&str_val, RT_T_BYTEARRAY);
    }
    if (rt_val_is_str(str_val)) {
        in->raw = (const unsigned char *)rt_val_str_ptr(str_val)->p;
        in->raw_len = rt_val_str_ptr(str_val)->len;
    } else {
        const unsigned char *bp = NULL;
        int64_t blen = 0;
        if (!by_buf(str_val, &bp, &blen))
            rt_fail_fmt("TypeError", "expected string or bytes-like object, got '%s'", tag_name(str_val));
        in->raw = bp;
        in->raw_len = blen;
        in->char_len = blen;
    }
}

static rt_val sre_slice_input(const sre_input *in, int64_t a, int64_t b)
{
    if (a < 0) a = 0;
    if (b < a) b = a;
    if (in->is_bytes) {
        return by_new(RT_T_BYTES, in->raw + a, b - a);
    }
    if (in->is_ascii) {
        return rt_val_str(make_str((const char *)in->raw + a, (size_t)(b - a)));
    }
    int64_t ba = in->offs[a], bb = in->offs[b];
    return rt_val_str(make_str((const char *)in->raw + ba, (size_t)(bb - ba)));
}

static rt_val sre_empty_val(int is_bytes)
{
    return is_bytes ? by_empty(RT_T_BYTES) : rt_val_str(RT_STR(""));
}

static void sre_clamp_range(int64_t char_len, int64_t *pos, int64_t *endpos)
{
    if (*endpos < 0) *endpos = 0;
    if (*endpos > char_len) *endpos = char_len;
    if (*pos < 0) *pos = 0;
    if (*pos > char_len) *pos = char_len;
}

/* ---------- charset matcher (CHARSET / BIGCHARSET / RANGE / RANGE_UNI_IGNORE / CATEGORY / NEGATE) ---------- */

static int sre_charset(const uint32_t *set, uint32_t ch)
{
    int ok = 1;
    for (;;) {
        switch (*set++) {
        case SRE_OP_FAILURE:
            return !ok;
        case SRE_OP_NEGATE:
            ok = !ok;
            break;
        case SRE_OP_LITERAL:
            if (ch == set[0]) return ok;
            set += 1;
            break;
        case SRE_OP_RANGE:
            if (set[0] <= ch && ch <= set[1]) return ok;
            set += 2;
            break;
        case SRE_OP_RANGE_UNI_IGNORE: {
            uint32_t lo = set[0], hi = set[1];
            if ((lo <= ch && ch <= hi)) return ok;
            uint32_t up = sre_uni_toupper_cp(ch);
            if (lo <= up && up <= hi) return ok;
            set += 2;
            break;
        }
        case SRE_OP_CHARSET:
            if (ch < 256u && (set[ch >> 5] & ((uint32_t)1u << (ch & 31u)))) return ok;
            set += 8;
            break;
        case SRE_OP_BIGCHARSET: {
            uint32_t count = set[0];
            const unsigned char *bmap = (const unsigned char *)&set[1];
            const uint32_t *blocks = &set[1 + 64];
            if (ch < 0x10000u) {
                uint32_t blk = bmap[ch >> 8];
                uint32_t lo = ch & 0xFFu;
                if (blk < count && (blocks[blk * 8u + (lo >> 5)] & ((uint32_t)1u << (lo & 31u))))
                    return ok;
            }
            set += 1u + 64u + count * 8u;
            break;
        }
        case SRE_OP_CATEGORY:
            if (sre_category(set[0], ch)) return ok;
            set += 1;
            break;
        default:
            return 0;
        }
    }
}

/* ---------- AT anchor matcher ---------- */

static int sre_at(const sre_input *in, int64_t end, int64_t ptr, uint32_t atcode)
{
    switch (atcode) {
    case SRE_AT_BEGINNING:
    case SRE_AT_BEGINNING_STRING:
        return ptr == 0;
    case SRE_AT_BEGINNING_LINE:
        return ptr == 0 || sre_char_at(in, ptr - 1) == '\n';
    case SRE_AT_END:
        return ptr == end || (ptr + 1 == end && sre_char_at(in, ptr) == '\n');
    case SRE_AT_END_LINE:
        return ptr == end || sre_char_at(in, ptr) == '\n';
    case SRE_AT_END_STRING:
        return ptr == end;
    case SRE_AT_BOUNDARY: {
        int l = ptr > 0 ? sre_ascii_is_word(sre_char_at(in, ptr - 1)) : 0;
        int r = ptr < end ? sre_ascii_is_word(sre_char_at(in, ptr)) : 0;
        return l != r;
    }
    case SRE_AT_NON_BOUNDARY: {
        int l = ptr > 0 ? sre_ascii_is_word(sre_char_at(in, ptr - 1)) : 0;
        int r = ptr < end ? sre_ascii_is_word(sre_char_at(in, ptr)) : 0;
        return l == r;
    }
    case SRE_AT_LOC_BOUNDARY: {
        int l = ptr > 0 ? sre_loc_is_word(sre_char_at(in, ptr - 1)) : 0;
        int r = ptr < end ? sre_loc_is_word(sre_char_at(in, ptr)) : 0;
        return l != r;
    }
    case SRE_AT_LOC_NON_BOUNDARY: {
        int l = ptr > 0 ? sre_loc_is_word(sre_char_at(in, ptr - 1)) : 0;
        int r = ptr < end ? sre_loc_is_word(sre_char_at(in, ptr)) : 0;
        return l == r;
    }
    case SRE_AT_UNI_BOUNDARY: {
        int l = ptr > 0 ? sre_uni_is_word(sre_char_at(in, ptr - 1)) : 0;
        int r = ptr < end ? sre_uni_is_word(sre_char_at(in, ptr)) : 0;
        return l != r;
    }
    case SRE_AT_UNI_NON_BOUNDARY: {
        int l = ptr > 0 ? sre_uni_is_word(sre_char_at(in, ptr - 1)) : 0;
        int r = ptr < end ? sre_uni_is_word(sre_char_at(in, ptr)) : 0;
        return l == r;
    }
    default:
        return 0;
    }
}

/* ---------- single-item repetition counter for REPEAT_ONE / MIN_REPEAT_ONE / POSSESSIVE_REPEAT_ONE ---------- */

static int64_t sre_count_item(const sre_input *in, const uint32_t *pat, int64_t ptr, int64_t end, int64_t maxcount)
{
    int64_t avail = end - ptr;
    if (avail <= 0 || maxcount <= 0) return 0;
    int64_t lim = avail < maxcount ? avail : maxcount;
    int64_t i = 0;

    switch (pat[0]) {
    case SRE_OP_ANY:
        if (in->is_ascii) {
            const unsigned char *p = in->raw + ptr;
            while (i < lim && p[i] != '\n') i++;
        } else {
            const uint32_t *c = in->cps + ptr;
            while (i < lim && c[i] != '\n') i++;
        }
        return i;
    case SRE_OP_ANY_ALL:
        return lim;
    case SRE_OP_LITERAL: {
        uint32_t ch = pat[1];
        if (in->is_ascii) {
            if (ch >= 256u) return 0;
            const unsigned char *p = in->raw + ptr;
            unsigned char b = (unsigned char)ch;
            while (i < lim && p[i] == b) i++;
        } else {
            const uint32_t *c = in->cps + ptr;
            while (i < lim && c[i] == ch) i++;
        }
        return i;
    }
    case SRE_OP_NOT_LITERAL: {
        uint32_t ch = pat[1];
        if (in->is_ascii) {
            if (ch >= 256u) return lim;
            const unsigned char *p = in->raw + ptr;
            unsigned char b = (unsigned char)ch;
            while (i < lim && p[i] != b) i++;
        } else {
            const uint32_t *c = in->cps + ptr;
            while (i < lim && c[i] != ch) i++;
        }
        return i;
    }
    case SRE_OP_LITERAL_IGNORE: {
        uint32_t ch = pat[1];
        while (i < lim && sre_ascii_tolower_cp(sre_char_at(in, ptr + i)) == ch) i++;
        return i;
    }
    case SRE_OP_NOT_LITERAL_IGNORE: {
        uint32_t ch = pat[1];
        while (i < lim && sre_ascii_tolower_cp(sre_char_at(in, ptr + i)) != ch) i++;
        return i;
    }
    case SRE_OP_LITERAL_LOC_IGNORE: {
        uint32_t ch = pat[1];
        while (i < lim && sre_loc_tolower_cp(sre_char_at(in, ptr + i)) == ch) i++;
        return i;
    }
    case SRE_OP_NOT_LITERAL_LOC_IGNORE: {
        uint32_t ch = pat[1];
        while (i < lim && sre_loc_tolower_cp(sre_char_at(in, ptr + i)) != ch) i++;
        return i;
    }
    case SRE_OP_LITERAL_UNI_IGNORE: {
        uint32_t ch = pat[1];
        while (i < lim && sre_uni_tolower_cp(sre_char_at(in, ptr + i)) == ch) i++;
        return i;
    }
    case SRE_OP_NOT_LITERAL_UNI_IGNORE: {
        uint32_t ch = pat[1];
        while (i < lim && sre_uni_tolower_cp(sre_char_at(in, ptr + i)) != ch) i++;
        return i;
    }
    case SRE_OP_IN: {
        const uint32_t *set = pat + 2;
        while (i < lim && sre_charset(set, sre_char_at(in, ptr + i))) i++;
        return i;
    }
    case SRE_OP_IN_IGNORE: {
        const uint32_t *set = pat + 2;
        while (i < lim && sre_charset(set, sre_ascii_tolower_cp(sre_char_at(in, ptr + i)))) i++;
        return i;
    }
    case SRE_OP_IN_LOC_IGNORE: {
        const uint32_t *set = pat + 2;
        while (i < lim && sre_charset(set, sre_loc_tolower_cp(sre_char_at(in, ptr + i)))) i++;
        return i;
    }
    case SRE_OP_IN_UNI_IGNORE: {
        const uint32_t *set = pat + 2;
        while (i < lim && sre_charset(set, sre_uni_tolower_cp(sre_char_at(in, ptr + i)))) i++;
        return i;
    }
    default:
        return 0;
    }
}

/* ---------- explicit heap-allocated non-recursive SRE bytecode VM ---------- */

typedef enum {
    SRE_FR_BRANCH = 0,
    SRE_FR_REPEAT_ONE,
    SRE_FR_MIN_REP_ONE,
    SRE_FR_REP_POP,
    SRE_FR_REP_MIN,
    SRE_FR_MAX_UNTIL_B,
    SRE_FR_MAX_UNTIL_T,
    SRE_FR_MIN_UNTIL_T,
    SRE_FR_MIN_UNTIL_B,
    SRE_FR_ASSERT,
    SRE_FR_ASSERT_NOT,
    SRE_FR_ATOMIC,
    SRE_FR_POSS_REP
} sre_frame_kind;

typedef struct sre_rep_node {
    const uint32_t *pattern; /* points to REPEAT opcode (pattern[1]=skip, pattern[2]=min, pattern[3]=max) */
    int64_t count;
    int64_t last_ptr;
    int32_t prev;
} sre_rep_node;

typedef struct sre_frame {
    sre_frame_kind kind;
    const uint32_t *pc1;     /* branch header / body_pc */
    const uint32_t *pc2;     /* tail_pc */
    int64_t saved_ptr;
    int64_t count;
    int64_t min;
    int64_t max;
    int64_t old_count;
    int64_t old_last_ptr;
    size_t msave_pos;
    int32_t rep_idx;
    int32_t saved_repeat;
    int32_t saved_rep_len;
    int32_t saved_submatch;
} sre_frame;

typedef struct sre_vm_result {
    int matched;
    int64_t start;
    int64_t end;
    int64_t lastindex;
    int64_t lastmark;
    int64_t *marks;          /* heap-allocated array of size >= 2*groups; caller frees or copies */
    int64_t marks_cap;
} sre_vm_result;

typedef struct sre_vm {
    const sre_input *in;
    const uint32_t *code;
    const uint32_t *code_end;
    int64_t start;
    int64_t end;
    int must_advance;
    int fullmatch;

    /* live marks */
    int64_t *marks;
    int64_t marks_cap;
    int64_t lastmark;
    int64_t lastindex;

    /* saved-mark stack: each snapshot is [lastmark, lastindex, marks[0..lastmark]] */
    int64_t *msave;
    size_t msave_len;
    size_t msave_cap;

    /* frame stack */
    sre_frame *frames;
    size_t frames_len;
    size_t frames_cap;

    /* REPEAT node pool */
    sre_rep_node *reps;
    int32_t reps_len;
    int32_t reps_cap;
    int32_t cur_rep;

    int32_t submatch_idx;
    int oom;
} sre_vm;

static void sre_vm_init(sre_vm *vm, const sre_input *in, const rt_sre_pattern *pat, int64_t end)
{
    memset(vm, 0, sizeof *vm);
    vm->in = in;
    vm->code = pat->code;
    vm->code_end = pat->code + pat->code_len;
    vm->end = end;
    vm->lastmark = -1;
    vm->lastindex = -1;
    vm->cur_rep = -1;
    vm->submatch_idx = -1;
    int64_t mcap = pat->groups > 0 ? pat->groups * 2 : 0;
    if (mcap > 0) {
        vm->marks = (int64_t *)malloc((size_t)mcap * sizeof(int64_t));
        if (!vm->marks) { vm->oom = 1; return; }
        vm->marks_cap = mcap;
    }
}

static void sre_vm_free(sre_vm *vm)
{
    free(vm->marks);
    free(vm->msave);
    free(vm->frames);
    free(vm->reps);
    vm->marks = NULL;
    vm->msave = NULL;
    vm->frames = NULL;
    vm->reps = NULL;
}

static int sre_vm_ensure_mark(sre_vm *vm, int64_t k)
{
    if (k < vm->marks_cap) return 1;
    int64_t nc = vm->marks_cap ? vm->marks_cap * 2 : 16;
    while (nc <= k) nc *= 2;
    int64_t *nm = (int64_t *)realloc(vm->marks, (size_t)nc * sizeof(int64_t));
    if (!nm) { vm->oom = 1; return 0; }
    vm->marks = nm;
    vm->marks_cap = nc;
    return 1;
}

static size_t sre_vm_save_marks(sre_vm *vm)
{
    size_t pos = vm->msave_len;
    size_t count = vm->lastmark >= 0 ? (size_t)(vm->lastmark + 1) : 0;
    size_t need = pos + 2u + count;
    if (need > vm->msave_cap) {
        size_t nc = vm->msave_cap ? vm->msave_cap * 2 : 64;
        while (nc < need) nc *= 2;
        int64_t *ns = (int64_t *)realloc(vm->msave, nc * sizeof(int64_t));
        if (!ns) { vm->oom = 1; return pos; }
        vm->msave = ns;
        vm->msave_cap = nc;
    }
    vm->msave[pos] = vm->lastmark;
    vm->msave[pos + 1] = vm->lastindex;
    if (count > 0) memcpy(vm->msave + pos + 2, vm->marks, count * sizeof(int64_t));
    vm->msave_len = need;
    return pos;
}

static void sre_vm_restore_marks(sre_vm *vm, size_t pos)
{
    int64_t old_lm = vm->msave[pos];
    vm->lastindex = vm->msave[pos + 1];
    if (old_lm >= 0) {
        memcpy(vm->marks, vm->msave + pos + 2, (size_t)(old_lm + 1) * sizeof(int64_t));
    }
    vm->lastmark = old_lm;
    vm->msave_len = pos;
}

static sre_frame *sre_vm_push_frame(sre_vm *vm)
{
    if (vm->frames_len == vm->frames_cap) {
        size_t nc = vm->frames_cap ? vm->frames_cap * 2 : 64;
        sre_frame *nf = (sre_frame *)realloc(vm->frames, nc * sizeof(sre_frame));
        if (!nf) { vm->oom = 1; return NULL; }
        vm->frames = nf;
        vm->frames_cap = nc;
    }
    sre_frame *f = &vm->frames[vm->frames_len++];
    memset(f, 0, sizeof *f);
    return f;
}

static int32_t sre_vm_push_rep(sre_vm *vm, const uint32_t *pat)
{
    if (vm->reps_len == vm->reps_cap) {
        int32_t nc = vm->reps_cap ? vm->reps_cap * 2 : 16;
        sre_rep_node *nr = (sre_rep_node *)realloc(vm->reps, (size_t)nc * sizeof(sre_rep_node));
        if (!nr) { vm->oom = 1; return -1; }
        vm->reps = nr;
        vm->reps_cap = nc;
    }
    int32_t idx = vm->reps_len++;
    vm->reps[idx].pattern = pat;
    vm->reps[idx].count = -1;
    vm->reps[idx].last_ptr = -1;
    vm->reps[idx].prev = vm->cur_rep;
    vm->cur_rep = idx;
    return idx;
}

/* Execute bytecode starting at start_pc, string position start_ptr. Returns 1 on match, 0 on no match, -1 on OOM. */
static int sre_vm_match_at(sre_vm *vm, const uint32_t *start_pc, int64_t start_ptr, int must_advance, int fullmatch, int64_t *out_end)
{
    const sre_input *in = vm->in;
    const int64_t end = vm->end;
    const uint32_t *pc = start_pc;
    int64_t ptr = start_ptr;

    vm->start = start_ptr;
    vm->must_advance = must_advance;
    vm->fullmatch = fullmatch;
    vm->lastmark = -1;
    vm->lastindex = -1;
    vm->msave_len = 0;
    vm->frames_len = 0;
    vm->reps_len = 0;
    vm->cur_rep = -1;
    vm->submatch_idx = -1;

    if (pc < vm->code_end && pc[0] == SRE_OP_INFO) {
        pc += 1u + pc[1];
    }

    for (;;) {
        if (vm->oom) return -1;
        if (pc >= vm->code_end) goto fail;

        switch (pc[0]) {
        case SRE_OP_FAILURE:
            goto fail;

        case SRE_OP_SUCCESS:
            if (vm->submatch_idx < 0) {
                if (vm->fullmatch && ptr != end) goto fail;
                if (vm->must_advance && ptr == vm->start) goto fail;
                *out_end = ptr;
                return 1;
            } else {
                int32_t sidx = vm->submatch_idx;
                sre_frame f = vm->frames[sidx];
                vm->frames_len = (size_t)sidx;
                vm->cur_rep = f.saved_repeat;
                vm->reps_len = f.saved_rep_len;
                vm->submatch_idx = f.saved_submatch;

                if (f.kind == SRE_FR_ASSERT) {
                    vm->msave_len = f.msave_pos;
                    pc = f.pc2;
                    ptr = f.saved_ptr;
                    break;
                }
                if (f.kind == SRE_FR_ASSERT_NOT) {
                    sre_vm_restore_marks(vm, f.msave_pos);
                    goto fail;
                }
                if (f.kind == SRE_FR_ATOMIC) {
                    vm->msave_len = f.msave_pos;
                    pc = f.pc2;
                    break;
                }
                /* SRE_FR_POSS_REP */
                vm->msave_len = f.msave_pos;
                int64_t ncnt = f.count + 1;
                if (ncnt < f.min || ((f.max == (int64_t)SRE_MAXREPEAT || ncnt < f.max) && ptr != f.saved_ptr)) {
                    size_t mpos = sre_vm_save_marks(vm);
                    if (vm->oom) return -1;
                    sre_frame *nf = sre_vm_push_frame(vm);
                    if (!nf) return -1;
                    *nf = f;
                    nf->count = ncnt;
                    nf->saved_ptr = ptr;
                    nf->msave_pos = mpos;
                    nf->saved_repeat = vm->cur_rep;
                    nf->saved_rep_len = vm->reps_len;
                    nf->saved_submatch = vm->submatch_idx;
                    vm->submatch_idx = (int32_t)(vm->frames_len - 1);
                    pc = f.pc1;
                    break;
                }
                pc = f.pc2;
                break;
            }

        case SRE_OP_ANY:
            if (ptr >= end || sre_char_at(in, ptr) == '\n') goto fail;
            ptr++;
            pc += 1;
            break;

        case SRE_OP_ANY_ALL:
            if (ptr >= end) goto fail;
            ptr++;
            pc += 1;
            break;

        case SRE_OP_LITERAL:
            if (ptr >= end || sre_char_at(in, ptr) != pc[1]) goto fail;
            ptr++;
            pc += 2;
            break;

        case SRE_OP_NOT_LITERAL:
            if (ptr >= end || sre_char_at(in, ptr) == pc[1]) goto fail;
            ptr++;
            pc += 2;
            break;

        case SRE_OP_LITERAL_IGNORE:
            if (ptr >= end || sre_ascii_tolower_cp(sre_char_at(in, ptr)) != pc[1]) goto fail;
            ptr++;
            pc += 2;
            break;

        case SRE_OP_NOT_LITERAL_IGNORE:
            if (ptr >= end || sre_ascii_tolower_cp(sre_char_at(in, ptr)) == pc[1]) goto fail;
            ptr++;
            pc += 2;
            break;

        case SRE_OP_LITERAL_LOC_IGNORE:
            if (ptr >= end || sre_loc_tolower_cp(sre_char_at(in, ptr)) != pc[1]) goto fail;
            ptr++;
            pc += 2;
            break;

        case SRE_OP_NOT_LITERAL_LOC_IGNORE:
            if (ptr >= end || sre_loc_tolower_cp(sre_char_at(in, ptr)) == pc[1]) goto fail;
            ptr++;
            pc += 2;
            break;

        case SRE_OP_LITERAL_UNI_IGNORE:
            if (ptr >= end || sre_uni_tolower_cp(sre_char_at(in, ptr)) != pc[1]) goto fail;
            ptr++;
            pc += 2;
            break;

        case SRE_OP_NOT_LITERAL_UNI_IGNORE:
            if (ptr >= end || sre_uni_tolower_cp(sre_char_at(in, ptr)) == pc[1]) goto fail;
            ptr++;
            pc += 2;
            break;

        case SRE_OP_AT:
            if (!sre_at(in, end, ptr, pc[1])) goto fail;
            pc += 2;
            break;

        case SRE_OP_IN:
            if (ptr >= end || !sre_charset(pc + 2, sre_char_at(in, ptr))) goto fail;
            ptr++;
            pc += 1u + pc[1];
            break;

        case SRE_OP_IN_IGNORE:
            if (ptr >= end || !sre_charset(pc + 2, sre_ascii_tolower_cp(sre_char_at(in, ptr)))) goto fail;
            ptr++;
            pc += 1u + pc[1];
            break;

        case SRE_OP_IN_LOC_IGNORE:
            if (ptr >= end || !sre_charset(pc + 2, sre_loc_tolower_cp(sre_char_at(in, ptr)))) goto fail;
            ptr++;
            pc += 1u + pc[1];
            break;

        case SRE_OP_IN_UNI_IGNORE:
            if (ptr >= end || !sre_charset(pc + 2, sre_uni_tolower_cp(sre_char_at(in, ptr)))) goto fail;
            ptr++;
            pc += 1u + pc[1];
            break;

        case SRE_OP_MARK: {
            int64_t k = (int64_t)pc[1];
            if (!sre_vm_ensure_mark(vm, k)) return -1;
            if (k > vm->lastmark) {
                for (int64_t j = vm->lastmark + 1; j < k; j++) vm->marks[j] = -1;
                vm->lastmark = k;
            }
            vm->marks[k] = ptr;
            if (k & 1) vm->lastindex = (k >> 1) + 1;
            pc += 2;
            break;
        }

        case SRE_OP_JUMP:
            pc += 1u + pc[1];
            break;

        case SRE_OP_INFO:
            pc += 1u + pc[1];
            break;

        case SRE_OP_BRANCH: {
            const uint32_t *br = pc + 1;
            if (br[0] == 0) goto fail;
            size_t mpos = sre_vm_save_marks(vm);
            if (vm->oom) return -1;
            sre_frame *f = sre_vm_push_frame(vm);
            if (!f) return -1;
            f->kind = SRE_FR_BRANCH;
            f->pc1 = br;
            f->saved_ptr = ptr;
            f->msave_pos = mpos;
            pc = br + 1;
            break;
        }

        case SRE_OP_REPEAT_ONE: {
            uint32_t skip = pc[1];
            int64_t min = (int64_t)pc[2];
            int64_t max = (int64_t)pc[3];
            const uint32_t *tail = pc + 1u + skip;
            int64_t maxc = max == (int64_t)SRE_MAXREPEAT ? (end - ptr) : max;
            int64_t cnt = sre_count_item(in, pc + 4, ptr, end, maxc);
            if (cnt < min) goto fail;
            if (tail[0] == SRE_OP_SUCCESS && vm->submatch_idx < 0 && !vm->fullmatch) {
                if (!vm->must_advance || ptr + cnt > vm->start) {
                    *out_end = ptr + cnt;
                    return 1;
                }
            }
            if (tail[0] == SRE_OP_LITERAL) {
                uint32_t want = tail[1];
                while (cnt >= min && (ptr + cnt >= end || sre_char_at(in, ptr + cnt) != want)) cnt--;
                if (cnt < min) goto fail;
            }
            if (cnt > min) {
                size_t mpos = sre_vm_save_marks(vm);
                if (vm->oom) return -1;
                sre_frame *f = sre_vm_push_frame(vm);
                if (!f) return -1;
                f->kind = SRE_FR_REPEAT_ONE;
                f->pc2 = tail;
                f->saved_ptr = ptr;
                f->count = cnt;
                f->min = min;
                f->msave_pos = mpos;
            }
            ptr += cnt;
            pc = tail;
            break;
        }

        case SRE_OP_MIN_REPEAT_ONE: {
            uint32_t skip = pc[1];
            int64_t min = (int64_t)pc[2];
            int64_t max = (int64_t)pc[3];
            const uint32_t *body = pc + 4;
            const uint32_t *tail = pc + 1u + skip;
            if (min > 0) {
                int64_t cnt = sre_count_item(in, body, ptr, end, min);
                if (cnt < min) goto fail;
            }
            if (max == (int64_t)SRE_MAXREPEAT || min < max) {
                size_t mpos = sre_vm_save_marks(vm);
                if (vm->oom) return -1;
                sre_frame *f = sre_vm_push_frame(vm);
                if (!f) return -1;
                f->kind = SRE_FR_MIN_REP_ONE;
                f->pc1 = body;
                f->pc2 = tail;
                f->saved_ptr = ptr;
                f->count = min;
                f->max = max;
                f->msave_pos = mpos;
            }
            ptr += min;
            pc = tail;
            break;
        }

        case SRE_OP_POSSESSIVE_REPEAT_ONE: {
            uint32_t skip = pc[1];
            int64_t min = (int64_t)pc[2];
            int64_t max = (int64_t)pc[3];
            int64_t maxc = max == (int64_t)SRE_MAXREPEAT ? (end - ptr) : max;
            int64_t cnt = sre_count_item(in, pc + 4, ptr, end, maxc);
            if (cnt < min) goto fail;
            ptr += cnt;
            pc += 1u + skip;
            break;
        }

        case SRE_OP_REPEAT: {
            int32_t old_rep = vm->cur_rep;
            int32_t old_rlen = vm->reps_len;
            int32_t ridx = sre_vm_push_rep(vm, pc);
            if (ridx < 0) return -1;
            sre_frame *f = sre_vm_push_frame(vm);
            if (!f) return -1;
            f->kind = SRE_FR_REP_POP;
            f->saved_repeat = old_rep;
            f->saved_rep_len = old_rlen;
            pc += 1u + pc[1];
            break;
        }

        case SRE_OP_MAX_UNTIL: {
            if (vm->cur_rep < 0) goto fail;
            int32_t ridx = vm->cur_rep;
            sre_rep_node *r = &vm->reps[ridx];
            int64_t old_cnt = r->count;
            int64_t old_lp = r->last_ptr;
            int64_t cnt = old_cnt + 1;
            int64_t min = (int64_t)r->pattern[2];
            int64_t max = (int64_t)r->pattern[3];

            if (cnt < min) {
                r->count = cnt;
                r->last_ptr = ptr;
                sre_frame *f = sre_vm_push_frame(vm);
                if (!f) return -1;
                f->kind = SRE_FR_REP_MIN;
                f->rep_idx = ridx;
                f->old_count = old_cnt;
                f->old_last_ptr = old_lp;
                pc = r->pattern + 4;
                break;
            }
            if ((max == (int64_t)SRE_MAXREPEAT || cnt < max) && ptr != old_lp) {
                size_t mpos = sre_vm_save_marks(vm);
                if (vm->oom) return -1;
                r = &vm->reps[ridx];
                r->count = cnt;
                r->last_ptr = ptr;
                sre_frame *f = sre_vm_push_frame(vm);
                if (!f) return -1;
                f->kind = SRE_FR_MAX_UNTIL_B;
                f->pc2 = pc + 1;
                f->saved_ptr = ptr;
                f->rep_idx = ridx;
                f->old_count = old_cnt;
                f->old_last_ptr = old_lp;
                f->msave_pos = mpos;
                pc = r->pattern + 4;
                break;
            }
            /* Reached max or zero-width match: pop repeat and try tail. */
            sre_frame *f = sre_vm_push_frame(vm);
            if (!f) return -1;
            f->kind = SRE_FR_MAX_UNTIL_T;
            f->rep_idx = ridx;
            f->old_count = old_cnt;
            f->old_last_ptr = old_lp;
            vm->cur_rep = vm->reps[ridx].prev;
            pc += 1;
            break;
        }

        case SRE_OP_MIN_UNTIL: {
            if (vm->cur_rep < 0) goto fail;
            int32_t ridx = vm->cur_rep;
            sre_rep_node *r = &vm->reps[ridx];
            int64_t old_cnt = r->count;
            int64_t old_lp = r->last_ptr;
            int64_t cnt = old_cnt + 1;
            int64_t min = (int64_t)r->pattern[2];

            if (cnt < min) {
                r->count = cnt;
                r->last_ptr = ptr;
                sre_frame *f = sre_vm_push_frame(vm);
                if (!f) return -1;
                f->kind = SRE_FR_REP_MIN;
                f->rep_idx = ridx;
                f->old_count = old_cnt;
                f->old_last_ptr = old_lp;
                pc = r->pattern + 4;
                break;
            }
            size_t mpos = sre_vm_save_marks(vm);
            if (vm->oom) return -1;
            sre_frame *f = sre_vm_push_frame(vm);
            if (!f) return -1;
            f->kind = SRE_FR_MIN_UNTIL_T;
            f->saved_ptr = ptr;
            f->rep_idx = ridx;
            f->old_count = old_cnt;
            f->old_last_ptr = old_lp;
            f->msave_pos = mpos;
            vm->cur_rep = vm->reps[ridx].prev;
            pc += 1;
            break;
        }

        case SRE_OP_ASSERT: {
            uint32_t skip = pc[1];
            int64_t dir = (int64_t)pc[2];
            if (ptr < dir) goto fail;
            size_t mpos = sre_vm_save_marks(vm);
            if (vm->oom) return -1;
            sre_frame *f = sre_vm_push_frame(vm);
            if (!f) return -1;
            f->kind = SRE_FR_ASSERT;
            f->pc2 = pc + 1u + skip;
            f->saved_ptr = ptr;
            f->msave_pos = mpos;
            f->saved_repeat = vm->cur_rep;
            f->saved_rep_len = vm->reps_len;
            f->saved_submatch = vm->submatch_idx;
            vm->submatch_idx = (int32_t)(vm->frames_len - 1);
            ptr -= dir;
            pc += 3;
            break;
        }

        case SRE_OP_ASSERT_NOT: {
            uint32_t skip = pc[1];
            int64_t dir = (int64_t)pc[2];
            if (ptr < dir) {
                pc += 1u + skip;
                break;
            }
            size_t mpos = sre_vm_save_marks(vm);
            if (vm->oom) return -1;
            sre_frame *f = sre_vm_push_frame(vm);
            if (!f) return -1;
            f->kind = SRE_FR_ASSERT_NOT;
            f->pc2 = pc + 1u + skip;
            f->saved_ptr = ptr;
            f->msave_pos = mpos;
            f->saved_repeat = vm->cur_rep;
            f->saved_rep_len = vm->reps_len;
            f->saved_submatch = vm->submatch_idx;
            vm->submatch_idx = (int32_t)(vm->frames_len - 1);
            ptr -= dir;
            pc += 3;
            break;
        }

        case SRE_OP_ATOMIC_GROUP: {
            uint32_t skip = pc[1];
            size_t mpos = sre_vm_save_marks(vm);
            if (vm->oom) return -1;
            sre_frame *f = sre_vm_push_frame(vm);
            if (!f) return -1;
            f->kind = SRE_FR_ATOMIC;
            f->pc2 = pc + 1u + skip;
            f->saved_ptr = ptr;
            f->msave_pos = mpos;
            f->saved_repeat = vm->cur_rep;
            f->saved_rep_len = vm->reps_len;
            f->saved_submatch = vm->submatch_idx;
            vm->submatch_idx = (int32_t)(vm->frames_len - 1);
            pc += 2;
            break;
        }

        case SRE_OP_POSSESSIVE_REPEAT: {
            uint32_t skip = pc[1];
            int64_t min = (int64_t)pc[2];
            int64_t max = (int64_t)pc[3];
            const uint32_t *body = pc + 4;
            const uint32_t *tail = pc + 2u + skip;
            if (max == 0) {
                pc = tail;
                break;
            }
            size_t mpos = sre_vm_save_marks(vm);
            if (vm->oom) return -1;
            sre_frame *f = sre_vm_push_frame(vm);
            if (!f) return -1;
            f->kind = SRE_FR_POSS_REP;
            f->pc1 = body;
            f->pc2 = tail;
            f->saved_ptr = ptr;
            f->count = 0;
            f->min = min;
            f->max = max;
            f->msave_pos = mpos;
            f->saved_repeat = vm->cur_rep;
            f->saved_rep_len = vm->reps_len;
            f->saved_submatch = vm->submatch_idx;
            vm->submatch_idx = (int32_t)(vm->frames_len - 1);
            pc = body;
            break;
        }

        case SRE_OP_GROUPREF:
        case SRE_OP_GROUPREF_IGNORE:
        case SRE_OP_GROUPREF_LOC_IGNORE:
        case SRE_OP_GROUPREF_UNI_IGNORE: {
            uint32_t op = pc[0];
            int64_t gidx = (int64_t)pc[1];
            int64_t m0 = gidx * 2, m1 = m0 + 1;
            if (m1 > vm->lastmark) goto fail;
            int64_t gs = vm->marks[m0], ge = vm->marks[m1];
            if (gs < 0 || ge < 0 || ge < gs) goto fail;
            int64_t glen = ge - gs;
            if (ptr + glen > end) goto fail;
            int ok = 1;
            if (op == SRE_OP_GROUPREF) {
                for (int64_t i = 0; i < glen; i++) {
                    if (sre_char_at(in, gs + i) != sre_char_at(in, ptr + i)) { ok = 0; break; }
                }
            } else if (op == SRE_OP_GROUPREF_IGNORE) {
                for (int64_t i = 0; i < glen; i++) {
                    if (sre_ascii_tolower_cp(sre_char_at(in, gs + i)) != sre_ascii_tolower_cp(sre_char_at(in, ptr + i))) { ok = 0; break; }
                }
            } else if (op == SRE_OP_GROUPREF_LOC_IGNORE) {
                for (int64_t i = 0; i < glen; i++) {
                    if (sre_loc_tolower_cp(sre_char_at(in, gs + i)) != sre_loc_tolower_cp(sre_char_at(in, ptr + i))) { ok = 0; break; }
                }
            } else {
                for (int64_t i = 0; i < glen; i++) {
                    if (sre_uni_tolower_cp(sre_char_at(in, gs + i)) != sre_uni_tolower_cp(sre_char_at(in, ptr + i))) { ok = 0; break; }
                }
            }
            if (!ok) goto fail;
            ptr += glen;
            pc += 2;
            break;
        }

        case SRE_OP_GROUPREF_EXISTS: {
            int64_t gidx = (int64_t)pc[1];
            uint32_t skip = pc[2];
            int64_t m0 = gidx * 2, m1 = m0 + 1;
            if (m1 <= vm->lastmark && vm->marks[m0] >= 0 && vm->marks[m1] >= 0) {
                pc += 3;
            } else {
                pc += 1u + skip;
            }
            break;
        }

        default:
            goto fail;
        }
        continue;

    fail:
        for (;;) {
            if (vm->frames_len == 0) return 0;
            sre_frame f = vm->frames[--vm->frames_len];
            switch (f.kind) {
            case SRE_FR_BRANCH: {
                sre_vm_restore_marks(vm, f.msave_pos);
                const uint32_t *br = f.pc1 + f.pc1[0];
                if (br[0] != 0) {
                    size_t mpos = sre_vm_save_marks(vm);
                    if (vm->oom) return -1;
                    sre_frame *nf = sre_vm_push_frame(vm);
                    if (!nf) return -1;
                    nf->kind = SRE_FR_BRANCH;
                    nf->pc1 = br;
                    nf->saved_ptr = f.saved_ptr;
                    nf->msave_pos = mpos;
                    pc = br + 1;
                    ptr = f.saved_ptr;
                    goto resume;
                }
                break;
            }
            case SRE_FR_REPEAT_ONE: {
                sre_vm_restore_marks(vm, f.msave_pos);
                int64_t cnt = f.count - 1;
                if (f.pc2[0] == SRE_OP_LITERAL) {
                    uint32_t want = f.pc2[1];
                    while (cnt >= f.min && (f.saved_ptr + cnt >= end || sre_char_at(in, f.saved_ptr + cnt) != want)) cnt--;
                }
                if (cnt >= f.min) {
                    if (cnt > f.min) {
                        size_t mpos = sre_vm_save_marks(vm);
                        if (vm->oom) return -1;
                        sre_frame *nf = sre_vm_push_frame(vm);
                        if (!nf) return -1;
                        *nf = f;
                        nf->count = cnt;
                        nf->msave_pos = mpos;
                    }
                    ptr = f.saved_ptr + cnt;
                    pc = f.pc2;
                    goto resume;
                }
                break;
            }
            case SRE_FR_MIN_REP_ONE: {
                sre_vm_restore_marks(vm, f.msave_pos);
                int64_t next_k = f.count;
                if ((f.max == (int64_t)SRE_MAXREPEAT || next_k < f.max)
                    && f.saved_ptr + next_k < end
                    && sre_count_item(in, f.pc1, f.saved_ptr + next_k, end, 1) == 1) {
                    next_k++;
                    if (f.max == (int64_t)SRE_MAXREPEAT || next_k < f.max) {
                        size_t mpos = sre_vm_save_marks(vm);
                        if (vm->oom) return -1;
                        sre_frame *nf = sre_vm_push_frame(vm);
                        if (!nf) return -1;
                        *nf = f;
                        nf->count = next_k;
                        nf->msave_pos = mpos;
                    }
                    ptr = f.saved_ptr + next_k;
                    pc = f.pc2;
                    goto resume;
                }
                break;
            }
            case SRE_FR_REP_POP:
                vm->cur_rep = f.saved_repeat;
                vm->reps_len = f.saved_rep_len;
                break;
            case SRE_FR_REP_MIN:
            case SRE_FR_MIN_UNTIL_B:
                vm->reps[f.rep_idx].count = f.old_count;
                vm->reps[f.rep_idx].last_ptr = f.old_last_ptr;
                break;
            case SRE_FR_MAX_UNTIL_B: {
                sre_vm_restore_marks(vm, f.msave_pos);
                vm->reps[f.rep_idx].count = f.old_count;
                vm->reps[f.rep_idx].last_ptr = f.old_last_ptr;
                sre_frame *nf = sre_vm_push_frame(vm);
                if (!nf) return -1;
                nf->kind = SRE_FR_MAX_UNTIL_T;
                nf->rep_idx = f.rep_idx;
                nf->old_count = f.old_count;
                nf->old_last_ptr = f.old_last_ptr;
                vm->cur_rep = vm->reps[f.rep_idx].prev;
                pc = f.pc2;
                ptr = f.saved_ptr;
                goto resume;
            }
            case SRE_FR_MAX_UNTIL_T:
                vm->cur_rep = f.rep_idx;
                vm->reps[f.rep_idx].count = f.old_count;
                vm->reps[f.rep_idx].last_ptr = f.old_last_ptr;
                break;
            case SRE_FR_MIN_UNTIL_T: {
                sre_vm_restore_marks(vm, f.msave_pos);
                vm->cur_rep = f.rep_idx;
                sre_rep_node *r = &vm->reps[f.rep_idx];
                int64_t cnt = f.old_count + 1;
                int64_t max = (int64_t)r->pattern[3];
                if ((max == (int64_t)SRE_MAXREPEAT || cnt < max) && f.saved_ptr != f.old_last_ptr) {
                    r->count = cnt;
                    r->last_ptr = f.saved_ptr;
                    sre_frame *nf = sre_vm_push_frame(vm);
                    if (!nf) return -1;
                    nf->kind = SRE_FR_MIN_UNTIL_B;
                    nf->rep_idx = f.rep_idx;
                    nf->old_count = f.old_count;
                    nf->old_last_ptr = f.old_last_ptr;
                    pc = r->pattern + 4;
                    ptr = f.saved_ptr;
                    goto resume;
                }
                break;
            }
            case SRE_FR_ASSERT:
            case SRE_FR_ATOMIC:
                vm->cur_rep = f.saved_repeat;
                vm->reps_len = f.saved_rep_len;
                vm->submatch_idx = f.saved_submatch;
                sre_vm_restore_marks(vm, f.msave_pos);
                break;
            case SRE_FR_ASSERT_NOT:
                vm->cur_rep = f.saved_repeat;
                vm->reps_len = f.saved_rep_len;
                vm->submatch_idx = f.saved_submatch;
                sre_vm_restore_marks(vm, f.msave_pos);
                pc = f.pc2;
                ptr = f.saved_ptr;
                goto resume;
            case SRE_FR_POSS_REP:
                vm->cur_rep = f.saved_repeat;
                vm->reps_len = f.saved_rep_len;
                vm->submatch_idx = f.saved_submatch;
                sre_vm_restore_marks(vm, f.msave_pos);
                if (f.count >= f.min) {
                    pc = f.pc2;
                    ptr = f.saved_ptr;
                    goto resume;
                }
                break;
            }
        }
    resume:
        ;
    }
}

/* Search using INFO prefix/charset fast-skip when present. Returns 1 on match, 0 on no match, -1 on OOM. */
static int sre_vm_search(sre_vm *vm, const rt_sre_pattern *pat, int64_t start_pos, int must_advance, int64_t *out_start, int64_t *out_end)
{
    const sre_input *in = vm->in;
    const int64_t end = vm->end;
    const uint32_t *code = pat->code;
    const size_t clen = pat->code_len;
    int64_t ptr = start_pos;
    int ma = must_advance;

    if (ptr > end) return 0;

    if (clen >= 5 && code[0] == SRE_OP_INFO) {
        uint32_t info_skip = code[1];
        uint32_t iflags = code[2];
        int64_t min_len = (int64_t)code[3];
        if (ptr + min_len > end) return 0;

        if ((iflags & SRE_INFO_PREFIX) && clen > 7) {
            int64_t plen = (int64_t)code[5];
            const uint32_t *prefix = &code[7];
            const uint32_t *overlap = &code[7 + plen];
            const uint32_t *body = code + 1u + info_skip;

            if (plen > 0 && (size_t)(7 + plen * 2) <= clen) {
                /* KMP scan for literal prefix */
                int64_t i = 0;
                int64_t pos = ptr;
                while (pos < end) {
                    uint32_t ch = sre_char_at(in, pos);
                    while (i > 0 && ch != prefix[i]) i = (int64_t)overlap[i - 1];
                    if (ch == prefix[i]) i++;
                    pos++;
                    if (i == plen) {
                        int64_t cand = pos - plen;
                        if (cand + min_len > end) return 0;
                        if ((iflags & SRE_INFO_LITERAL) && pat->groups == 0 && !(ma && cand == start_pos && plen == 0)) {
                            *out_start = cand;
                            *out_end = pos;
                            vm->lastmark = -1;
                            vm->lastindex = -1;
                            return 1;
                        }
                        int r = sre_vm_match_at(vm, body, cand, (cand == start_pos) ? ma : 0, 0, out_end);
                        if (r != 0) {
                            if (r == 1) *out_start = cand;
                            return r;
                        }
                        i = (int64_t)overlap[i - 1];
                    }
                }
                return 0;
            }
        }

        if ((iflags & SRE_INFO_CHARSET) && !(iflags & SRE_INFO_PREFIX)) {
            const uint32_t *cset = &code[5];
            const uint32_t *body = code + 1u + info_skip;
            int64_t max_start = end - min_len;
            while (ptr <= max_start) {
                if (ptr < end && !sre_charset(cset, sre_char_at(in, ptr))) {
                    ptr++;
                    ma = 0;
                    continue;
                }
                int r = sre_vm_match_at(vm, body, ptr, ma, 0, out_end);
                if (r != 0) {
                    if (r == 1) *out_start = ptr;
                    return r;
                }
                ptr++;
                ma = 0;
            }
            return 0;
        }

        /* General INFO: honour min_len bound. */
        const uint32_t *body = code + 1u + info_skip;
        int64_t max_start = end - min_len;
        while (ptr <= max_start) {
            int r = sre_vm_match_at(vm, body, ptr, ma, 0, out_end);
            if (r != 0) {
                if (r == 1) *out_start = ptr;
                return r;
            }
            ptr++;
            ma = 0;
        }
        return 0;
    }

    /* No INFO block: scan every start position ptr..end */
    while (ptr <= end) {
        int r = sre_vm_match_at(vm, code, ptr, ma, 0, out_end);
        if (r != 0) {
            if (r == 1) *out_start = ptr;
            return r;
        }
        ptr++;
        ma = 0;
    }
    return 0;
}

/* ---------- Match construction & helpers ---------- */

static rt_sre_match *sre_make_match(rt_sre_pattern *pat, rt_val str_val, const sre_input *in,
                                    int64_t pos, int64_t endpos, int64_t mstart, int64_t mend,
                                    const sre_vm *vm)
{
    rt_sre_match *m = (rt_sre_match *)rt_obj_new(&sre_match_class, sizeof(rt_sre_match));
    m->pat = pat;
    m->string = str_val;
    m->pos = pos;
    m->endpos = endpos;
    m->lastindex = vm->lastindex;
    m->groups = pat->groups;
    m->is_bytes = in->is_bytes;
    m->is_ascii = in->is_ascii;

    int64_t nslots = (pat->groups + 1) * 2;
    m->mark = (int64_t *)rt_alloc_atomic((size_t)nslots * sizeof(int64_t));
    m->mark[0] = mstart;
    m->mark[1] = mend;
    for (int64_t k = 0; k < pat->groups * 2; k++) {
        if (k <= vm->lastmark && vm->marks[k] >= 0) m->mark[2 + k] = vm->marks[k];
        else m->mark[2 + k] = -1;
    }
    /* Ensure half-open groups (start set, end unset) are treated as unmatched (-1, -1). */
    for (int64_t g = 1; g <= pat->groups; g++) {
        if (m->mark[2 * g] < 0 || m->mark[2 * g + 1] < 0) {
            m->mark[2 * g] = -1;
            m->mark[2 * g + 1] = -1;
        }
    }
    if (!in->is_ascii && in->offs) {
        m->bmark = (int64_t *)rt_alloc_atomic((size_t)nslots * sizeof(int64_t));
        for (int64_t k = 0; k < nslots; k++) {
            m->bmark[k] = m->mark[k] >= 0 ? in->offs[m->mark[k]] : -1;
        }
    } else {
        m->bmark = NULL;
    }
    return m;
}

static rt_sre_match *sre_match_self(rt_val *a, int64_t n, const char *meth)
{
    if (n < 1 || !rt_val_is_obj(a[0]) || !rt_class_is_subclass(rt_val_obj_ptr(a[0])->cls, &sre_match_class))
        rt_fail_fmt("TypeError", "descriptor '%s' requires a 're.Match' object", meth);
    return (rt_sre_match *)rt_val_obj_ptr(a[0]);
}

static rt_sre_pattern *sre_pat_self(rt_val *a, int64_t n, const char *meth)
{
    if (n < 1 || !rt_val_is_obj(a[0]) || !rt_class_is_subclass(rt_val_obj_ptr(a[0])->cls, &sre_pattern_class))
        rt_fail_fmt("TypeError", "descriptor '%s' requires a 're.Pattern' object", meth);
    return (rt_sre_pattern *)rt_val_obj_ptr(a[0]);
}

static rt_sre_scanner *sre_scan_self(rt_val *a, int64_t n, const char *meth)
{
    if (n < 1 || !rt_val_is_obj(a[0]) || !rt_class_is_subclass(rt_val_obj_ptr(a[0])->cls, &sre_scanner_class))
        rt_fail_fmt("TypeError", "descriptor '%s' requires a '_sre.SRE_Scanner' object", meth);
    return (rt_sre_scanner *)rt_val_obj_ptr(a[0]);
}

static int64_t sre_resolve_group(const rt_sre_match *m, rt_val key)
{
    int64_t idx = -1;
    if (rt_val_is_int(key) || rt_val_is_bool(key)) {
        idx = rt_val_is_bool(key) ? (rt_val_bval(key) ? 1 : 0) : rt_val_i48(key);
    } else if (rt_val_is_str(key)) {
        rt_val out;
        if (m->pat->groupindex && rt_dict_lookup(m->pat->groupindex, key, &out)) {
            idx = rt_val_is_int(out) ? rt_val_i48(out) : -1;
        } else {
            rt_fail("IndexError", "no such group");
        }
    } else if (rt_val_is_obj(key)) {
        rt_val out;
        if (obj_dunder(key, "__index__", NULL, 0, &out) && (rt_val_is_int(out) || rt_val_is_bool(out))) {
            idx = rt_val_is_bool(out) ? (rt_val_bval(out) ? 1 : 0) : rt_val_i48(out);
        } else {
            rt_fail("IndexError", "no such group");
        }
    } else {
        rt_fail("IndexError", "no such group");
    }
    if (idx < 0 || idx > m->groups) rt_fail("IndexError", "no such group");
    return idx;
}

static rt_val sre_match_slice(const rt_sre_match *m, int64_t idx, rt_val def)
{
    int64_t s = m->mark[2 * idx];
    int64_t e = m->mark[2 * idx + 1];
    if (s < 0 || e < 0) return def;
    if (m->is_bytes) {
        const unsigned char *bp = NULL;
        int64_t blen = 0;
        rt_val raw = m->string;
        if (rt_val_is_obj(raw) && rt_cls_ops) {
            rt_cls_ops->pl_unwrap_tag(&raw, RT_T_BYTES);
            if (rt_val_is_obj(raw)) rt_cls_ops->pl_unwrap_tag(&raw, RT_T_BYTEARRAY);
        }
        if (!by_buf(raw, &bp, &blen)) return def;
        if (s > blen) s = blen;
        if (e > blen) e = blen;
        if (e < s) e = s;
        return by_new(RT_T_BYTES, bp + s, e - s);
    }
    rt_val raw = m->string;
    if (rt_val_is_obj(raw) && rt_cls_ops) rt_cls_ops->pl_unwrap_tag(&raw, RT_T_STR);
    int64_t bs = m->bmark ? m->bmark[2 * idx] : s;
    int64_t be = m->bmark ? m->bmark[2 * idx + 1] : e;
    return rt_val_str(make_str(rt_val_str_ptr(raw)->p + bs, (size_t)(be - bs)));
}

/* ---------- replacement template parsing & expansion (CPython 3.15.3 compatible) ---------- */

typedef struct sre_tmpl_part {
    int is_group;        /* 0 = literal bytes/utf8 slice in buf, 1 = group index */
    int64_t group_idx;
    size_t lit_off;
    size_t lit_len;
} sre_tmpl_part;

typedef struct sre_parsed_tmpl {
    int is_bytes;
    int has_escapes;
    rt_val orig;
    char *lit_buf;
    size_t lit_len;
    size_t lit_cap;
    sre_tmpl_part *parts;
    size_t nparts;
    size_t parts_cap;
} sre_parsed_tmpl;

static void sre_tmpl_free(sre_parsed_tmpl *t)
{
    free(t->lit_buf);
    free(t->parts);
    t->lit_buf = NULL;
    t->parts = NULL;
}

static void sre_tmpl_lit_byte(sre_parsed_tmpl *t, char c)
{
    if (t->lit_len + 1 > t->lit_cap) {
        size_t nc = t->lit_cap ? t->lit_cap * 2 : 64;
        char *nb = (char *)realloc(t->lit_buf, nc);
        if (!nb) { sre_tmpl_free(t); rt_fail("MemoryError", ""); }
        t->lit_buf = nb;
        t->lit_cap = nc;
    }
    t->lit_buf[t->lit_len++] = c;
}

static void sre_tmpl_lit_bytes(sre_parsed_tmpl *t, const char *p, size_t n)
{
    if (n == 0) return;
    if (t->lit_len + n > t->lit_cap) {
        size_t nc = t->lit_cap ? t->lit_cap * 2 : 64;
        while (nc < t->lit_len + n) nc *= 2;
        char *nb = (char *)realloc(t->lit_buf, nc);
        if (!nb) { sre_tmpl_free(t); rt_fail("MemoryError", ""); }
        t->lit_buf = nb;
        t->lit_cap = nc;
    }
    memcpy(t->lit_buf + t->lit_len, p, n);
    t->lit_len += n;
}

static void sre_tmpl_push_part(sre_parsed_tmpl *t, int is_group, int64_t gidx, size_t off, size_t len)
{
    if (t->nparts == t->parts_cap) {
        size_t nc = t->parts_cap ? t->parts_cap * 2 : 16;
        sre_tmpl_part *np = (sre_tmpl_part *)realloc(t->parts, nc * sizeof(sre_tmpl_part));
        if (!np) { sre_tmpl_free(t); rt_fail("MemoryError", ""); }
        t->parts = np;
        t->parts_cap = nc;
    }
    t->parts[t->nparts].is_group = is_group;
    t->parts[t->nparts].group_idx = gidx;
    t->parts[t->nparts].lit_off = off;
    t->parts[t->nparts].lit_len = len;
    t->nparts++;
}

static void sre_tmpl_parse(sre_parsed_tmpl *t, const rt_sre_pattern *pat, rt_val repl, int is_bytes)
{
    memset(t, 0, sizeof *t);
    t->is_bytes = is_bytes;
    t->orig = repl;

    const unsigned char *p = NULL;
    int64_t n = 0;
    if (is_bytes) {
        if (!by_buf(repl, &p, &n))
            rt_fail_fmt("TypeError", "sequence item 0: expected a bytes-like object, %s found", tag_name(repl));
    } else {
        if (!rt_val_is_str(repl))
            rt_fail_fmt("TypeError", "sequence item 0: expected str instance, %s found", tag_name(repl));
        p = (const unsigned char *)rt_val_str_ptr(repl)->p;
        n = rt_val_str_ptr(repl)->len;
    }

    int has_bs = 0;
    for (int64_t i = 0; i < n; i++) {
        if (p[i] == '\\') { has_bs = 1; break; }
    }
    if (!has_bs) {
        t->has_escapes = 0;
        return;
    }
    t->has_escapes = 1;

    size_t cur_off = 0;
    int64_t i = 0;
    while (i < n) {
        if (p[i] != '\\') {
            sre_tmpl_lit_byte(t, (char)p[i]);
            i++;
            continue;
        }
        int64_t bs_pos = i;
        i++;
        if (i >= n) {
            sre_tmpl_free(t);
            rt_fail_fmt("ValueError", "bad escape (end of pattern) at position %lld", (long long)bs_pos);
        }
        unsigned char c = p[i];
        switch (c) {
        case 'a': sre_tmpl_lit_byte(t, '\a'); i++; break;
        case 'b': sre_tmpl_lit_byte(t, '\b'); i++; break;
        case 'f': sre_tmpl_lit_byte(t, '\f'); i++; break;
        case 'n': sre_tmpl_lit_byte(t, '\n'); i++; break;
        case 'r': sre_tmpl_lit_byte(t, '\r'); i++; break;
        case 't': sre_tmpl_lit_byte(t, '\t'); i++; break;
        case 'v': sre_tmpl_lit_byte(t, '\v'); i++; break;
        case '\\': sre_tmpl_lit_byte(t, '\\'); i++; break;
        case 'g': {
            i++;
            if (i >= n || p[i] != '<') {
                sre_tmpl_free(t);
                rt_fail_fmt("ValueError", "missing < at position %lld", (long long)i);
            }
            i++;
            int64_t name_start = i;
            while (i < n && p[i] != '>') i++;
            if (i >= n) {
                sre_tmpl_free(t);
                rt_fail_fmt("ValueError", "missing >, unterminated name at position %lld", (long long)name_start);
            }
            int64_t name_len = i - name_start;
            i++; /* skip '>' */
            if (name_len == 0) {
                sre_tmpl_free(t);
                rt_fail_fmt("ValueError", "missing group name at position %lld", (long long)name_start);
            }
            /* Check if all ASCII digits */
            int all_digits = 1;
            for (int64_t k = 0; k < name_len; k++) {
                if (p[name_start + k] < '0' || p[name_start + k] > '9') { all_digits = 0; break; }
            }
            int64_t gidx = -1;
            if (all_digits) {
                int64_t val = 0;
                for (int64_t k = 0; k < name_len; k++) {
                    val = val * 10 + (p[name_start + k] - '0');
                    if (val > (int64_t)SRE_MAXGROUPS) break;
                }
                if (val > pat->groups || val >= (int64_t)SRE_MAXGROUPS) {
                    sre_tmpl_free(t);
                    rt_fail_fmt("ValueError", "invalid group reference %lld at position %lld", (long long)val, (long long)name_start);
                }
                gidx = val;
            } else {
                /* Must be a valid group name in pat->groupindex */
                unsigned char c0 = p[name_start];
                int valid_id = (c0 == '_' || (c0 >= 'A' && c0 <= 'Z') || (c0 >= 'a' && c0 <= 'z') || c0 >= 0x80u);
                for (int64_t k = 1; k < name_len && valid_id; k++) {
                    unsigned char ck = p[name_start + k];
                    if (!(ck == '_' || (ck >= 'A' && ck <= 'Z') || (ck >= 'a' && ck <= 'z') || (ck >= '0' && ck <= '9') || ck >= 0x80u))
                        valid_id = 0;
                }
                if (!valid_id) {
                    sre_tmpl_free(t);
                    rt_fail_fmt("ValueError", "bad character in group name '%.*s' at position %lld",
                                (int)name_len, (const char *)(p + name_start), (long long)name_start);
                }
                rt_val kstr = rt_val_str(make_str((const char *)(p + name_start), (size_t)name_len));
                rt_val found;
                if (!pat->groupindex || !rt_dict_lookup(pat->groupindex, kstr, &found) || !rt_val_is_int(found)) {
                    sre_tmpl_free(t);
                    rt_fail_fmt("IndexError", "unknown group name '%.*s'", (int)name_len, (const char *)(p + name_start));
                }
                gidx = rt_val_i48(found);
            }
            if (t->lit_len > cur_off) {
                sre_tmpl_push_part(t, 0, 0, cur_off, t->lit_len - cur_off);
                cur_off = t->lit_len;
            }
            sre_tmpl_push_part(t, 1, gidx, 0, 0);
            break;
        }
        default:
            if (c >= '0' && c <= '9') {
                /* Octal if starts with '0', or 3 octal digits */
                int is_octal = 0;
                int64_t oct_digits = 0;
                if (c == '0') {
                    is_octal = 1;
                    oct_digits = 1;
                    if (i + 1 < n && p[i + 1] >= '0' && p[i + 1] <= '7') {
                        oct_digits = 2;
                        if (i + 2 < n && p[i + 2] >= '0' && p[i + 2] <= '7') oct_digits = 3;
                    }
                } else if (c <= '7' && i + 2 < n && p[i + 1] >= '0' && p[i + 1] <= '7' && p[i + 2] >= '0' && p[i + 2] <= '7') {
                    is_octal = 1;
                    oct_digits = 3;
                }
                if (is_octal) {
                    uint32_t val = 0;
                    for (int64_t k = 0; k < oct_digits; k++) val = val * 8u + (uint32_t)(p[i + k] - '0');
                    if (val > 0xFFu) {
                        sre_tmpl_free(t);
                        rt_fail_fmt("ValueError", "octal escape value \\%.*s outside of range 0-0o377 at position %lld",
                                    (int)oct_digits, (const char *)(p + i), (long long)bs_pos);
                    }
                    if (is_bytes || val < 0x80u) {
                        sre_tmpl_lit_byte(t, (char)(unsigned char)val);
                    } else {
                        char ub[4];
                        size_t ulen = u8_encode(val, ub);
                        sre_tmpl_lit_bytes(t, ub, ulen);
                    }
                    i += oct_digits;
                } else {
                    int64_t gidx = c - '0';
                    int64_t gpos = i;
                    i++;
                    if (i < n && p[i] >= '0' && p[i] <= '9') {
                        gidx = gidx * 10 + (p[i] - '0');
                        i++;
                    }
                    if (gidx > pat->groups) {
                        sre_tmpl_free(t);
                        rt_fail_fmt("ValueError", "invalid group reference %lld at position %lld", (long long)gidx, (long long)gpos);
                    }
                    if (t->lit_len > cur_off) {
                        sre_tmpl_push_part(t, 0, 0, cur_off, t->lit_len - cur_off);
                        cur_off = t->lit_len;
                    }
                    sre_tmpl_push_part(t, 1, gidx, 0, 0);
                }
            } else if ((c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z')) {
                sre_tmpl_free(t);
                rt_fail_fmt("ValueError", "bad escape \\%c at position %lld", (char)c, (long long)bs_pos);
            } else {
                /* Non-ASCII-letter escape: keep literal backslash + char */
                sre_tmpl_lit_byte(t, '\\');
                sre_tmpl_lit_byte(t, (char)c);
                i++;
            }
            break;
        }
    }
    if (t->lit_len > cur_off) {
        sre_tmpl_push_part(t, 0, 0, cur_off, t->lit_len - cur_off);
    }
}

/* Append expanded template into a dynamic byte buffer (either UTF-8 str bytes or raw bytes). */
typedef struct sre_buf {
    unsigned char *p;
    size_t len;
    size_t cap;
} sre_buf;

static void sre_buf_put(sre_buf *b, const unsigned char *s, size_t n)
{
    if (n == 0) return;
    if (b->len + n > b->cap) {
        size_t nc = b->cap ? b->cap * 2 : 128;
        while (nc < b->len + n) nc *= 2;
        unsigned char *np = (unsigned char *)realloc(b->p, nc);
        if (!np) { free(b->p); b->p = NULL; rt_fail("MemoryError", ""); }
        b->p = np;
        b->cap = nc;
    }
    memcpy(b->p + b->len, s, n);
    b->len += n;
}

static void sre_tmpl_expand_into(const sre_parsed_tmpl *t, const rt_sre_match *m, sre_buf *out)
{
    if (!t->has_escapes) {
        if (t->is_bytes) {
            const unsigned char *bp = NULL;
            int64_t blen = 0;
            by_buf(t->orig, &bp, &blen);
            sre_buf_put(out, bp, (size_t)blen);
        } else {
            sre_buf_put(out, (const unsigned char *)rt_val_str_ptr(t->orig)->p, (size_t)rt_val_str_ptr(t->orig)->len);
        }
        return;
    }
    for (size_t i = 0; i < t->nparts; i++) {
        const sre_tmpl_part *pt = &t->parts[i];
        if (!pt->is_group) {
            sre_buf_put(out, (const unsigned char *)(t->lit_buf + pt->lit_off), pt->lit_len);
        } else {
            int64_t g = pt->group_idx;
            int64_t s = m->mark[2 * g];
            int64_t e = m->mark[2 * g + 1];
            if (s < 0 || e < 0) continue; /* unmatched group expands to empty */
            if (m->is_bytes) {
                const unsigned char *bp = NULL;
                int64_t blen = 0;
                rt_val raw = m->string;
                if (rt_val_is_obj(raw) && rt_cls_ops) {
                    rt_cls_ops->pl_unwrap_tag(&raw, RT_T_BYTES);
                    if (rt_val_is_obj(raw)) rt_cls_ops->pl_unwrap_tag(&raw, RT_T_BYTEARRAY);
                }
                if (by_buf(raw, &bp, &blen) && s <= blen && e <= blen && e > s) {
                    sre_buf_put(out, bp + s, (size_t)(e - s));
                }
            } else {
                rt_val raw = m->string;
                if (rt_val_is_obj(raw) && rt_cls_ops) rt_cls_ops->pl_unwrap_tag(&raw, RT_T_STR);
                int64_t bs = m->bmark ? m->bmark[2 * g] : s;
                int64_t be = m->bmark ? m->bmark[2 * g + 1] : e;
                if (be > bs) sre_buf_put(out, (const unsigned char *)(rt_val_str_ptr(raw)->p + bs), (size_t)(be - bs));
            }
        }
    }
}

/* ---------- Match methods & properties ---------- */

static rt_val sre_m_pos(rt_val *a, int64_t n) { return rt_val_int(sre_match_self(a, n, "pos")->pos); }
static rt_val sre_m_endpos(rt_val *a, int64_t n) { return rt_val_int(sre_match_self(a, n, "endpos")->endpos); }
static rt_val sre_m_re(rt_val *a, int64_t n) { return rt_val_obj(&sre_match_self(a, n, "re")->pat->hdr); }
static rt_val sre_m_string(rt_val *a, int64_t n) { return sre_match_self(a, n, "string")->string; }

static rt_val sre_m_lastindex(rt_val *a, int64_t n)
{
    rt_sre_match *m = sre_match_self(a, n, "lastindex");
    return m->lastindex >= 1 ? rt_val_int(m->lastindex) : rt_val_none();
}

static rt_val sre_m_lastgroup(rt_val *a, int64_t n)
{
    rt_sre_match *m = sre_match_self(a, n, "lastgroup");
    if (m->lastindex >= 1 && m->pat->indexgroup && m->lastindex < m->pat->indexgroup->len) {
        return m->pat->indexgroup->items[m->lastindex];
    }
    return rt_val_none();
}

static rt_val sre_m_regs(rt_val *a, int64_t n)
{
    rt_sre_match *m = sre_match_self(a, n, "regs");
    int64_t cnt = m->groups + 1;
    rt_tuple *res = rt_tuple_new(cnt);
    for (int64_t i = 0; i < cnt; i++) {
        rt_tuple *pair = rt_tuple_new(2);
        pair->items[0] = rt_val_int(m->mark[2 * i]);
        pair->items[1] = rt_val_int(m->mark[2 * i + 1]);
        res->items[i] = rt_val_tuple(pair);
    }
    return rt_val_tuple(res);
}

static rt_val sre_m_group(rt_val *a, int64_t n)
{
    rt_sre_match *m = sre_match_self(a, n, "group");
    if (n == 1) return sre_match_slice(m, 0, rt_val_none());
    if (n == 2) return sre_match_slice(m, sre_resolve_group(m, a[1]), rt_val_none());
    rt_tuple *t = rt_tuple_new(n - 1);
    for (int64_t i = 1; i < n; i++) {
        t->items[i - 1] = sre_match_slice(m, sre_resolve_group(m, a[i]), rt_val_none());
    }
    return rt_val_tuple(t);
}

static rt_val sre_m_getitem(rt_val *a, int64_t n)
{
    rt_sre_match *m = sre_match_self(a, n, "__getitem__");
    if (n != 2) rt_fail_fmt("TypeError", "__getitem__() takes exactly one argument (%lld given)", (long long)(n - 1));
    return sre_match_slice(m, sre_resolve_group(m, a[1]), rt_val_none());
}

static rt_val sre_m_groups(rt_val *a, int64_t n)
{
    rt_sre_match *m = sre_match_self(a, n, "groups");
    rt_val def = a[1];
    rt_tuple *t = rt_tuple_new(m->groups);
    for (int64_t g = 1; g <= m->groups; g++) {
        t->items[g - 1] = sre_match_slice(m, g, def);
    }
    return rt_val_tuple(t);
}

static rt_val sre_m_groupdict(rt_val *a, int64_t n)
{
    rt_sre_match *m = sre_match_self(a, n, "groupdict");
    rt_val def = a[1];
    rt_dict *res = rt_dict_new();
    rt_dict *gi = m->pat->groupindex;
    if (gi) {
        for (int64_t i = 0; i < gi->nent; i++) {
            if (rt_val_is_dummy(gi->ent[i].key)) continue;
            rt_val iv = gi->ent[i].value;
            int64_t gidx = rt_val_is_int(iv) ? rt_val_i48(iv) : -1;
            rt_val gval = (gidx >= 0 && gidx <= m->groups) ? sre_match_slice(m, gidx, def) : def;
            rt_dict_set(res, gi->ent[i].key, gval);
        }
    }
    return rt_val_dict(res);
}

static rt_val sre_m_start(rt_val *a, int64_t n)
{
    rt_sre_match *m = sre_match_self(a, n, "start");
    int64_t idx = sre_resolve_group(m, a[1]);
    return rt_val_int(m->mark[2 * idx]);
}

static rt_val sre_m_end(rt_val *a, int64_t n)
{
    rt_sre_match *m = sre_match_self(a, n, "end");
    int64_t idx = sre_resolve_group(m, a[1]);
    return rt_val_int(m->mark[2 * idx + 1]);
}

static rt_val sre_m_span(rt_val *a, int64_t n)
{
    rt_sre_match *m = sre_match_self(a, n, "span");
    int64_t idx = sre_resolve_group(m, a[1]);
    rt_tuple *t = rt_tuple_new(2);
    t->items[0] = rt_val_int(m->mark[2 * idx]);
    t->items[1] = rt_val_int(m->mark[2 * idx + 1]);
    return rt_val_tuple(t);
}

static rt_val sre_m_expand(rt_val *a, int64_t n)
{
    rt_sre_match *m = sre_match_self(a, n, "expand");
    sre_parsed_tmpl tmpl;
    sre_tmpl_parse(&tmpl, m->pat, a[1], m->is_bytes);
    sre_buf out = { NULL, 0, 0 };
    sre_tmpl_expand_into(&tmpl, m, &out);
    sre_tmpl_free(&tmpl);
    rt_val res = m->is_bytes
        ? by_new(RT_T_BYTES, out.p, (int64_t)out.len)
        : rt_val_str(make_str(out.p ? (const char *)out.p : "", out.len));
    free(out.p);
    return res;
}

static rt_val sre_m_bool(rt_val *a, int64_t n)
{
    (void)sre_match_self(a, n, "__bool__");
    return rt_val_bool(1);
}

static rt_val sre_m_repr(rt_val *a, int64_t n)
{
    rt_sre_match *m = sre_match_self(a, n, "__repr__");
    rt_val g0 = sre_match_slice(m, 0, rt_val_none());
    rt_str mr = rt_val_repr(g0);
    /* CPython truncates match repr at 50 characters */
    int64_t show_bytes = mr.len;
    int64_t cp_cnt = 0;
    for (int64_t i = 0; i < mr.len; ) {
        if (cp_cnt == 50) { show_bytes = i; break; }
        i += u8_lead_len((unsigned char)mr.p[i]);
        cp_cnt++;
    }
    char hdr[96];
    snprintf(hdr, sizeof hdr, "<re.Match object; span=(%lld, %lld), match=",
             (long long)m->mark[0], (long long)m->mark[1]);
    size_t mark = g_sb.len;
    sb_puts(hdr);
    sb_put(mr.p, (size_t)show_bytes);
    sb_putc('>');
    return rt_val_str(sb_take(mark));
}

/* ---------- Pattern methods & properties ---------- */

static rt_val sre_p_pattern(rt_val *a, int64_t n) { return sre_pat_self(a, n, "pattern")->pattern; }
static rt_val sre_p_flags(rt_val *a, int64_t n) { return rt_val_int(sre_pat_self(a, n, "flags")->flags); }
static rt_val sre_p_groups(rt_val *a, int64_t n) { return rt_val_int(sre_pat_self(a, n, "groups")->groups); }
static rt_val sre_p_groupindex(rt_val *a, int64_t n)
{
    rt_dict *gi = sre_pat_self(a, n, "groupindex")->groupindex;
    if (!gi || gi->len == 0) return rt_val_dict(rt_dict_new());
    return rt_val_dict(gi);
}

static rt_val sre_pat_do_match(rt_sre_pattern *pat, rt_val str_val, int64_t pos, int64_t endpos, int mode)
{
    /* mode: 0 = match/prefixmatch, 1 = search, 2 = fullmatch */
    sre_input in;
    sre_input_init(&in, pat, str_val);
    sre_clamp_range(in.char_len, &pos, &endpos);
    if (pos > endpos) return rt_val_none();

    sre_vm vm;
    sre_vm_init(&vm, &in, pat, endpos);
    if (vm.oom) { sre_vm_free(&vm); rt_fail("MemoryError", ""); }

    int64_t mstart = pos, mend = pos;
    int r;
    if (mode == 1) {
        r = sre_vm_search(&vm, pat, pos, 0, &mstart, &mend);
    } else {
        r = sre_vm_match_at(&vm, pat->code, pos, 0, mode == 2 ? 1 : 0, &mend);
    }
    if (r < 0) { sre_vm_free(&vm); rt_fail("MemoryError", ""); }
    if (r == 0) { sre_vm_free(&vm); return rt_val_none(); }

    rt_sre_match *m = sre_make_match(pat, str_val, &in, pos, endpos, mstart, mend, &vm);
    sre_vm_free(&vm);
    return rt_val_obj(&m->hdr);
}

static rt_val sre_p_match(rt_val *a, int64_t n)
{
    rt_sre_pattern *pat = sre_pat_self(a, n, "match");
    return sre_pat_do_match(pat, a[1], tm_int_arg(a[2]), tm_int_arg(a[3]), 0);
}

static rt_val sre_p_search(rt_val *a, int64_t n)
{
    rt_sre_pattern *pat = sre_pat_self(a, n, "search");
    return sre_pat_do_match(pat, a[1], tm_int_arg(a[2]), tm_int_arg(a[3]), 1);
}

static rt_val sre_p_fullmatch(rt_val *a, int64_t n)
{
    rt_sre_pattern *pat = sre_pat_self(a, n, "fullmatch");
    return sre_pat_do_match(pat, a[1], tm_int_arg(a[2]), tm_int_arg(a[3]), 2);
}

static rt_val sre_p_findall(rt_val *a, int64_t n)
{
    rt_sre_pattern *pat = sre_pat_self(a, n, "findall");
    rt_val str_val = a[1];
    int64_t pos = tm_int_arg(a[2]);
    int64_t endpos = tm_int_arg(a[3]);

    sre_input in;
    sre_input_init(&in, pat, str_val);
    sre_clamp_range(in.char_len, &pos, &endpos);

    rt_list *out = rt_list_new();
    if (pos > endpos) return rt_val_list(out);

    sre_vm vm;
    sre_vm_init(&vm, &in, pat, endpos);
    if (vm.oom) { sre_vm_free(&vm); rt_fail("MemoryError", ""); }

    int must_advance = 0;
    rt_val empty = sre_empty_val(in.is_bytes);

    while (pos <= endpos) {
        int64_t ms = pos, me = pos;
        int r = sre_vm_search(&vm, pat, pos, must_advance, &ms, &me);
        if (r < 0) { sre_vm_free(&vm); rt_fail("MemoryError", ""); }
        if (r == 0) break;

        if (pat->groups == 0) {
            rt_list_append(out, sre_slice_input(&in, ms, me));
        } else if (pat->groups == 1) {
            int64_t gs = (1 <= vm.lastmark) ? vm.marks[0] : -1;
            int64_t ge = (1 <= vm.lastmark) ? vm.marks[1] : -1;
            rt_list_append(out, (gs >= 0 && ge >= 0) ? sre_slice_input(&in, gs, ge) : empty);
        } else {
            rt_tuple *tup = rt_tuple_new(pat->groups);
            for (int64_t g = 0; g < pat->groups; g++) {
                int64_t gs = (2 * g + 1 <= vm.lastmark) ? vm.marks[2 * g] : -1;
                int64_t ge = (2 * g + 1 <= vm.lastmark) ? vm.marks[2 * g + 1] : -1;
                tup->items[g] = (gs >= 0 && ge >= 0) ? sre_slice_input(&in, gs, ge) : empty;
            }
            rt_list_append(out, rt_val_tuple(tup));
        }

        must_advance = (ms == me);
        pos = me;
    }

    sre_vm_free(&vm);
    return rt_val_list(out);
}

static rt_val sre_p_split(rt_val *a, int64_t n)
{
    rt_sre_pattern *pat = sre_pat_self(a, n, "split");
    rt_val str_val = a[1];
    int64_t maxsplit = tm_int_arg(a[2]);

    sre_input in;
    sre_input_init(&in, pat, str_val);
    rt_list *out = rt_list_new();

    if (maxsplit < 0) {
        rt_list_append(out, sre_slice_input(&in, 0, in.char_len));
        return rt_val_list(out);
    }

    sre_vm vm;
    sre_vm_init(&vm, &in, pat, in.char_len);
    if (vm.oom) { sre_vm_free(&vm); rt_fail("MemoryError", ""); }

    int64_t pos = 0;
    int64_t last = 0;
    int64_t splits = 0;
    int must_advance = 0;

    while (pos <= in.char_len) {
        if (maxsplit > 0 && splits >= maxsplit) break;
        int64_t ms = pos, me = pos;
        int r = sre_vm_search(&vm, pat, pos, must_advance, &ms, &me);
        if (r < 0) { sre_vm_free(&vm); rt_fail("MemoryError", ""); }
        if (r == 0) break;

        rt_list_append(out, sre_slice_input(&in, last, ms));
        for (int64_t g = 0; g < pat->groups; g++) {
            int64_t gs = (2 * g + 1 <= vm.lastmark) ? vm.marks[2 * g] : -1;
            int64_t ge = (2 * g + 1 <= vm.lastmark) ? vm.marks[2 * g + 1] : -1;
            rt_list_append(out, (gs >= 0 && ge >= 0) ? sre_slice_input(&in, gs, ge) : rt_val_none());
        }
        splits++;
        last = me;
        must_advance = (ms == me);
        pos = me;
    }

    rt_list_append(out, sre_slice_input(&in, last, in.char_len));
    sre_vm_free(&vm);
    return rt_val_list(out);
}

static rt_val sre_pat_do_subn(rt_sre_pattern *pat, rt_val repl, rt_val str_val, int64_t count, int return_tuple)
{
    sre_input in;
    sre_input_init(&in, pat, str_val);

    int is_callable = rt_val_bval(rt_f3_callable(&repl, 1)) ? 1 : 0;
    sre_parsed_tmpl tmpl;
    memset(&tmpl, 0, sizeof tmpl);
    if (!is_callable) {
        sre_tmpl_parse(&tmpl, pat, repl, in.is_bytes);
    }

    if (count < 0) {
        if (!is_callable) sre_tmpl_free(&tmpl);
        rt_val orig_res = in.is_bytes ? by_new(RT_T_BYTES, in.raw, in.raw_len) : str_val;
        if (!return_tuple) return orig_res;
        rt_tuple *tup = rt_tuple_new(2);
        tup->items[0] = orig_res;
        tup->items[1] = rt_val_int(0);
        return rt_val_tuple(tup);
    }

    rt_list *pieces = rt_list_new();
    int64_t pos = 0;
    int64_t last = 0;
    int64_t nsubs = 0;
    int must_advance = 0;

    while (pos <= in.char_len) {
        if (count > 0 && nsubs >= count) break;
        sre_vm vm;
        sre_vm_init(&vm, &in, pat, in.char_len);
        if (vm.oom) {
            sre_vm_free(&vm);
            if (!is_callable) sre_tmpl_free(&tmpl);
            rt_fail("MemoryError", "");
        }
        int64_t ms = pos, me = pos;
        int r = sre_vm_search(&vm, pat, pos, must_advance, &ms, &me);
        if (r < 0) {
            sre_vm_free(&vm);
            if (!is_callable) sre_tmpl_free(&tmpl);
            rt_fail("MemoryError", "");
        }
        if (r == 0) {
            sre_vm_free(&vm);
            break;
        }
        rt_sre_match *m = sre_make_match(pat, str_val, &in, 0, in.char_len, ms, me, &vm);
        sre_vm_free(&vm);

        if (ms > last) rt_list_append(pieces, sre_slice_input(&in, last, ms));

        if (is_callable) {
            rt_val mval = rt_val_obj(&m->hdr);
            rt_val rep = rt_val_call(repl, &mval, 1);
            if (in.is_bytes) {
                const unsigned char *bp = NULL;
                int64_t blen = 0;
                if (!by_buf(rep, &bp, &blen))
                    rt_fail_fmt("TypeError", "sequence item %lld: expected a bytes-like object, %s found",
                                (long long)pieces->len, tag_name(rep));
                rt_list_append(pieces, by_new(RT_T_BYTES, bp, blen));
            } else {
                if (!rt_val_is_str(rep))
                    rt_fail_fmt("TypeError", "sequence item %lld: expected str instance, %s found",
                                (long long)pieces->len, tag_name(rep));
                rt_list_append(pieces, rep);
            }
            /* Re-refresh raw pointer in case str_val is a bytearray or GC moved anything */
            sre_input_refresh_raw(&in, str_val);
        } else {
            sre_buf eb = { NULL, 0, 0 };
            sre_tmpl_expand_into(&tmpl, m, &eb);
            rt_val ev = in.is_bytes
                ? by_new(RT_T_BYTES, eb.p, (int64_t)eb.len)
                : rt_val_str(make_str(eb.p ? (const char *)eb.p : "", eb.len));
            free(eb.p);
            rt_list_append(pieces, ev);
        }

        nsubs++;
        last = me;
        must_advance = (ms == me);
        pos = me;
    }

    if (!is_callable) sre_tmpl_free(&tmpl);

    rt_val res_val;
    if (nsubs == 0) {
        res_val = in.is_bytes ? by_new(RT_T_BYTES, in.raw, in.raw_len) : str_val;
    } else {
        if (last < in.char_len) rt_list_append(pieces, sre_slice_input(&in, last, in.char_len));
        size_t total = 0;
        for (int64_t i = 0; i < pieces->len; i++) {
            rt_val it = rt_list_item(pieces, i);
            if (in.is_bytes) {
                const unsigned char *bp = NULL;
                int64_t blen = 0;
                by_buf(it, &bp, &blen);
                total += (size_t)blen;
            } else {
                total += (size_t)rt_val_str_ptr(it)->len;
            }
        }
        if (in.is_bytes) {
            rt_bytes *b = by_alloc((int64_t)total, (int64_t)total);
            size_t off = 0;
            for (int64_t i = 0; i < pieces->len; i++) {
                const unsigned char *bp = NULL;
                int64_t blen = 0;
                by_buf(rt_list_item(pieces, i), &bp, &blen);
                if (blen > 0) { memcpy(b->p + off, bp, (size_t)blen); off += (size_t)blen; }
            }
            res_val = rt_val_bytes_val(b);
        } else {
            char *buf = (char *)arena_alloc(total + 1);
            size_t off = 0;
            for (int64_t i = 0; i < pieces->len; i++) {
                rt_str s = *rt_val_str_ptr(rt_list_item(pieces, i));
                if (s.len > 0) { memcpy(buf + off, s.p, (size_t)s.len); off += (size_t)s.len; }
            }
            buf[off] = '\0';
            res_val = rt_val_str((rt_str){ buf, (int64_t)off });
        }
    }

    if (!return_tuple) return res_val;
    rt_tuple *tup = rt_tuple_new(2);
    tup->items[0] = res_val;
    tup->items[1] = rt_val_int(nsubs);
    return rt_val_tuple(tup);
}

static rt_val sre_p_sub(rt_val *a, int64_t n)
{
    rt_sre_pattern *pat = sre_pat_self(a, n, "sub");
    return sre_pat_do_subn(pat, a[1], a[2], tm_int_arg(a[3]), 0);
}

static rt_val sre_p_subn(rt_val *a, int64_t n)
{
    rt_sre_pattern *pat = sre_pat_self(a, n, "subn");
    return sre_pat_do_subn(pat, a[1], a[2], tm_int_arg(a[3]), 1);
}

static rt_val sre_p_finditer(rt_val *a, int64_t n)
{
    rt_sre_pattern *pat = sre_pat_self(a, n, "finditer");
    rt_val str_val = a[1];
    int64_t pos = tm_int_arg(a[2]);
    int64_t endpos = tm_int_arg(a[3]);

    sre_input in;
    sre_input_init(&in, pat, str_val);
    sre_clamp_range(in.char_len, &pos, &endpos);

    rt_sre_finditer *it = (rt_sre_finditer *)rt_obj_new(&sre_finditer_class, sizeof(rt_sre_finditer));
    it->pat = pat;
    it->string = str_val;
    it->start_pos = pos;
    it->pos = pos;
    it->endpos = endpos;
    it->must_advance = 0;
    it->done = pos > endpos ? 1 : 0;
    it->is_bytes = in.is_bytes;
    it->is_ascii = in.is_ascii;
    it->char_len = in.char_len;
    it->cps = in.cps;
    it->offs = in.offs;
    return rt_val_obj(&it->hdr);
}

static rt_val sre_fi_iter(rt_val *a, int64_t n)
{
    if (n != 1 || !rt_val_is_obj(a[0]) || !rt_class_is_subclass(rt_val_obj_ptr(a[0])->cls, &sre_finditer_class))
        rt_fail("TypeError", "descriptor '__iter__' requires a 'callable_iterator' object");
    return a[0];
}

static rt_val sre_fi_next(rt_val *a, int64_t n)
{
    if (n != 1 || !rt_val_is_obj(a[0]) || !rt_class_is_subclass(rt_val_obj_ptr(a[0])->cls, &sre_finditer_class))
        rt_fail("TypeError", "descriptor '__next__' requires a 'callable_iterator' object");
    rt_sre_finditer *it = (rt_sre_finditer *)rt_val_obj_ptr(a[0]);
    if (it->done || it->pos > it->endpos) {
        it->done = 1;
        rt_fail("StopIteration", "");
    }
    sre_input in;
    in.is_bytes = it->is_bytes;
    in.is_ascii = it->is_ascii;
    in.char_len = it->char_len;
    in.cps = it->cps;
    in.offs = it->offs;
    sre_input_refresh_raw(&in, it->string);
    int64_t eff_end = it->endpos <= in.char_len ? it->endpos : in.char_len;
    if (it->pos > eff_end) {
        it->done = 1;
        rt_fail("StopIteration", "");
    }
    sre_vm vm;
    sre_vm_init(&vm, &in, it->pat, eff_end);
    if (vm.oom) { sre_vm_free(&vm); rt_fail("MemoryError", ""); }

    int64_t ms = it->pos, me = it->pos;
    int r = sre_vm_search(&vm, it->pat, it->pos, it->must_advance, &ms, &me);
    if (r < 0) { sre_vm_free(&vm); rt_fail("MemoryError", ""); }
    if (r == 0) {
        sre_vm_free(&vm);
        it->done = 1;
        rt_fail("StopIteration", "");
    }
    rt_sre_match *m = sre_make_match(it->pat, it->string, &in, it->start_pos, eff_end, ms, me, &vm);
    sre_vm_free(&vm);
    it->must_advance = (ms == me);
    it->pos = me;
    return rt_val_obj(&m->hdr);
}

static rt_val sre_p_scanner(rt_val *a, int64_t n)
{
    rt_sre_pattern *pat = sre_pat_self(a, n, "scanner");
    rt_val str_val = a[1];
    int64_t pos = tm_int_arg(a[2]);
    int64_t endpos = tm_int_arg(a[3]);

    sre_input in;
    sre_input_init(&in, pat, str_val);
    sre_clamp_range(in.char_len, &pos, &endpos);

    rt_sre_scanner *sc = (rt_sre_scanner *)rt_obj_new(&sre_scanner_class, sizeof(rt_sre_scanner));
    sc->pat = pat;
    sc->string = str_val;
    sc->start_pos = pos;
    sc->pos = pos;
    sc->endpos = endpos;
    sc->must_advance = 0;
    sc->is_bytes = in.is_bytes;
    sc->is_ascii = in.is_ascii;
    sc->char_len = in.char_len;
    sc->cps = in.cps;
    sc->offs = in.offs;
    return rt_val_obj(&sc->hdr);
}

static rt_val sre_sc_pattern(rt_val *a, int64_t n)
{
    return rt_val_obj(&sre_scan_self(a, n, "pattern")->pat->hdr);
}

static rt_val sre_sc_run(rt_sre_scanner *sc, int do_search)
{
    sre_input in;
    in.is_bytes = sc->is_bytes;
    in.is_ascii = sc->is_ascii;
    in.char_len = sc->char_len;
    in.cps = sc->cps;
    in.offs = sc->offs;
    sre_input_refresh_raw(&in, sc->string);
    int64_t eff_end = sc->endpos <= in.char_len ? sc->endpos : in.char_len;
    if (sc->pos > eff_end) return rt_val_none();

    sre_vm vm;
    sre_vm_init(&vm, &in, sc->pat, eff_end);
    if (vm.oom) { sre_vm_free(&vm); rt_fail("MemoryError", ""); }

    int64_t ms = sc->pos, me = sc->pos;
    int r;
    if (do_search) {
        r = sre_vm_search(&vm, sc->pat, sc->pos, sc->must_advance, &ms, &me);
    } else {
        r = sre_vm_match_at(&vm, sc->pat->code, sc->pos, sc->must_advance, 0, &me);
    }
    if (r < 0) { sre_vm_free(&vm); rt_fail("MemoryError", ""); }
    if (r == 0) { sre_vm_free(&vm); return rt_val_none(); }

    rt_sre_match *m = sre_make_match(sc->pat, sc->string, &in, sc->start_pos, eff_end, ms, me, &vm);
    sre_vm_free(&vm);
    sc->must_advance = (ms == me);
    sc->pos = me;
    return rt_val_obj(&m->hdr);
}

static rt_val sre_sc_match(rt_val *a, int64_t n)
{
    if (n != 1) rt_fail_fmt("TypeError", "match() takes no arguments (%lld given)", (long long)(n - 1));
    return sre_sc_run(sre_scan_self(a, n, "match"), 0);
}

static rt_val sre_sc_search(rt_val *a, int64_t n)
{
    if (n != 1) rt_fail_fmt("TypeError", "search() takes no arguments (%lld given)", (long long)(n - 1));
    return sre_sc_run(sre_scan_self(a, n, "search"), 1);
}

static rt_val sre_p_repr(rt_val *a, int64_t n)
{
    rt_sre_pattern *pat = sre_pat_self(a, n, "__repr__");
    rt_str pr = rt_val_repr(pat->pattern);
    int64_t show_bytes = pr.len;
    if (!rt_val_is_none(pat->pattern)) {
        int64_t cp_cnt = 0;
        for (int64_t i = 0; i < pr.len; ) {
            if (cp_cnt == 200) { show_bytes = i; break; }
            i += u8_lead_len((unsigned char)pr.p[i]);
            cp_cnt++;
        }
    }
    int64_t fl = pat->flags;
    if (pat->is_bytes != 1 && (fl & (SRE_FLAG_UNICODE | SRE_FLAG_ASCII)) == SRE_FLAG_UNICODE) {
        fl &= ~SRE_FLAG_UNICODE;
    }

    size_t mark = g_sb.len;
    sb_puts("re.compile(");
    sb_put(pr.p, (size_t)show_bytes);
    if (fl != 0) {
        static const struct { int64_t bit; const char *name; } flag_names[] = {
            { SRE_FLAG_IGNORECASE, "re.IGNORECASE" },
            { SRE_FLAG_LOCALE,     "re.LOCALE"     },
            { SRE_FLAG_MULTILINE,  "re.MULTILINE"  },
            { SRE_FLAG_DOTALL,     "re.DOTALL"     },
            { SRE_FLAG_UNICODE,    "re.UNICODE"    },
            { SRE_FLAG_VERBOSE,    "re.VERBOSE"    },
            { SRE_FLAG_DEBUG,      "re.DEBUG"      },
            { SRE_FLAG_ASCII,      "re.ASCII"      },
        };
        sb_puts(", ");
        int first = 1;
        int64_t rem = fl;
        for (size_t k = 0; k < sizeof flag_names / sizeof flag_names[0]; k++) {
            if (rem & flag_names[k].bit) {
                if (!first) sb_putc('|');
                sb_puts(flag_names[k].name);
                first = 0;
                rem &= ~flag_names[k].bit;
            }
        }
        if (rem != 0) {
            char hb[32];
            if (!first) sb_putc('|');
            snprintf(hb, sizeof hb, "0x%llx", (unsigned long long)rem);
            sb_puts(hb);
        }
    }
    sb_putc(')');
    return rt_val_str(sb_take(mark));
}

static rt_val sre_p_eq(rt_val *a, int64_t n)
{
    rt_sre_pattern *p1 = sre_pat_self(a, n, "__eq__");
    if (n != 2) rt_fail_fmt("TypeError", "__eq__() takes exactly one argument (%lld given)", (long long)(n - 1));
    if (!rt_val_is_obj(a[1]) || !rt_class_is_subclass(rt_val_obj_ptr(a[1])->cls, &sre_pattern_class))
        return rt_not_implemented();
    rt_sre_pattern *p2 = (rt_sre_pattern *)rt_val_obj_ptr(a[1]);
    if (p1 == p2) return rt_val_bool(1);
    if (p1->flags != p2->flags || p1->is_bytes != p2->is_bytes) return rt_val_bool(0);
    if (p1->code_len != p2->code_len) return rt_val_bool(0);
    if (p1->code_len > 0 && memcmp(p1->code, p2->code, p1->code_len * sizeof(uint32_t)) != 0) return rt_val_bool(0);
    return rt_val_bool(rt_val_eq(p1->pattern, p2->pattern));
}

static rt_val sre_p_ne(rt_val *a, int64_t n)
{
    rt_val r = sre_p_eq(a, n);
    if (rt_val_is_bool(r)) return rt_val_bool(!rt_val_bval(r));
    return r;
}

static rt_val sre_p_hash(rt_val *a, int64_t n)
{
    rt_sre_pattern *pat = sre_pat_self(a, n, "__hash__");
    if (n != 1) rt_fail_fmt("TypeError", "__hash__() takes no arguments (%lld given)", (long long)(n - 1));
    const char *bad = NULL;
    int64_t h = py_hash(pat->pattern, &bad);
    if (bad) rt_fail_fmt("TypeError", "unhashable type: '%s'", bad);
    uint64_t u = (uint64_t)h * 1000003ull ^ (uint64_t)pat->flags ^ ((uint64_t)(unsigned int)(pat->is_bytes + 2) << 17);
    int64_t res = (int64_t)u;
    if (res == -1) res = -2;
    return rt_val_int(res);
}

/* ---------- module-level functions ---------- */

static int32_t sre_c_int_arg(rt_val v)
{
    int64_t x = tm_int_arg(v);
    if (x < INT32_MIN || x > INT32_MAX)
        rt_fail("OverflowError", "Python int too large to convert to C int");
    return (int32_t)x;
}

static rt_val sre_fn_getcodesize(rt_val *a, int64_t n)
{
    (void)a;
    if (n != 0) rt_fail_fmt("TypeError", "getcodesize() takes no arguments (%lld given)", (long long)n);
    return rt_val_int(SRE_CODESIZE);
}

static rt_val sre_fn_ascii_tolower(rt_val *a, int64_t n)
{
    if (n != 1) rt_fail_fmt("TypeError", "ascii_tolower() takes exactly one argument (%lld given)", (long long)n);
    int32_t c = sre_c_int_arg(a[0]);
    if (c >= 'A' && c <= 'Z') c += 32;
    return rt_val_int(c);
}

static rt_val sre_fn_ascii_iscased(rt_val *a, int64_t n)
{
    if (n != 1) rt_fail_fmt("TypeError", "ascii_iscased() takes exactly one argument (%lld given)", (long long)n);
    int32_t c = sre_c_int_arg(a[0]);
    return rt_val_bool((c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z'));
}

static rt_val sre_fn_unicode_tolower(rt_val *a, int64_t n)
{
    if (n != 1) rt_fail_fmt("TypeError", "unicode_tolower() takes exactly one argument (%lld given)", (long long)n);
    int32_t c = sre_c_int_arg(a[0]);
    if (c < 0 || c > 0x10FFFF) return rt_val_int(c);
    return rt_val_int((int64_t)sre_uni_tolower_cp((uint32_t)c));
}

static rt_val sre_fn_unicode_iscased(rt_val *a, int64_t n)
{
    if (n != 1) rt_fail_fmt("TypeError", "unicode_iscased() takes exactly one argument (%lld given)", (long long)n);
    int32_t c = sre_c_int_arg(a[0]);
    if (c < 0 || c > 0x10FFFF) return rt_val_bool(0);
    return rt_val_bool(sre_uni_iscased_cp((uint32_t)c));
}

static rt_val sre_fn_compile(rt_val *a, int64_t n)
{
    (void)n;
    rt_val pat_val = a[0];
    int64_t flags = tm_int_arg(a[1]);
    rt_val code_val = a[2];
    int64_t groups = tm_int_arg(a[3]);
    rt_val gi_val = a[4];
    rt_val ig_val = a[5];

    int is_bytes = -1;
    if (rt_val_is_none(pat_val)) {
        is_bytes = -1;
    } else if (rt_val_is_str(pat_val)) {
        is_bytes = 0;
    } else {
        const unsigned char *bp = NULL;
        int64_t blen = 0;
        if (by_buf(pat_val, &bp, &blen)) {
            is_bytes = 1;
            if (!rt_val_is_bytes(pat_val)) pat_val = by_new(RT_T_BYTES, bp, blen);
        } else {
            rt_fail("TypeError", "first argument must be string or compiled pattern");
        }
    }

    if (groups < 0 || groups > (int64_t)SRE_MAXGROUPS)
        rt_fail("ValueError", "invalid groups count");

    if (!rt_val_is_dict(gi_val))
        rt_fail_fmt("TypeError", "compile() argument 'groupindex' must be dict, not %s",
                    rt_val_is_none(gi_val) ? "None" : tag_name(gi_val));
    if (!rt_val_is_tuple(ig_val))
        rt_fail_fmt("TypeError", "compile() argument 'indexgroup' must be tuple, not %s",
                    rt_val_is_none(ig_val) ? "None" : tag_name(ig_val));

    /* Copy code sequence into GC-allocated uint32_t array */
    int64_t clen = 0;
    uint32_t *cbuf = NULL;
    if (rt_val_is_list(code_val)) {
        rt_list *cl = rt_val_list_ptr(code_val);
        clen = cl->len;
        cbuf = (uint32_t *)rt_alloc_atomic((size_t)(clen > 0 ? clen : 1) * sizeof(uint32_t));
        for (int64_t i = 0; i < clen; i++) {
            int64_t v = tm_int_arg(rt_list_item(cl, i));
            if (v < 0 || v > (int64_t)SRE_MAXREPEAT) rt_fail("OverflowError", "SRE code value out of range");
            cbuf[i] = (uint32_t)v;
        }
    } else if (rt_val_is_tuple(code_val)) {
        rt_tuple *ct = rt_val_tuple_ptr(code_val);
        clen = ct->len;
        cbuf = (uint32_t *)rt_alloc_atomic((size_t)(clen > 0 ? clen : 1) * sizeof(uint32_t));
        for (int64_t i = 0; i < clen; i++) {
            int64_t v = tm_int_arg(ct->items[i]);
            if (v < 0 || v > (int64_t)SRE_MAXREPEAT) rt_fail("OverflowError", "SRE code value out of range");
            cbuf[i] = (uint32_t)v;
        }
    } else {
        rt_list *tmp = rt_list_new();
        rt_iter it = rt_val_iter(code_val);
        rt_val item;
        while (rt_iter_next(&it, &item)) rt_list_append(tmp, item);
        clen = tmp->len;
        cbuf = (uint32_t *)rt_alloc_atomic((size_t)(clen > 0 ? clen : 1) * sizeof(uint32_t));
        for (int64_t i = 0; i < clen; i++) {
            int64_t v = tm_int_arg(rt_list_item(tmp, i));
            if (v < 0 || v > (int64_t)SRE_MAXREPEAT) rt_fail("OverflowError", "SRE code value out of range");
            cbuf[i] = (uint32_t)v;
        }
    }
    if (clen == 0) rt_fail("RuntimeError", "invalid SRE code");

    /* Make read-only mappingproxy copy of groupindex */
    rt_dict *gi_copy = rt_dict_new();
    rt_dict *src_gi = rt_val_dict_ptr(gi_val);
    for (int64_t i = 0; i < src_gi->nent; i++) {
        if (rt_val_is_dummy(src_gi->ent[i].key)) continue;
        rt_dict_set(gi_copy, src_gi->ent[i].key, src_gi->ent[i].value);
    }
    gi_copy->proxy = 1;

    rt_sre_pattern *pat = (rt_sre_pattern *)rt_obj_new(&sre_pattern_class, sizeof(rt_sre_pattern));
    pat->pattern = pat_val;
    pat->flags = flags;
    pat->groups = groups;
    pat->is_bytes = is_bytes;
    pat->groupindex = gi_copy;
    pat->indexgroup = rt_val_tuple_ptr(ig_val);
    pat->code = cbuf;
    pat->code_len = (size_t)clen;
    return rt_val_obj(&pat->hdr);
}

static rt_val sre_fn_template(rt_val *a, int64_t n)
{
    if (n != 2) rt_fail_fmt("TypeError", "template() takes exactly 2 arguments (%lld given)", (long long)n);
    if (!rt_val_is_obj(a[0]) || !rt_class_is_subclass(rt_val_obj_ptr(a[0])->cls, &sre_pattern_class))
        rt_fail("TypeError", "first argument must be a compiled pattern");
    rt_sre_template *t = (rt_sre_template *)rt_obj_new(&sre_template_class, sizeof(rt_sre_template));
    t->pat = (rt_sre_pattern *)rt_val_obj_ptr(a[0]);
    t->items = a[1];
    return rt_val_obj(&t->hdr);
}

/* ---------- function descriptors, signatures, classes, and module builder ---------- */

static const rt_sig sre_self_posonly_sig = { .nposonly = 1 };
static const rt_sig sre_two_posonly_sig = { .nposonly = 2 };
static const rt_sig sre_compile_sig = { .nposonly = 0 };

static const char *const sre_match_pnames[] = { "self", "string", "pos", "endpos" };
static rt_val sre_match_defaults[2];

static const char *const sre_split_pnames[] = { "self", "string", "maxsplit" };
static const char *const sre_sub_pnames[] = { "self", "repl", "string", "count" };
static rt_val sre_zero_default[1];

static const char *const sre_def_pnames[] = { "self", "default" };
static rt_val sre_none_default[1];

static const char *const sre_grp_pnames[] = { "self", "group" };
static const char *const sre_exp_pnames[] = { "self", "template" };
static const char *const sre_compile_pnames[] = { "pattern", "flags", "code", "groups", "groupindex", "indexgroup" };

/* Pattern methods */
static rt_func sref_p_match = { .fn = sre_p_match, .name = "match", .nparams = 4, .ndefaults = 2, .defaults = sre_match_defaults, .pnames = sre_match_pnames, .sig = &sre_self_posonly_sig };
static rt_func sref_p_prefixmatch = { .fn = sre_p_match, .name = "prefixmatch", .nparams = 4, .ndefaults = 2, .defaults = sre_match_defaults, .pnames = sre_match_pnames, .sig = &sre_self_posonly_sig };
static rt_func sref_p_search = { .fn = sre_p_search, .name = "search", .nparams = 4, .ndefaults = 2, .defaults = sre_match_defaults, .pnames = sre_match_pnames, .sig = &sre_self_posonly_sig };
static rt_func sref_p_fullmatch = { .fn = sre_p_fullmatch, .name = "fullmatch", .nparams = 4, .ndefaults = 2, .defaults = sre_match_defaults, .pnames = sre_match_pnames, .sig = &sre_self_posonly_sig };
static rt_func sref_p_findall = { .fn = sre_p_findall, .name = "findall", .nparams = 4, .ndefaults = 2, .defaults = sre_match_defaults, .pnames = sre_match_pnames, .sig = &sre_self_posonly_sig };
static rt_func sref_p_finditer = { .fn = sre_p_finditer, .name = "finditer", .nparams = 4, .ndefaults = 2, .defaults = sre_match_defaults, .pnames = sre_match_pnames, .sig = &sre_self_posonly_sig };
static rt_func sref_p_scanner = { .fn = sre_p_scanner, .name = "scanner", .nparams = 4, .ndefaults = 2, .defaults = sre_match_defaults, .pnames = sre_match_pnames, .sig = &sre_self_posonly_sig };
static rt_func sref_p_split = { .fn = sre_p_split, .name = "split", .nparams = 3, .ndefaults = 1, .defaults = sre_zero_default, .pnames = sre_split_pnames, .sig = &sre_self_posonly_sig };
static rt_func sref_p_sub = { .fn = sre_p_sub, .name = "sub", .nparams = 4, .ndefaults = 1, .defaults = sre_zero_default, .pnames = sre_sub_pnames, .sig = &sre_self_posonly_sig };
static rt_func sref_p_subn = { .fn = sre_p_subn, .name = "subn", .nparams = 4, .ndefaults = 1, .defaults = sre_zero_default, .pnames = sre_sub_pnames, .sig = &sre_self_posonly_sig };
SYS_FUNC(sref_p_repr, sre_p_repr, "Pattern.__repr__");
SYS_FUNC(sref_p_eq, sre_p_eq, "Pattern.__eq__");
SYS_FUNC(sref_p_ne, sre_p_ne, "Pattern.__ne__");
SYS_FUNC(sref_p_hash, sre_p_hash, "Pattern.__hash__");
SYS_FUNC(sref_p_pattern, sre_p_pattern, "Pattern.pattern");
SYS_FUNC(sref_p_flags, sre_p_flags, "Pattern.flags");
SYS_FUNC(sref_p_groups, sre_p_groups, "Pattern.groups");
SYS_FUNC(sref_p_groupindex, sre_p_groupindex, "Pattern.groupindex");

static rt_slot sre_pattern_slots[] = {
    IOS("match", sref_p_match),
    IOS("prefixmatch", sref_p_prefixmatch),
    IOS("search", sref_p_search),
    IOS("fullmatch", sref_p_fullmatch),
    IOS("split", sref_p_split),
    IOS("findall", sref_p_findall),
    IOS("finditer", sref_p_finditer),
    IOS("sub", sref_p_sub),
    IOS("subn", sref_p_subn),
    IOS("scanner", sref_p_scanner),
    IOS("__repr__", sref_p_repr),
    IOS("__eq__", sref_p_eq),
    IOS("__ne__", sref_p_ne),
    IOS("__hash__", sref_p_hash),
};

static rt_class sre_pattern_class = {
    .name = "Pattern",
    .slots = sre_pattern_slots,
    .nslots = (int32_t)(sizeof sre_pattern_slots / sizeof sre_pattern_slots[0]),
    .size = sizeof(rt_sre_pattern),
};

/* Match methods */
SYS_FUNC(sref_m_group, sre_m_group, "Match.group");
SYS_FUNC(sref_m_getitem, sre_m_getitem, "Match.__getitem__");
SYS_FUNC(sref_m_bool, sre_m_bool, "Match.__bool__");
SYS_FUNC(sref_m_repr, sre_m_repr, "Match.__repr__");
static rt_func sref_m_groups = { .fn = sre_m_groups, .name = "groups", .nparams = 2, .ndefaults = 1, .defaults = sre_none_default, .pnames = sre_def_pnames, .sig = &sre_self_posonly_sig };
static rt_func sref_m_groupdict = { .fn = sre_m_groupdict, .name = "groupdict", .nparams = 2, .ndefaults = 1, .defaults = sre_none_default, .pnames = sre_def_pnames, .sig = &sre_self_posonly_sig };
static rt_func sref_m_start = { .fn = sre_m_start, .name = "start", .nparams = 2, .ndefaults = 1, .defaults = sre_zero_default, .pnames = sre_grp_pnames, .sig = &sre_two_posonly_sig };
static rt_func sref_m_end = { .fn = sre_m_end, .name = "end", .nparams = 2, .ndefaults = 1, .defaults = sre_zero_default, .pnames = sre_grp_pnames, .sig = &sre_two_posonly_sig };
static rt_func sref_m_span = { .fn = sre_m_span, .name = "span", .nparams = 2, .ndefaults = 1, .defaults = sre_zero_default, .pnames = sre_grp_pnames, .sig = &sre_two_posonly_sig };
static rt_func sref_m_expand = { .fn = sre_m_expand, .name = "expand", .nparams = 2, .ndefaults = 0, .pnames = sre_exp_pnames, .sig = &sre_self_posonly_sig };
SYS_FUNC(sref_m_pos, sre_m_pos, "Match.pos");
SYS_FUNC(sref_m_endpos, sre_m_endpos, "Match.endpos");
SYS_FUNC(sref_m_lastindex, sre_m_lastindex, "Match.lastindex");
SYS_FUNC(sref_m_lastgroup, sre_m_lastgroup, "Match.lastgroup");
SYS_FUNC(sref_m_re, sre_m_re, "Match.re");
SYS_FUNC(sref_m_string, sre_m_string, "Match.string");
SYS_FUNC(sref_m_regs, sre_m_regs, "Match.regs");

static rt_slot sre_match_slots[] = {
    IOS("group", sref_m_group),
    IOS("groups", sref_m_groups),
    IOS("groupdict", sref_m_groupdict),
    IOS("start", sref_m_start),
    IOS("end", sref_m_end),
    IOS("span", sref_m_span),
    IOS("expand", sref_m_expand),
    IOS("__getitem__", sref_m_getitem),
    IOS("__bool__", sref_m_bool),
    IOS("__repr__", sref_m_repr),
};

static rt_class sre_match_class = {
    .name = "Match",
    .slots = sre_match_slots,
    .nslots = (int32_t)(sizeof sre_match_slots / sizeof sre_match_slots[0]),
    .size = sizeof(rt_sre_match),
};

/* Scanner */
SYS_FUNC(sref_sc_match, sre_sc_match, "SRE_Scanner.match");
SYS_FUNC(sref_sc_search, sre_sc_search, "SRE_Scanner.search");
SYS_FUNC(sref_sc_pattern, sre_sc_pattern, "SRE_Scanner.pattern");

static rt_slot sre_scanner_slots[] = {
    IOS("match", sref_sc_match),
    IOS("prefixmatch", sref_sc_match),
    IOS("search", sref_sc_search),
};

static rt_class sre_scanner_class = {
    .name = "SRE_Scanner",
    .slots = sre_scanner_slots,
    .nslots = (int32_t)(sizeof sre_scanner_slots / sizeof sre_scanner_slots[0]),
    .size = sizeof(rt_sre_scanner),
};

/* finditer iterator */
SYS_FUNC(sref_fi_iter, sre_fi_iter, "callable_iterator.__iter__");
SYS_FUNC(sref_fi_next, sre_fi_next, "callable_iterator.__next__");

static rt_slot sre_finditer_slots[] = {
    IOS("__iter__", sref_fi_iter),
    IOS("__next__", sref_fi_next),
};

static rt_class sre_finditer_class = {
    .name = "callable_iterator",
    .slots = sre_finditer_slots,
    .nslots = (int32_t)(sizeof sre_finditer_slots / sizeof sre_finditer_slots[0]),
    .size = sizeof(rt_sre_finditer),
};

/* SRE_Template */
static rt_class sre_template_class = {
    .name = "SRE_Template",
    .size = sizeof(rt_sre_template),
};

/* Module functions */
static rt_func sref_compile = { .fn = sre_fn_compile, .name = "compile", .nparams = 6, .ndefaults = 0, .pnames = sre_compile_pnames, .sig = &sre_compile_sig };
SYS_FUNC(sref_template, sre_fn_template, "template");
SYS_FUNC(sref_getcodesize, sre_fn_getcodesize, "getcodesize");
SYS_FUNC(sref_ascii_tolower, sre_fn_ascii_tolower, "ascii_tolower");
SYS_FUNC(sref_ascii_iscased, sre_fn_ascii_iscased, "ascii_iscased");
SYS_FUNC(sref_unicode_tolower, sre_fn_unicode_tolower, "unicode_tolower");
SYS_FUNC(sref_unicode_iscased, sre_fn_unicode_iscased, "unicode_iscased");

static void sre_init_classes(void)
{
    if (sre_classes_ready) return;
    sre_classes_ready = 1;
    rt_cls_enable();

    sre_match_defaults[0] = rt_val_int(0);
    sre_match_defaults[1] = rt_val_int(INT64_MAX);
    rt_gc_add_root(sre_match_defaults, sizeof sre_match_defaults);
    sre_zero_default[0] = rt_val_int(0);
    sre_none_default[0] = rt_val_none();

    rt_class_init(&sre_pattern_class);
    rt_class_init(&sre_match_class);
    rt_class_init(&sre_scanner_class);
    rt_class_init(&sre_finditer_class);
    rt_class_init(&sre_template_class);

    io_set_prop(&sre_pattern_class, "pattern", &sref_p_pattern);
    io_set_prop(&sre_pattern_class, "flags", &sref_p_flags);
    io_set_prop(&sre_pattern_class, "groups", &sref_p_groups);
    io_set_prop(&sre_pattern_class, "groupindex", &sref_p_groupindex);

    io_set_prop(&sre_match_class, "pos", &sref_m_pos);
    io_set_prop(&sre_match_class, "endpos", &sref_m_endpos);
    io_set_prop(&sre_match_class, "lastindex", &sref_m_lastindex);
    io_set_prop(&sre_match_class, "lastgroup", &sref_m_lastgroup);
    io_set_prop(&sre_match_class, "re", &sref_m_re);
    io_set_prop(&sre_match_class, "string", &sref_m_string);
    io_set_prop(&sre_match_class, "regs", &sref_m_regs);

    io_set_prop(&sre_scanner_class, "pattern", &sref_sc_pattern);
}

static void nm_build__sre(rt_obj *m)
{
    sre_init_classes();
    nm_set(m, "CODESIZE", rt_val_int(SRE_CODESIZE));
    nm_set(m, "MAGIC", rt_val_int(SRE_MAGIC));
    nm_set(m, "MAXREPEAT", rt_val_int((rt_int)SRE_MAXREPEAT));
    nm_set(m, "MAXGROUPS", rt_val_int((rt_int)SRE_MAXGROUPS));
    nm_set(m, "copyright", sys_cstr(" SRE 2.2.2 Copyright (c) 1997-2002 by Secret Labs AB "));
    nm_set(m, "getcodesize", sys_func_val(&sref_getcodesize));
    nm_set(m, "compile", sys_func_val(&sref_compile));
    nm_set(m, "template", sys_func_val(&sref_template));
    nm_set(m, "ascii_tolower", sys_func_val(&sref_ascii_tolower));
    nm_set(m, "ascii_iscased", sys_func_val(&sref_ascii_iscased));
    nm_set(m, "unicode_tolower", sys_func_val(&sref_unicode_tolower));
    nm_set(m, "unicode_iscased", sys_func_val(&sref_unicode_iscased));
}

void rt_reg_mod__sre(void) { rt_native_register("_sre", nm_build__sre); }
