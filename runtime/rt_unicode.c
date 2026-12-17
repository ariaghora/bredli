/* canopy runtime: Unicode case-mapping and character-category tables (isolated for dead-stripping). */
#include "rt_internal.h"
#include "unicode_tables.h"

static const rt_case_entry *uni_case_find(const rt_case_entry *tab, size_t n, uint32_t cp)
{
    size_t lo = 0, hi = n;
    while (lo < hi) { size_t mid = (lo + hi) / 2; if (tab[mid].cp < cp) lo = mid + 1; else hi = mid; }
    return lo < n && tab[lo].cp == cp ? &tab[lo] : NULL;
}

static bool uni_in_ranges(const uint32_t (*r)[2], size_t n, uint32_t cp)
{
    size_t lo = 0, hi = n;
    while (lo < hi) { size_t mid = (lo + hi) / 2; if (r[mid][1] < cp) lo = mid + 1; else hi = mid; }
    return lo < n && r[lo][0] <= cp;
}

static int uni_copy_entry(const rt_case_entry *e, uint32_t out[3])
{
    if (!e) return 0;
    for (int k = 0; k < e->n; k++) out[k] = e->m[k];
    return e->n;
}

int rt_uni_case_upper(uint32_t cp, uint32_t out[3]) { return uni_copy_entry(uni_case_find(rt_upper_tab, RT_UPPER_TAB_N, cp), out); }
int rt_uni_case_lower(uint32_t cp, uint32_t out[3]) { return uni_copy_entry(uni_case_find(rt_lower_tab, RT_LOWER_TAB_N, cp), out); }
int rt_uni_case_title(uint32_t cp, uint32_t out[3]) { return uni_copy_entry(uni_case_find(rt_title_tab, RT_TITLE_TAB_N, cp), out); }
int rt_uni_case_fold(uint32_t cp, uint32_t out[3]) { return uni_copy_entry(uni_case_find(rt_fold_tab, RT_FOLD_TAB_N, cp), out); }

bool rt_uni_is_nonprintable(uint32_t cp) { return uni_in_ranges(rt_nonprintable, RT_NONPRINTABLE_N, cp); }
bool rt_uni_is_cased(uint32_t cp) { return uni_in_ranges(rt_cased, RT_CASED_N, cp); }
bool rt_uni_is_case_ignorable(uint32_t cp) { return uni_in_ranges(rt_case_ignorable, RT_CASE_IGNORABLE_N, cp); }
bool rt_uni_is_alpha(uint32_t cp) { return uni_in_ranges(rt_alpha, RT_ALPHA_N, cp); }
bool rt_uni_is_decimal(uint32_t cp) { return uni_in_ranges(rt_decimal, RT_DECIMAL_N, cp); }
bool rt_uni_is_digit(uint32_t cp) { return uni_in_ranges(rt_digit, RT_DIGIT_N, cp); }
bool rt_uni_is_numeric(uint32_t cp) { return uni_in_ranges(rt_numeric, RT_NUMERIC_N, cp); }
bool rt_uni_is_lower(uint32_t cp) { return uni_in_ranges(rt_is_lower, RT_IS_LOWER_N, cp); }
bool rt_uni_is_upper(uint32_t cp) { return uni_in_ranges(rt_is_upper, RT_IS_UPPER_N, cp); }
bool rt_uni_is_titlecat(uint32_t cp) { return uni_in_ranges(rt_is_titlecat, RT_IS_TITLECAT_N, cp); }
bool rt_uni_is_ident_start(uint32_t cp) { return uni_in_ranges(rt_ident_start, RT_IDENT_START_N, cp); }
bool rt_uni_is_ident_cont(uint32_t cp) { return uni_in_ranges(rt_ident_cont, RT_IDENT_CONT_N, cp); }

int uni_decimal_digit(uint32_t cp)
{
    if (cp < 0x80) return cp >= '0' && cp <= '9' ? (int)(cp - '0') : -1;
    size_t lo = 0, hi = RT_DECIMAL_N;
    while (lo < hi) {
        size_t mid = (lo + hi) / 2;
        if (rt_decimal[mid][1] < cp) lo = mid + 1; else hi = mid;
    }
    return lo < RT_DECIMAL_N && rt_decimal[lo][0] <= cp ? (int)((cp - rt_decimal[lo][0]) % 10) : -1;
}
