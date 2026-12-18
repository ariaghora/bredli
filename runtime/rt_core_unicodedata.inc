/* Native core `unicodedata` (C in CPython: Modules/unicodedata.c, CPython 3.15.3 / Unicode 17.0.0 + 3.2.0).
 * Included ONLY by rt_core_unicodedata.c (never rt_base.c or rt_unicode.c) so programs that do not import
 * unicodedata link zero bytes of unicodedata_tables.h. Plain ISO C11, no compiler extensions. */

typedef struct {
    rt_obj hdr;
    int is_320;
} rt_ucd_obj;

static rt_class ud_ucd_class;
static int ud_classes_ready = 0;
static int ud_roots_registered = 0;
static rt_val ud_ucd_320_val;

/* Hangul Jamo short names (Unicode Standard section 3.12 / Jamo.txt) */
static const char *const ud_hangul_L[19] = {
    "G", "GG", "N", "D", "DD", "R", "M", "B", "BB", "S",
    "SS", "", "J", "JJ", "C", "K", "T", "P", "H"
};
static const char *const ud_hangul_V[21] = {
    "A", "AE", "YA", "YAE", "EO", "E", "YEO", "YE", "O", "WA", "WAE",
    "OE", "YO", "U", "WEO", "WE", "WI", "YU", "EU", "YI", "I"
};
static const char *const ud_hangul_T[28] = {
    "", "G", "GG", "GS", "N", "NJ", "NH", "D", "L", "LG",
    "LM", "LB", "LS", "LT", "LP", "LH", "M", "B", "BS", "S",
    "SS", "NG", "J", "C", "K", "T", "P", "H"
};

static const ud_prop_rec *ud_get_prop(uint32_t cp, int is_320)
{
    uint16_t blk = is_320 ? ud_prop_idx1_320[cp >> UD_BLOCK_SHIFT]
                          : ud_prop_idx1_cur[cp >> UD_BLOCK_SHIFT];
    return &ud_prop_recs[ud_prop_idx2[((size_t)blk << UD_BLOCK_SHIFT) + (cp & UD_BLOCK_MASK)]];
}

static uint32_t ud_fnv1a(const char *s, size_t n)
{
    uint32_t h = 2166136261u;
    for (size_t i = 0; i < n; i++) {
        h ^= (unsigned char)s[i];
        h *= 16777619u;
    }
    return h;
}

/* ---------- Argument extraction helpers (CPython 3.15.3 error texts) ---------- */

static uint32_t ud_arg_char1(const char *qual, const char *short_name, rt_val *a, int64_t n)
{
    if (n != 1)
        rt_fail_fmt("TypeError", "%s() takes exactly one argument (%lld given)", qual, (long long)n);
    if (a[0].tag != RT_T_STR)
        rt_fail_fmt("TypeError", "%s() argument must be a unicode character, not %s", short_name, tag_name(a[0]));
    int64_t slen = rt_str_len(*a[0].v.s);
    if (slen != 1)
        rt_fail_fmt("TypeError", "%s(): argument must be a unicode character, not a string of length %lld",
            short_name, (long long)slen);
    int k;
    return u8_decode((const unsigned char *)a[0].v.s->p, &k);
}

static uint32_t ud_arg_char_opt(const char *short_name, rt_val *a, int64_t n)
{
    if (n < 1)
        rt_fail_fmt("TypeError", "%s expected at least 1 argument, got 0", short_name);
    if (n > 2)
        rt_fail_fmt("TypeError", "%s expected at most 2 arguments, got %lld", short_name, (long long)n);
    if (a[0].tag != RT_T_STR)
        rt_fail_fmt("TypeError", "%s() argument 1 must be a unicode character, not %s", short_name, tag_name(a[0]));
    int64_t slen = rt_str_len(*a[0].v.s);
    if (slen != 1)
        rt_fail_fmt("TypeError", "%s(): argument 1 must be a unicode character, not a string of length %lld",
            short_name, (long long)slen);
    int k;
    return u8_decode((const unsigned char *)a[0].v.s->p, &k);
}

/* ---------- Name encoding/decoding & lookup ---------- */

static size_t ud_decode_name(uint32_t idx, char *out, size_t cap)
{
    uint32_t pos = ud_name_blk_off[idx >> UD_NAME_BLK_SHIFT];
    uint32_t skip = idx & UD_NAME_BLK_MASK;
    while (skip > 0) {
        char c = ud_name_chunks[pos >> UD_CHUNK_SHIFT][pos & UD_CHUNK_MASK];
        pos++;
        if (c == ' ') skip--;
    }
    size_t olen = 0;
    for (;;) {
        unsigned char c0 = (unsigned char)ud_name_chunks[pos >> UD_CHUNK_SHIFT][pos & UD_CHUNK_MASK];
        pos++;
        if (c0 == ' ') break;
        int d0 = ud_tok_dec[c0];
        uint32_t wid;
        if (d0 < UD_TOK_N1) {
            wid = (uint32_t)d0;
        } else if (d0 < UD_TOK_N1 + UD_TOK_N2_LEADS) {
            unsigned char c1 = (unsigned char)ud_name_chunks[pos >> UD_CHUNK_SHIFT][pos & UD_CHUNK_MASK];
            pos++;
            wid = (uint32_t)UD_TOK_N1 + (uint32_t)(d0 - UD_TOK_N1) * 90u + (uint32_t)ud_tok_dec[c1];
        } else {
            unsigned char c1 = (unsigned char)ud_name_chunks[pos >> UD_CHUNK_SHIFT][pos & UD_CHUNK_MASK];
            pos++;
            unsigned char c2 = (unsigned char)ud_name_chunks[pos >> UD_CHUNK_SHIFT][pos & UD_CHUNK_MASK];
            pos++;
            wid = (uint32_t)(UD_TOK_N1 + UD_TOK_N2_CAP)
                + (uint32_t)(d0 - UD_TOK_N1 - UD_TOK_N2_LEADS) * 8100u
                + (uint32_t)ud_tok_dec[c1] * 90u + (uint32_t)ud_tok_dec[c2];
        }
        if (olen > 0 && olen + 1 < cap) out[olen++] = ' ';
        uint32_t wpos = ud_word_off[wid];
        for (;;) {
            char wc = ud_word_chunks[wpos >> UD_CHUNK_SHIFT][wpos & UD_CHUNK_MASK];
            if (wc == ' ') break;
            if (olen + 1 < cap) out[olen++] = wc;
            wpos++;
        }
    }
    if (cap > 0) out[olen < cap ? olen : cap - 1] = '\0';
    return olen;
}

static int ud_find_name_for_cp(uint32_t cp, int is_320, char *buf, size_t cap, size_t *out_len)
{
    if (is_320 && ud_get_prop(cp, 1)->cat == UD_CAT_CN) return 0;
    if (cp >= 0xAC00u && cp <= 0xD7A3u) {
        uint32_t sidx = cp - 0xAC00u;
        uint32_t li = sidx / 588u;
        uint32_t vi = (sidx % 588u) / 28u;
        uint32_t ti = sidx % 28u;
        int len = snprintf(buf, cap, "HANGUL SYLLABLE %s%s%s", ud_hangul_L[li], ud_hangul_V[vi], ud_hangul_T[ti]);
        if (len < 0) return 0;
        *out_len = (size_t)len;
        return 1;
    }
    for (size_t i = 0; i < UD_ALGO_RANGE_N; i++) {
        if (cp >= ud_algo_ranges[i].lo && cp <= ud_algo_ranges[i].hi) {
            int len = snprintf(buf, cap, "%s%04X", ud_algo_prefixes[ud_algo_ranges[i].pfx], (unsigned)cp);
            if (len < 0) return 0;
            *out_len = (size_t)len;
            return 1;
        }
    }
    size_t lo = 0, hi = UD_NAME_N;
    while (lo < hi) {
        size_t mid = lo + (hi - lo) / 2;
        if (ud_name_cp[mid] < cp) lo = mid + 1;
        else hi = mid;
    }
    if (lo < UD_NAME_N && ud_name_cp[lo] == cp) {
        *out_len = ud_decode_name((uint32_t)lo, buf, cap);
        return 1;
    }
    return 0;
}

static int ud_is_hangul_vowel_char(char c)
{
    return c == 'A' || c == 'E' || c == 'I' || c == 'O' || c == 'U' || c == 'W' || c == 'Y';
}

static int ud_parse_hangul_syllable(const char *s, size_t n, uint32_t *out_cp)
{
    if (n == 0 || n > 12) return 0;
    size_t i = 0;
    while (i < n && !ud_is_hangul_vowel_char(s[i])) i++;
    size_t l_len = i;
    size_t v_start = i;
    while (i < n && ud_is_hangul_vowel_char(s[i])) i++;
    size_t v_len = i - v_start;
    size_t t_start = i;
    size_t t_len = n - t_start;
    if (v_len == 0) return 0;
    int li = -1, vi = -1, ti = -1;
    for (int k = 0; k < 19; k++) {
        if (strlen(ud_hangul_L[k]) == l_len && (l_len == 0 || memcmp(s, ud_hangul_L[k], l_len) == 0)) {
            li = k;
            break;
        }
    }
    if (li < 0) return 0;
    for (int k = 0; k < 21; k++) {
        if (strlen(ud_hangul_V[k]) == v_len && memcmp(s + v_start, ud_hangul_V[k], v_len) == 0) {
            vi = k;
            break;
        }
    }
    if (vi < 0) return 0;
    for (int k = 0; k < 28; k++) {
        if (strlen(ud_hangul_T[k]) == t_len && (t_len == 0 || memcmp(s + t_start, ud_hangul_T[k], t_len) == 0)) {
            ti = k;
            break;
        }
    }
    if (ti < 0) return 0;
    *out_cp = 0xAC00u + (uint32_t)((li * 21 + vi) * 28 + ti);
    return 1;
}

static int ud_parse_hex_cp(const char *s, size_t n, uint32_t *out_cp)
{
    if (n < 4 || n > 6) return 0;
    uint32_t cp = 0;
    for (size_t i = 0; i < n; i++) {
        char c = s[i];
        uint32_t d;
        if (c >= '0' && c <= '9') d = (uint32_t)(c - '0');
        else if (c >= 'A' && c <= 'F') d = (uint32_t)(c - 'A' + 10);
        else return 0;
        cp = (cp << 4) | d;
    }
    if (cp > 0x10FFFFu) return 0;
    /* Reject leading zeros such as 04E00 */
    char chk[16];
    int clen = snprintf(chk, sizeof chk, "%04X", (unsigned)cp);
    if (clen < 0 || (size_t)clen != n || memcmp(chk, s, n) != 0) return 0;
    *out_cp = cp;
    return 1;
}

static rt_val ud_impl_lookup(const char *qual, int is_320, rt_val *a, int64_t n)
{
    if (n != 1)
        rt_fail_fmt("TypeError", "%s() takes exactly one argument (%lld given)", qual, (long long)n);
    const char *src = NULL;
    int64_t slen = 0;
    if (a[0].tag == RT_T_STR) {
        src = a[0].v.s->p;
        slen = a[0].v.s->len;
    } else if (a[0].tag == RT_T_BYTES) {
        src = (const char *)a[0].v.by->p;
        slen = a[0].v.by->len;
    } else if (a[0].tag == RT_T_MEMVIEW) {
        if (!a[0].v.by->ro)
            rt_fail("TypeError", "lookup() argument must be read-only bytes-like object, not memoryview");
        if (by_strided(a[0]))
            rt_fail("BufferError", "memoryview: underlying buffer is not C-contiguous");
        src = (const char *)a[0].v.by->p;
        slen = a[0].v.by->len;
    } else if (a[0].tag == RT_T_BYTEARRAY) {
        rt_fail("TypeError", "lookup() argument must be read-only bytes-like object, not bytearray");
    } else {
        rt_fail_fmt("TypeError", "a bytes-like object is required, not '%s'", tag_name(a[0]));
    }

    char up[160];
    int ascii_ok = (slen > 0 && slen < (int64_t)sizeof up);
    if (ascii_ok) {
        for (int64_t i = 0; i < slen; i++) {
            unsigned char c = (unsigned char)src[i];
            if (c == 0 || c >= 0x80u) { ascii_ok = 0; break; }
            if (c >= 'a' && c <= 'z') c = (unsigned char)(c - ('a' - 'A'));
            up[i] = (char)c;
        }
        if (ascii_ok) up[slen] = '\0';
    }

    if (ascii_ok) {
        size_t ulen = (size_t)slen;
        /* 1. Hangul algorithmic syllables */
        if (ulen > 16 && memcmp(up, "HANGUL SYLLABLE ", 16) == 0) {
            uint32_t cp;
            if (ud_parse_hangul_syllable(up + 16, ulen - 16, &cp))
                return rt_val_str(rt_chr((rt_int)cp));
        }
        /* 2. Hex algorithmic ranges */
        for (size_t pi = 0; pi < UD_ALGO_PREFIX_N; pi++) {
            size_t plen = strlen(ud_algo_prefixes[pi]);
            if (ulen > plen && memcmp(up, ud_algo_prefixes[pi], plen) == 0) {
                uint32_t cp;
                if (ud_parse_hex_cp(up + plen, ulen - plen, &cp)) {
                    for (size_t ri = 0; ri < UD_ALGO_RANGE_N; ri++) {
                        if (ud_algo_ranges[ri].pfx == pi && cp >= ud_algo_ranges[ri].lo && cp <= ud_algo_ranges[ri].hi)
                            return rt_val_str(rt_chr((rt_int)cp));
                    }
                }
                break;
            }
        }
        /* 3. O(1) hash-bucket lookup in official names (CPython checks main table for both 17.0 and 3.2.0) */
        uint32_t b = ud_fnv1a(up, ulen) & UD_HASH_MASK;
        char decbuf[160];
        for (uint32_t i = ud_hstart[b]; i < ud_hstart[b + 1]; i++) {
            uint16_t idx = ud_horder[i];
            size_t dlen = ud_decode_name(idx, decbuf, sizeof decbuf);
            if (dlen == ulen && memcmp(decbuf, up, dlen) == 0)
                return rt_val_str(rt_chr((rt_int)ud_name_cp[idx]));
        }
        /* 4. NameAliases & NamedSequences (only for current version, not ucd_3_2_0) */
        if (!is_320) {
            size_t lo = 0, hi = UD_ALIAS_N;
            while (lo < hi) {
                size_t mid = lo + (hi - lo) / 2;
                int cmp = strcmp(ud_aliases[mid].name, up);
                if (cmp < 0) lo = mid + 1;
                else if (cmp > 0) hi = mid;
                else return rt_val_str(rt_chr((rt_int)ud_aliases[mid].cp));
            }
            lo = 0; hi = UD_SEQ_N;
            while (lo < hi) {
                size_t mid = lo + (hi - lo) / 2;
                int cmp = strcmp(ud_named_seqs[mid].name, up);
                if (cmp < 0) lo = mid + 1;
                else if (cmp > 0) hi = mid;
                else {
                    char out[16];
                    size_t olen = 0;
                    for (uint8_t k = 0; k < ud_named_seqs[mid].len; k++)
                        olen += u8_encode(ud_named_seqs[mid].cps[k], out + olen);
                    return rt_val_str(make_str(out, olen));
                }
            }
        }
    }

    /* KeyError stops at first NUL byte just like CPython */
    size_t err_len = (size_t)slen;
    const char *nul = src && slen > 0 ? (const char *)memchr(src, 0, (size_t)slen) : NULL;
    if (nul) err_len = (size_t)(nul - src);
    if (err_len > 900) err_len = 900;
    rt_fail_fmt("KeyError", "undefined character name '%.*s'", (int)err_len, src ? src : "");
}

/* ---------- Decomposition & Normalization (UAX #15) ---------- */

static int ud_find_decomp(uint32_t cp, uint32_t *out_off, uint32_t *out_len, uint32_t *out_pfx)
{
    size_t lo = 0, hi = UD_DECOMP_N;
    while (lo < hi) {
        size_t mid = lo + (hi - lo) / 2;
        if (ud_decomp_cp[mid] < cp) lo = mid + 1;
        else hi = mid;
    }
    if (lo < UD_DECOMP_N && ud_decomp_cp[lo] == cp) {
        uint32_t m = ud_decomp_meta[lo];
        *out_off = m >> 10;
        *out_len = (m >> 5) & 31u;
        *out_pfx = m & 31u;
        return 1;
    }
    return 0;
}

static uint32_t ud_compose_pair(uint32_t a, uint32_t b)
{
    size_t lo = 0, hi = UD_COMP_N;
    while (lo < hi) {
        size_t mid = lo + (hi - lo) / 2;
        if (ud_comp_tab[mid].a < a || (ud_comp_tab[mid].a == a && ud_comp_tab[mid].b < b))
            lo = mid + 1;
        else
            hi = mid;
    }
    if (lo < UD_COMP_N && ud_comp_tab[lo].a == a && ud_comp_tab[lo].b == b)
        return ud_comp_tab[lo].cp;
    return 0;
}

typedef struct {
    uint32_t *p;
    int64_t len;
    int64_t cap;
} ud_cpbuf;

static void ud_cpbuf_push(ud_cpbuf *b, uint32_t cp)
{
    if (b->len == b->cap) {
        int64_t ncap = b->cap ? b->cap * 2 : 64;
        uint32_t *np = (uint32_t *)rt_alloc_atomic((size_t)ncap * sizeof(uint32_t));
        if (b->len > 0) memcpy(np, b->p, (size_t)b->len * sizeof(uint32_t));
        b->p = np;
        b->cap = ncap;
    }
    b->p[b->len++] = cp;
}

static void ud_decompose_cp(uint32_t cp, int compat, int is_320, ud_cpbuf *out)
{
    if (cp >= 0xAC00u && cp <= 0xD7A3u) {
        uint32_t sidx = cp - 0xAC00u;
        uint32_t l = 0x1100u + sidx / 588u;
        uint32_t v = 0x1161u + (sidx % 588u) / 28u;
        uint32_t t = sidx % 28u;
        ud_cpbuf_push(out, l);
        ud_cpbuf_push(out, v);
        if (t > 0) ud_cpbuf_push(out, 0x11A7u + t);
        return;
    }
    if (is_320) {
        if (ud_get_prop(cp, 1)->cat == UD_CAT_CN) {
            ud_cpbuf_push(out, cp);
            return;
        }
        for (size_t i = 0; i < UD_NORM_CORR_320_N; i++) {
            if (ud_norm_corr_320[i].cp == cp) {
                ud_cpbuf_push(out, ud_norm_corr_320[i].target);
                return;
            }
        }
    }
    uint32_t off, dlen, pfx;
    if (ud_find_decomp(cp, &off, &dlen, &pfx) && (compat || pfx == 0)) {
        for (uint32_t k = 0; k < dlen; k++)
            ud_decompose_cp(ud_decomp_pool[off + k], compat, is_320, out);
        return;
    }
    ud_cpbuf_push(out, cp);
}

static int ud_parse_norm_form(rt_str form)
{
    if (form.len == 3 && memcmp(form.p, "NFC", 3) == 0) return 0;
    if (form.len == 3 && memcmp(form.p, "NFD", 3) == 0) return 1;
    if (form.len == 4 && memcmp(form.p, "NFKC", 4) == 0) return 2;
    if (form.len == 4 && memcmp(form.p, "NFKD", 4) == 0) return 3;
    rt_fail("ValueError", "invalid normalization form");
}

static int ud_is_all_ascii(rt_str s)
{
    for (int64_t i = 0; i < s.len; i++) {
        if ((unsigned char)s.p[i] >= 0x80u) return 0;
    }
    return 1;
}

static void ud_normalize_buf(rt_str s, int mode, int is_320, ud_cpbuf *out)
{
    int compat = (mode == 2 || mode == 3);
    int compose = (mode == 0 || mode == 2);

    /* 1. Recursive decomposition */
    for (int64_t i = 0; i < s.len; ) {
        int k;
        uint32_t cp = u8_decode((const unsigned char *)s.p + i, &k);
        i += k;
        ud_decompose_cp(cp, compat, is_320, out);
    }

    /* 2. Canonical combining class ordering (stable insertion sort per non-zero CCC run) */
    uint32_t *buf = out->p;
    int64_t len = out->len;
    int64_t pos = 0;
    while (pos < len) {
        if (ud_get_prop(buf[pos], is_320)->combining == 0) {
            pos++;
            continue;
        }
        int64_t start = pos;
        while (pos < len && ud_get_prop(buf[pos], is_320)->combining > 0) pos++;
        for (int64_t i = start + 1; i < pos; i++) {
            uint32_t key = buf[i];
            uint8_t kcc = ud_get_prop(key, is_320)->combining;
            int64_t j = i - 1;
            while (j >= start && ud_get_prop(buf[j], is_320)->combining > kcc) {
                buf[j + 1] = buf[j];
                j--;
            }
            buf[j + 1] = key;
        }
    }

    /* 3. Canonical composition (NFC / NFKC) */
    if (compose && len > 1) {
        int64_t starter_idx = -1;
        uint8_t last_cc = 0;
        int64_t out_len = 0;
        for (int64_t i = 0; i < len; i++) {
            uint32_t ch = buf[i];
            uint8_t cc = ud_get_prop(ch, is_320)->combining;
            if (starter_idx >= 0 && (last_cc < cc || last_cc == 0)) {
                uint32_t st = buf[starter_idx];
                uint32_t comp = 0;
                if (st >= 0x1100u && st <= 0x1112u && ch >= 0x1161u && ch <= 0x1175u) {
                    comp = 0xAC00u + ((st - 0x1100u) * 21u + (ch - 0x1161u)) * 28u;
                } else if (st >= 0xAC00u && st <= 0xD7A3u && ((st - 0xAC00u) % 28u) == 0 &&
                           ch >= 0x11A8u && ch <= 0x11C2u) {
                    comp = st + (ch - 0x11A7u);
                } else {
                    comp = ud_compose_pair(st, ch);
                }
                if (comp != 0) {
                    buf[starter_idx] = comp;
                    continue;
                }
            }
            if (cc == 0) {
                starter_idx = out_len;
                last_cc = 0;
            } else {
                last_cc = cc;
            }
            buf[out_len++] = ch;
        }
        out->len = out_len;
    }
}

static rt_val ud_impl_normalize(const char *short_name, int is_320, rt_val *a, int64_t n)
{
    if (n != 2)
        rt_fail_fmt("TypeError", "%s expected 2 arguments, got %lld", short_name, (long long)n);
    if (a[0].tag != RT_T_STR)
        rt_fail_fmt("TypeError", "%s() argument 1 must be str, not %s", short_name, tag_name(a[0]));
    if (a[1].tag != RT_T_STR)
        rt_fail_fmt("TypeError", "%s() argument 2 must be str, not %s", short_name, tag_name(a[1]));
    int mode = ud_parse_norm_form(*a[0].v.s);
    rt_str s = *a[1].v.s;
    if (s.len == 0 || ud_is_all_ascii(s)) return a[1];

    uint32_t stack_buf[128];
    ud_cpbuf out = { stack_buf, 0, 128 };
    ud_normalize_buf(s, mode, is_320, &out);

    char *res = (char *)rt_alloc_atomic((size_t)out.len * 4u + 1u);
    size_t rlen = 0;
    for (int64_t i = 0; i < out.len; i++)
        rlen += u8_encode(out.p[i], res + rlen);
    res[rlen] = '\0';
    return rt_val_str((rt_str){ res, (int64_t)rlen });
}

static rt_val ud_impl_is_normalized(const char *short_name, int is_320, rt_val *a, int64_t n)
{
    if (n != 2)
        rt_fail_fmt("TypeError", "%s expected 2 arguments, got %lld", short_name, (long long)n);
    if (a[0].tag != RT_T_STR)
        rt_fail_fmt("TypeError", "%s() argument 1 must be str, not %s", short_name, tag_name(a[0]));
    if (a[1].tag != RT_T_STR)
        rt_fail_fmt("TypeError", "%s() argument 2 must be str, not %s", short_name, tag_name(a[1]));
    int mode = ud_parse_norm_form(*a[0].v.s);
    rt_str s = *a[1].v.s;
    if (s.len == 0 || ud_is_all_ascii(s)) return rt_val_bool(true);

    uint32_t stack_buf[128];
    ud_cpbuf out = { stack_buf, 0, 128 };
    ud_normalize_buf(s, mode, is_320, &out);

    int64_t idx = 0;
    for (int64_t i = 0; i < s.len; ) {
        int k;
        uint32_t cp = u8_decode((const unsigned char *)s.p + i, &k);
        i += k;
        if (idx >= out.len || out.p[idx] != cp) return rt_val_bool(false);
        idx++;
    }
    return rt_val_bool(idx == out.len);
}

/* ---------- Shared property implementations ---------- */

static rt_val ud_impl_category(const char *qual, int is_320, rt_val *a, int64_t n)
{
    uint32_t cp = ud_arg_char1(qual, "category", a, n);
    return sys_cstr(ud_cat_names[ud_get_prop(cp, is_320)->cat]);
}

static rt_val ud_impl_bidirectional(const char *qual, int is_320, rt_val *a, int64_t n)
{
    uint32_t cp = ud_arg_char1(qual, "bidirectional", a, n);
    return sys_cstr(ud_bidi_names[ud_get_prop(cp, is_320)->bidi]);
}

static rt_val ud_impl_combining(const char *qual, int is_320, rt_val *a, int64_t n)
{
    uint32_t cp = ud_arg_char1(qual, "combining", a, n);
    return rt_val_int((rt_int)ud_get_prop(cp, is_320)->combining);
}

static rt_val ud_impl_east_asian_width(const char *qual, int is_320, rt_val *a, int64_t n)
{
    uint32_t cp = ud_arg_char1(qual, "east_asian_width", a, n);
    return sys_cstr(ud_eaw_names[ud_get_prop(cp, is_320)->eaw]);
}

static rt_val ud_impl_mirrored(const char *qual, int is_320, rt_val *a, int64_t n)
{
    uint32_t cp = ud_arg_char1(qual, "mirrored", a, n);
    return rt_val_int((rt_int)ud_get_prop(cp, is_320)->mirrored);
}

static rt_val ud_impl_decomposition(const char *qual, int is_320, rt_val *a, int64_t n)
{
    uint32_t cp = ud_arg_char1(qual, "decomposition", a, n);
    if (is_320 && ud_get_prop(cp, 1)->cat == UD_CAT_CN)
        return sys_cstr("");
    uint32_t off, dlen, pfx;
    if (!ud_find_decomp(cp, &off, &dlen, &pfx))
        return sys_cstr("");
    char buf[256];
    size_t pos = 0;
    if (pfx > 0) {
        int w = snprintf(buf, sizeof buf, "%s ", ud_decomp_prefixes[pfx]);
        if (w > 0) pos = (size_t)w;
    }
    for (uint32_t k = 0; k < dlen; k++) {
        int w = snprintf(buf + pos, sizeof buf - pos, "%s%04X", k > 0 ? " " : "", (unsigned)ud_decomp_pool[off + k]);
        if (w > 0) pos += (size_t)w;
    }
    return rt_val_str(make_str(buf, pos));
}

static rt_val ud_impl_name(int is_320, rt_val *a, int64_t n)
{
    uint32_t cp = ud_arg_char_opt("name", a, n);
    char buf[160];
    size_t len = 0;
    if (ud_find_name_for_cp(cp, is_320, buf, sizeof buf, &len))
        return rt_val_str(make_str(buf, len));
    if (n == 2) return a[1];
    rt_fail("ValueError", "no such name");
}

static rt_val ud_impl_decimal(int is_320, rt_val *a, int64_t n)
{
    uint32_t cp = ud_arg_char_opt("decimal", a, n);
    int8_t d = ud_get_prop(cp, is_320)->decimal;
    if (d >= 0) return rt_val_int((rt_int)d);
    if (n == 2) return a[1];
    rt_fail("ValueError", "not a decimal");
}

static rt_val ud_impl_digit(int is_320, rt_val *a, int64_t n)
{
    uint32_t cp = ud_arg_char_opt("digit", a, n);
    int8_t d = ud_get_prop(cp, is_320)->digit;
    if (d >= 0) return rt_val_int((rt_int)d);
    if (n == 2) return a[1];
    rt_fail("ValueError", "not a digit");
}

static rt_val ud_impl_numeric(int is_320, rt_val *a, int64_t n)
{
    uint32_t cp = ud_arg_char_opt("numeric", a, n);
    uint8_t ni = ud_get_prop(cp, is_320)->num_idx;
    if (ni > 0) return rt_val_float(ud_numeric_vals[ni - 1u]);
    if (n == 2) return a[1];
    rt_fail("ValueError", "not a numeric character");
}

/* ---------- Module-level wrappers ---------- */

static rt_val ud_mod_lookup(rt_val *a, int64_t n) { return ud_impl_lookup("unicodedata.lookup", 0, a, n); }
static rt_val ud_mod_name(rt_val *a, int64_t n) { return ud_impl_name(0, a, n); }
static rt_val ud_mod_decimal(rt_val *a, int64_t n) { return ud_impl_decimal(0, a, n); }
static rt_val ud_mod_digit(rt_val *a, int64_t n) { return ud_impl_digit(0, a, n); }
static rt_val ud_mod_numeric(rt_val *a, int64_t n) { return ud_impl_numeric(0, a, n); }
static rt_val ud_mod_category(rt_val *a, int64_t n) { return ud_impl_category("unicodedata.category", 0, a, n); }
static rt_val ud_mod_bidirectional(rt_val *a, int64_t n) { return ud_impl_bidirectional("unicodedata.bidirectional", 0, a, n); }
static rt_val ud_mod_combining(rt_val *a, int64_t n) { return ud_impl_combining("unicodedata.combining", 0, a, n); }
static rt_val ud_mod_east_asian_width(rt_val *a, int64_t n) { return ud_impl_east_asian_width("unicodedata.east_asian_width", 0, a, n); }
static rt_val ud_mod_mirrored(rt_val *a, int64_t n) { return ud_impl_mirrored("unicodedata.mirrored", 0, a, n); }
static rt_val ud_mod_decomposition(rt_val *a, int64_t n) { return ud_impl_decomposition("unicodedata.decomposition", 0, a, n); }
static rt_val ud_mod_normalize(rt_val *a, int64_t n) { return ud_impl_normalize("normalize", 0, a, n); }
static rt_val ud_mod_is_normalized(rt_val *a, int64_t n) { return ud_impl_is_normalized("is_normalized", 0, a, n); }

/* ---------- UCD class & method wrappers ---------- */

static rt_ucd_obj *ud_ucd_self(rt_val *a, int64_t n, const char *meth)
{
    if (n < 1 || a[0].tag != RT_T_OBJ || !rt_class_is_subclass(a[0].v.o->cls, &ud_ucd_class))
        rt_fail_fmt("TypeError", "descriptor '%s' requires a 'unicodedata.UCD' object", meth);
    return (rt_ucd_obj *)a[0].v.o;
}

static rt_val ud_ucd_construct(rt_val *a, int64_t n)
{
    (void)a;
    (void)n;
    rt_fail("TypeError", "cannot create 'unicodedata.UCD' instances");
}

static rt_val ud_ucd_repr(rt_val *a, int64_t n)
{
    rt_ucd_obj *u = ud_ucd_self(a, n, "__repr__");
    char buf[96];
    int len = snprintf(buf, sizeof buf, "<unicodedata.UCD object at %p>", (void *)u);
    if (len < 0) len = 0;
    return rt_val_str(make_str(buf, (size_t)len));
}

static rt_val ud_meth_lookup(rt_val *a, int64_t n) { rt_ucd_obj *u = ud_ucd_self(a, n, "lookup"); return ud_impl_lookup("UCD.lookup", u->is_320, a + 1, n - 1); }
static rt_val ud_meth_name(rt_val *a, int64_t n) { rt_ucd_obj *u = ud_ucd_self(a, n, "name"); return ud_impl_name(u->is_320, a + 1, n - 1); }
static rt_val ud_meth_decimal(rt_val *a, int64_t n) { rt_ucd_obj *u = ud_ucd_self(a, n, "decimal"); return ud_impl_decimal(u->is_320, a + 1, n - 1); }
static rt_val ud_meth_digit(rt_val *a, int64_t n) { rt_ucd_obj *u = ud_ucd_self(a, n, "digit"); return ud_impl_digit(u->is_320, a + 1, n - 1); }
static rt_val ud_meth_numeric(rt_val *a, int64_t n) { rt_ucd_obj *u = ud_ucd_self(a, n, "numeric"); return ud_impl_numeric(u->is_320, a + 1, n - 1); }
static rt_val ud_meth_category(rt_val *a, int64_t n) { rt_ucd_obj *u = ud_ucd_self(a, n, "category"); return ud_impl_category("UCD.category", u->is_320, a + 1, n - 1); }
static rt_val ud_meth_bidirectional(rt_val *a, int64_t n) { rt_ucd_obj *u = ud_ucd_self(a, n, "bidirectional"); return ud_impl_bidirectional("UCD.bidirectional", u->is_320, a + 1, n - 1); }
static rt_val ud_meth_combining(rt_val *a, int64_t n) { rt_ucd_obj *u = ud_ucd_self(a, n, "combining"); return ud_impl_combining("UCD.combining", u->is_320, a + 1, n - 1); }
static rt_val ud_meth_east_asian_width(rt_val *a, int64_t n) { rt_ucd_obj *u = ud_ucd_self(a, n, "east_asian_width"); return ud_impl_east_asian_width("UCD.east_asian_width", u->is_320, a + 1, n - 1); }
static rt_val ud_meth_mirrored(rt_val *a, int64_t n) { rt_ucd_obj *u = ud_ucd_self(a, n, "mirrored"); return ud_impl_mirrored("UCD.mirrored", u->is_320, a + 1, n - 1); }
static rt_val ud_meth_decomposition(rt_val *a, int64_t n) { rt_ucd_obj *u = ud_ucd_self(a, n, "decomposition"); return ud_impl_decomposition("UCD.decomposition", u->is_320, a + 1, n - 1); }
static rt_val ud_meth_normalize(rt_val *a, int64_t n) { rt_ucd_obj *u = ud_ucd_self(a, n, "normalize"); return ud_impl_normalize("normalize", u->is_320, a + 1, n - 1); }
static rt_val ud_meth_is_normalized(rt_val *a, int64_t n) { rt_ucd_obj *u = ud_ucd_self(a, n, "is_normalized"); return ud_impl_is_normalized("is_normalized", u->is_320, a + 1, n - 1); }

/* ---------- Descriptors & registration ---------- */

SYS_FUNC(udf_lookup, ud_mod_lookup, "unicodedata.lookup");
SYS_FUNC(udf_name, ud_mod_name, "unicodedata.name");
SYS_FUNC(udf_decimal, ud_mod_decimal, "unicodedata.decimal");
SYS_FUNC(udf_digit, ud_mod_digit, "unicodedata.digit");
SYS_FUNC(udf_numeric, ud_mod_numeric, "unicodedata.numeric");
SYS_FUNC(udf_category, ud_mod_category, "unicodedata.category");
SYS_FUNC(udf_bidirectional, ud_mod_bidirectional, "unicodedata.bidirectional");
SYS_FUNC(udf_combining, ud_mod_combining, "unicodedata.combining");
SYS_FUNC(udf_east_asian_width, ud_mod_east_asian_width, "unicodedata.east_asian_width");
SYS_FUNC(udf_mirrored, ud_mod_mirrored, "unicodedata.mirrored");
SYS_FUNC(udf_decomposition, ud_mod_decomposition, "unicodedata.decomposition");
SYS_FUNC(udf_normalize, ud_mod_normalize, "unicodedata.normalize");
SYS_FUNC(udf_is_normalized, ud_mod_is_normalized, "unicodedata.is_normalized");

SYS_FUNC(udm_repr, ud_ucd_repr, "UCD.__repr__");
SYS_FUNC(udm_lookup, ud_meth_lookup, "UCD.lookup");
SYS_FUNC(udm_name, ud_meth_name, "UCD.name");
SYS_FUNC(udm_decimal, ud_meth_decimal, "UCD.decimal");
SYS_FUNC(udm_digit, ud_meth_digit, "UCD.digit");
SYS_FUNC(udm_numeric, ud_meth_numeric, "UCD.numeric");
SYS_FUNC(udm_category, ud_meth_category, "UCD.category");
SYS_FUNC(udm_bidirectional, ud_meth_bidirectional, "UCD.bidirectional");
SYS_FUNC(udm_combining, ud_meth_combining, "UCD.combining");
SYS_FUNC(udm_east_asian_width, ud_meth_east_asian_width, "UCD.east_asian_width");
SYS_FUNC(udm_mirrored, ud_meth_mirrored, "UCD.mirrored");
SYS_FUNC(udm_decomposition, ud_meth_decomposition, "UCD.decomposition");
SYS_FUNC(udm_normalize, ud_meth_normalize, "UCD.normalize");
SYS_FUNC(udm_is_normalized, ud_meth_is_normalized, "UCD.is_normalized");

static rt_slot ud_ucd_slots[] = {
    IOS("__repr__", udm_repr),
    IOS("lookup", udm_lookup),
    IOS("name", udm_name),
    IOS("decimal", udm_decimal),
    IOS("digit", udm_digit),
    IOS("numeric", udm_numeric),
    IOS("category", udm_category),
    IOS("bidirectional", udm_bidirectional),
    IOS("combining", udm_combining),
    IOS("east_asian_width", udm_east_asian_width),
    IOS("mirrored", udm_mirrored),
    IOS("decomposition", udm_decomposition),
    IOS("normalize", udm_normalize),
    IOS("is_normalized", udm_is_normalized),
};

static rt_class ud_ucd_class = {
    .name = "UCD",
    .slots = ud_ucd_slots,
    .nslots = (int32_t)(sizeof ud_ucd_slots / sizeof ud_ucd_slots[0]),
    .size = sizeof(rt_ucd_obj),
    .construct = ud_ucd_construct,
};

static void ud_init_classes(void)
{
    if (ud_classes_ready) return;
    ud_classes_ready = 1;
    if (!ud_roots_registered) {
        ud_roots_registered = 1;
        rt_gc_add_root(&ud_ucd_320_val, sizeof ud_ucd_320_val);
    }
    rt_class_init(&ud_ucd_class);
    rt_ucd_obj *u = (rt_ucd_obj *)rt_obj_new(&ud_ucd_class, sizeof(rt_ucd_obj));
    u->is_320 = 1;
    ud_ucd_320_val = rt_val_obj(&u->hdr);
    rt_raw_setattr(ud_ucd_320_val, rt_name_c("unidata_version"), sys_cstr(UD_UCD_320_VERSION));
}

static void nm_build_unicodedata(rt_obj *m)
{
    ud_init_classes();
    nm_set(m, "lookup", sys_func_val(&udf_lookup));
    nm_set(m, "name", sys_func_val(&udf_name));
    nm_set(m, "decimal", sys_func_val(&udf_decimal));
    nm_set(m, "digit", sys_func_val(&udf_digit));
    nm_set(m, "numeric", sys_func_val(&udf_numeric));
    nm_set(m, "category", sys_func_val(&udf_category));
    nm_set(m, "bidirectional", sys_func_val(&udf_bidirectional));
    nm_set(m, "combining", sys_func_val(&udf_combining));
    nm_set(m, "east_asian_width", sys_func_val(&udf_east_asian_width));
    nm_set(m, "mirrored", sys_func_val(&udf_mirrored));
    nm_set(m, "decomposition", sys_func_val(&udf_decomposition));
    nm_set(m, "normalize", sys_func_val(&udf_normalize));
    nm_set(m, "is_normalized", sys_func_val(&udf_is_normalized));
    nm_set(m, "unidata_version", sys_cstr(UD_UNIDATA_VERSION));
    nm_set(m, "UCD", rt_val_class(&ud_ucd_class));
    nm_set(m, "ucd_3_2_0", ud_ucd_320_val);
}

void rt_reg_mod_unicodedata(void) { rt_native_register("unicodedata", nm_build_unicodedata); }
