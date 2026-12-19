/* canopy runtime: conservative mark-sweep garbage collector (plain ISO C11, zero external libraries).
 * Included at the end of runtime/rt.c so it can scan runtime static roots, sweep weak caches (sbuf, str_ncp),
 * and run __del__ finalizers directly.
 *
 * Layout:
 *   - Small objects (<= 12288 bytes): 33 segregated size classes (8-byte atomic class + 16-byte-aligned classes
 *     up to 12288 bytes) in exact 64 KB BiBOP pages (sizeof(gc_page) == 65536 so OS malloc has zero rounding
 *     waste), split into scannable (atomic=0) and pointer-free (atomic=1) pools. Allocation pops a per-page free
 *     list or bumps a per-page pointer with zero bitmap updates on the fast path. Interior pointers are resolved
 *     in O(1) via an open-addressed page directory keyed by (addr >> 16), where each 64 KB bucket intersects at
 *     most 2 pages.
 *   - Large objects (> 12288 bytes): malloc/calloc blocks with a 32-byte header (16-byte aligned payload), with
 *     medium-large totals (<= 256 KB) rounded to exact powers of two so OS malloc reuses freed blocks cleanly;
 *     tracked in a linked list and binary-searched by sorted payload address during marking for interior pointers.
 *   - Roots: C stack + registers (spilled with setjmp and scanned through a volatile function pointer so -O2
 *     cannot inline or omit the scan), emitted module globals/functions/classes registered via rt_gc_add_root,
 *     and runtime static/global state (including every initialized static rt_class and its slot/cattr tables).
 *   - Weak caches: sbuf (string-append buffers) is NOT rooted; unmarked entries are dropped before sweep.
 *     str_ncp's one-entry cache is cleared on every sweep so recycled addresses never match stale counts.
 *   - Finalizers (__del__): unreachable instances whose class defines __del__ are rescued for one cycle, removed
 *     from the finalizer registry (never run twice, even on resurrection), and invoked after sweep with re-entrancy
 *     and exception guards. rt_finish() runs a final collection and drains remaining finalizers before out_flush(). */

#define GC_PAGE_SHIFT 14
#define GC_PAGE_TOTAL ((size_t)1 << GC_PAGE_SHIFT)
#define GC_PAGE_WORDS 32u /* up to 2048 slots of 8 bytes in a 16 KB page */
#define GC_SMALL_MAX 2048u
#define GC_NCLASSES 26
#define GC_MIN_THRESHOLD ((size_t)2 << 20)
#define GC_MINOR_MIN_THRESHOLD ((size_t)4 << 20)
#define GC_MINOR_MAX_THRESHOLD ((size_t)12 << 20)
#define GC_MAJOR_MIN_THRESHOLD ((size_t)8 << 20)
#define GC_MAX_MINORS 32u
#define GC_FLAT_MAX_PAGES ((size_t)1 << 17) /* 2 GB VA span -> 16 KB flat page bitmap */

static const uint16_t gc_class_size[GC_NCLASSES] = {
    8,                                  /* 0: atomic-only 8-byte class */
    16, 32, 48, 64, 80, 96, 112, 128,   /* 1..8 */
    160, 192, 208, 224, 256,            /* 9..13 (208 fits 5-entry rt_dict_entry[5] = 200 B) */
    320, 384, 448, 512,                 /* 14..17 */
    640, 768, 896, 1024,                /* 18..21 */
    1280, 1536, 1792, 2048              /* 22..25 */
};

/* Maps ((n - 1) >> 4) for 1 <= n <= 2048 to a 16-byte-aligned size class in 1..25. */
static const uint8_t gc_size_map[128] = {
     1,  2,  3,  4,  5,  6,  7,  8,   /* 1..128 */
     9,  9, 10, 10, 11, 12, 13, 13,   /* 129..256 */
    14, 14, 14, 14, 15, 15, 15, 15,   /* 257..384 */
    16, 16, 16, 16, 17, 17, 17, 17,   /* 385..512 */
    18, 18, 18, 18, 18, 18, 18, 18,   /* 513..640 */
    19, 19, 19, 19, 19, 19, 19, 19,   /* 641..768 */
    20, 20, 20, 20, 20, 20, 20, 20,   /* 769..896 */
    21, 21, 21, 21, 21, 21, 21, 21,   /* 897..1024 */
    22, 22, 22, 22, 22, 22, 22, 22,   /* 1025..1152 */
    22, 22, 22, 22, 22, 22, 22, 22,   /* 1153..1280 */
    23, 23, 23, 23, 23, 23, 23, 23,   /* 1281..1408 */
    23, 23, 23, 23, 23, 23, 23, 23,   /* 1409..1536 */
    24, 24, 24, 24, 24, 24, 24, 24,   /* 1537..1664 */
    24, 24, 24, 24, 24, 24, 24, 24,   /* 1665..1792 */
    25, 25, 25, 25, 25, 25, 25, 25,   /* 1793..1920 */
    25, 25, 25, 25, 25, 25, 25, 25    /* 1921..2048 */
};

static inline size_t gc_size_class(size_t n, int atomic)
{
    if (atomic && n <= 8u) return 0u;
    return n ? gc_size_map[(n - 1u) >> 4] : 1u;
}

typedef struct gc_page gc_page;

typedef struct {
    uint64_t alloc;
    uint64_t mark;
} gc_bit_pair;

typedef struct {
    uint32_t inv_slot8;
    uint16_t end_off;
    uint16_t slot_size;
    uint16_t nslots;
    uint16_t bump_used;
    uint16_t live_count;
    uint8_t cls_idx;
    uint8_t atomic;
    uint8_t on_queue;
    uint8_t uniform_kind;
    uint8_t has_old;
    uint8_t on_rem;
    uint8_t alloc_dirty;
    uint8_t has_cons_old;
    uint8_t pool;          /* 0 = exact scannable, 1 = atomic, 2 = conservative scannable */
    uint8_t _pad;
    uint64_t dirty_cards;
    char *base;
    char *end;
    gc_page *next_all;
    gc_page *next_avail;
    gc_bit_pair bits[16];
    union {
        gc_bit_pair hi_bits[16];
        struct {
            uint64_t scanned[16];
            uint8_t kinds[496];
        } sc;
    } u;
} gc_page_hdr;

struct gc_page {
    gc_page_hdr h;
    char raw[GC_PAGE_TOTAL - sizeof(gc_page_hdr)];
};

#define GC_PAGE_BASE_OFF ((offsetof(gc_page, raw) + 15u) & ~(size_t)15u)

static inline gc_bit_pair *gc_page_bp(gc_page *p, size_t w)
{
    return w < 16u ? &p->h.bits[w] : &p->h.u.hi_bits[w - 16u];
}

typedef struct {
    void *fl;
    char *bump_cur;
    char *bump_end;
    gc_page *cur_page;
} gc_bin;

typedef union gc_large {
    struct {
        union gc_large *next;
        size_t size;
        uint64_t dirty_cards;
        uint8_t atomic;
        uint8_t mark;
        uint8_t kind;
        uint8_t cshift;
    } h;
    max_align_t align;
    char pad[32];
} gc_large;

typedef struct {
    uintptr_t key;   /* (addr >> GC_PAGE_SHIFT) + 1, or 0 for empty */
    gc_page *p;
} gc_pdir_ent;

typedef struct {
    const char *base;
    size_t size;
    uint8_t kind;
} gc_mark_item;

typedef struct {
    const void *addr;
    size_t size;
} gc_root_range;

#define GC_NPOOLS 3
static gc_bin gc_bins[GC_NPOOLS][GC_NCLASSES];
static gc_page *gc_avail[GC_NPOOLS][GC_NCLASSES];
static gc_page *gc_all_pages;
static size_t gc_npages;

static gc_pdir_ent *gc_pdir;
static size_t gc_pdir_mask;
static size_t gc_pdir_used;
static uint64_t *gc_flat_bits;
static uint64_t *gc_minor_fbits;
static const uint64_t *gc_mark_fbits;
static size_t gc_flat_words;
static uintptr_t gc_flat_base;
static uintptr_t gc_flat_span;
static int gc_flat_complete;
static int gc_flat_need_rebuild = 1;
static gc_page **gc_young_pages;
static size_t gc_young_pages_len;
static size_t gc_young_pages_cap;
static gc_page **gc_dirty_pages;
static size_t gc_dirty_pages_len;
static size_t gc_dirty_pages_cap;
static int gc_dirty_overflow;

static gc_large *gc_large_list;
static size_t gc_nlarge;
static gc_large **gc_large_sorted;
static size_t gc_large_sorted_len;
static size_t gc_large_sorted_cap;
static gc_large **gc_young_large;
static size_t gc_young_large_len;
static size_t gc_young_large_cap;
static gc_large **gc_mark_large_arr;
static size_t gc_mark_large_len;
static int gc_large_need_sort;
static uintptr_t gc_large_min = UINTPTR_MAX;
static uintptr_t gc_large_max = 0;

static uintptr_t gc_min_addr = UINTPTR_MAX;
static uintptr_t gc_max_addr = 0;
static uintptr_t gc_mark_min = UINTPTR_MAX;
static uintptr_t gc_mark_max = 0;
static uintptr_t gc_mark_lmin = UINTPTR_MAX;
static uintptr_t gc_mark_lmax = 0;

static size_t gc_live_bytes;
static size_t gc_alloc_since_gc;
static size_t gc_threshold = GC_MIN_THRESHOLD;
static size_t gc_major_threshold = GC_MAJOR_MIN_THRESHOLD;
static unsigned gc_minor_count;
int rt_gc_gen_active;
static int gc_collecting;
static int gc_in_finalizer;

static gc_mark_item *gc_mstack;
static size_t gc_mstack_len;
static size_t gc_mstack_cap;
static int gc_mark_overflow;
static gc_page **gc_pq;
static size_t gc_pq_head;
static size_t gc_pq_tail;
static size_t gc_pq_mask;
static int gc_pq_overflow;
static gc_page **gc_rem_pages;
static size_t gc_rem_pages_len;
static size_t gc_rem_pages_cap;
static gc_page **gc_cons_old_pages;
static size_t gc_cons_old_len;
static size_t gc_cons_old_cap;
static gc_large **gc_rem_large;
static size_t gc_rem_large_len;
static size_t gc_rem_large_cap;
static int gc_rem_large_overflow;
static gc_large **gc_cons_large;
static size_t gc_cons_large_len;
static size_t gc_cons_large_cap;

static gc_root_range *gc_roots;
static size_t gc_nroots;
static size_t gc_roots_cap;
static int gc_roots_dirty;

static rt_class **gc_static_classes;
static size_t gc_nstatic_classes;
static size_t gc_static_classes_cap;

static rt_obj **gc_fin_list;
static size_t gc_nfin;
static size_t gc_fin_cap;

static rt_obj **gc_fin_queue;
static size_t gc_fin_qhead;
static size_t gc_fin_qtail;
static size_t gc_fin_qcap;

/* ---------- bit helpers (plain ISO C11) ---------- */

static size_t gc_popcount64(uint64_t x)
{
    x = x - ((x >> 1) & 0x5555555555555555ULL);
    x = (x & 0x3333333333333333ULL) + ((x >> 2) & 0x3333333333333333ULL);
    x = (x + (x >> 4)) & 0x0F0F0F0F0F0F0F0FULL;
    return (size_t)((x * 0x0101010101010101ULL) >> 56);
}

static unsigned gc_ctz64(uint64_t x)
{
    static const unsigned char debruijn[64] = {
         0,  1, 48,  2, 57, 49, 28,  3, 61, 58, 50, 42, 38, 29, 17,  4,
        62, 55, 59, 36, 53, 51, 43, 22, 45, 39, 33, 30, 24, 18, 12,  5,
        63, 47, 56, 27, 60, 41, 37, 16, 54, 35, 52, 21, 44, 32, 23, 11,
        46, 26, 40, 15, 34, 20, 31, 10, 25, 14, 19,  9, 13,  8,  7,  6
    };
    return debruijn[((uint64_t)(x & (0ULL - x)) * 0x03F79D71B4CB0A89ULL) >> 58];
}

static size_t gc_hash_uptr(uintptr_t k)
{
    uint64_t x = (uint64_t)k;
    x ^= x >> 33;
    x *= 0xff51afd7ed558ccdULL;
    x ^= x >> 33;
    return (size_t)x;
}

/* ---------- page directory ---------- */

static void gc_pdir_insert_raw(gc_pdir_ent *tab, size_t mask, uintptr_t key, gc_page *p, size_t *used)
{
    size_t i = gc_hash_uptr(key) & mask;
    for (;;) {
        gc_pdir_ent *e = &tab[i];
        if (e->key == 0) {
            e->key = key;
            e->p = p;
            (*used)++;
            return;
        }
        if (e->key == key) {
            e->p = p;
            return;
        }
        i = (i + 1) & mask;
    }
}

static void gc_pdir_rebuild(size_t min_cap)
{
    size_t need = gc_npages * 2 + 16;
    if (need < min_cap) need = min_cap;
    size_t cap = 64;
    while (cap < need) cap <<= 1;
    gc_pdir_ent *nt = calloc(cap, sizeof *nt);
    if (!nt) return;
    size_t mask = cap - 1, used = 0;
    for (gc_page *p = gc_all_pages; p; p = p->h.next_all) {
        uintptr_t k0 = ((uintptr_t)p >> GC_PAGE_SHIFT) + 1u;
        gc_pdir_insert_raw(nt, mask, k0, p, &used);
    }
    free(gc_pdir);
    gc_pdir = nt;
    gc_pdir_mask = mask;
    gc_pdir_used = used;
}

static void gc_pdir_register(gc_page *p)
{
    if (!gc_pdir || (gc_pdir_used + 2) * 2 > gc_pdir_mask + 1) {
        gc_pdir_rebuild(gc_pdir ? (gc_pdir_mask + 1) * 2 : 64);
        if (gc_pdir) return;
        rt_fail("MemoryError", "");
    }
    uintptr_t k0 = ((uintptr_t)p >> GC_PAGE_SHIFT) + 1u;
    gc_pdir_insert_raw(gc_pdir, gc_pdir_mask, k0, p, &gc_pdir_used);
}

static void gc_prepare_flat_map(void)
{
    if (!gc_all_pages) {
        gc_flat_base = 0;
        gc_flat_span = 0;
        gc_flat_complete = 1;
        return;
    }
    uintptr_t pmin = UINTPTR_MAX, pmax = 0;
    for (gc_page *p = gc_all_pages; p; p = p->h.next_all) {
        uintptr_t a = (uintptr_t)p;
        if (a < pmin) pmin = a;
        if (a > pmax) pmax = a;
    }
    size_t npg = (size_t)((pmax - pmin) >> GC_PAGE_SHIFT) + 1u;
    if (npg <= GC_FLAT_MAX_PAGES) {
        size_t words = (npg + 63u) >> 6;
        if (words > gc_flat_words) {
            uint64_t *nb = realloc(gc_flat_bits, words * sizeof(uint64_t));
            uint64_t *mb = realloc(gc_minor_fbits, words * sizeof(uint64_t));
            if (nb) gc_flat_bits = nb;
            if (mb) gc_minor_fbits = mb;
            if (!nb || !mb) {
                gc_flat_span = 0;
                gc_flat_complete = 0;
                return;
            }
            gc_flat_words = words;
        }
        memset(gc_flat_bits, 0, words * sizeof(uint64_t));
        for (gc_page *p = gc_all_pages; p; p = p->h.next_all) {
            size_t pg = (size_t)(((uintptr_t)p - pmin) >> GC_PAGE_SHIFT);
            gc_flat_bits[pg >> 6] |= (uint64_t)1 << (pg & 63u);
        }
        gc_flat_base = pmin;
        gc_flat_span = npg << GC_PAGE_SHIFT;
        gc_flat_complete = 1;
        return;
    }
    gc_flat_span = 0;
    gc_flat_complete = 0;
}

typedef void (*gc_hook_fn)(void);
#define GC_MAX_HOOKS 32
static gc_hook_fn gc_root_hooks[GC_MAX_HOOKS];
static size_t gc_nroot_hooks;
static gc_hook_fn gc_sweep_hooks[GC_MAX_HOOKS];
static size_t gc_nsweep_hooks;
static void (*gc_fin_runner)(rt_obj *o);

/* ---------- root & class registration ---------- */

void rt_gc_add_root_hook(void (*fn)(void))
{
    if (!fn) return;
    for (size_t i = 0; i < gc_nroot_hooks; i++) if (gc_root_hooks[i] == fn) return;
    if (gc_nroot_hooks < GC_MAX_HOOKS) gc_root_hooks[gc_nroot_hooks++] = fn;
}

void rt_gc_add_sweep_hook(void (*fn)(void))
{
    if (!fn) return;
    for (size_t i = 0; i < gc_nsweep_hooks; i++) if (gc_sweep_hooks[i] == fn) return;
    if (gc_nsweep_hooks < GC_MAX_HOOKS) gc_sweep_hooks[gc_nsweep_hooks++] = fn;
}

void rt_gc_set_finalizer_runner(void (*fn)(rt_obj *o))
{
    gc_fin_runner = fn;
}

static void gc_scan_range(const void *base, size_t size);
static void gc_mark_ptr(uintptr_t addr);
void rt_gc_scan_range(const void *base, size_t size) { gc_scan_range(base, size); }
void rt_gc_mark_ptr(uintptr_t addr) { gc_mark_ptr(addr); }

static void gc_rem_push_page(gc_page *p)
{
    if (p->h.on_rem) return;
    p->h.on_rem = 1;
    if (gc_rem_pages_len == gc_rem_pages_cap) {
        size_t nc = gc_rem_pages_cap ? gc_rem_pages_cap * 2 : 128;
        gc_page **nr = realloc(gc_rem_pages, nc * sizeof *nr);
        if (!nr) return;
        gc_rem_pages = nr;
        gc_rem_pages_cap = nc;
    }
    gc_rem_pages[gc_rem_pages_len++] = p;
}

static void gc_cons_old_push(gc_page *p)
{
    if (gc_cons_old_len == gc_cons_old_cap) {
        size_t nc = gc_cons_old_cap ? gc_cons_old_cap * 2 : 128;
        gc_page **nr = realloc(gc_cons_old_pages, nc * sizeof *nr);
        if (!nr) return;
        gc_cons_old_pages = nr;
        gc_cons_old_cap = nc;
    }
    gc_cons_old_pages[gc_cons_old_len++] = p;
}

static void gc_young_page_push(gc_page *p)
{
    if (!gc_flat_complete || gc_flat_need_rebuild) return;
    uintptr_t a = (uintptr_t)p;
    if (a < gc_flat_base || (a - gc_flat_base) >= gc_flat_span) {
        gc_flat_need_rebuild = 1;
        return;
    }
    if (gc_young_pages_len == gc_young_pages_cap) {
        size_t nc = gc_young_pages_cap ? gc_young_pages_cap * 2 : 128;
        gc_page **nr = realloc(gc_young_pages, nc * sizeof *nr);
        if (!nr) { gc_flat_need_rebuild = 1; return; }
        gc_young_pages = nr;
        gc_young_pages_cap = nc;
    }
    gc_young_pages[gc_young_pages_len++] = p;
}

static void gc_dirty_page_push(gc_page *p)
{
    if (p->h.alloc_dirty) return;
    p->h.alloc_dirty = 1;
    if (gc_dirty_overflow) return;
    if (gc_dirty_pages_len == gc_dirty_pages_cap) {
        size_t nc = gc_dirty_pages_cap ? gc_dirty_pages_cap * 2 : 256;
        gc_page **nr = realloc(gc_dirty_pages, nc * sizeof *nr);
        if (!nr) { gc_dirty_overflow = 1; return; }
        gc_dirty_pages = nr;
        gc_dirty_pages_cap = nc;
    }
    gc_dirty_pages[gc_dirty_pages_len++] = p;
}

static void gc_rem_large_push(gc_large *l)
{
    if (gc_rem_large_overflow) return;
    if (gc_rem_large_len == gc_rem_large_cap) {
        size_t nc = gc_rem_large_cap ? gc_rem_large_cap * 2 : 32;
        gc_large **nr = realloc(gc_rem_large, nc * sizeof *nr);
        if (!nr) { gc_rem_large_overflow = 1; return; }
        gc_rem_large = nr;
        gc_rem_large_cap = nc;
    }
    gc_rem_large[gc_rem_large_len++] = l;
}

static void gc_cons_large_push(gc_large *l)
{
    if (gc_cons_large_len == gc_cons_large_cap) {
        size_t nc = gc_cons_large_cap ? gc_cons_large_cap * 2 : 32;
        gc_large **nr = realloc(gc_cons_large, nc * sizeof *nr);
        if (!nr) return;
        gc_cons_large = nr;
        gc_cons_large_cap = nc;
    }
    gc_cons_large[gc_cons_large_len++] = l;
}

static void gc_wb_mark_large(uintptr_t addr, size_t nbytes)
{
    if (gc_large_sorted_len == 0 || addr < gc_large_min || addr >= gc_large_max || !gc_large_sorted) return;
    size_t lo = 0, hi = gc_large_sorted_len;
    while (lo < hi) {
        size_t mid = lo + ((hi - lo) >> 1);
        uintptr_t base = (uintptr_t)(gc_large_sorted[mid] + 1);
        if (base <= addr) lo = mid + 1;
        else hi = mid;
    }
    if (lo > 0) {
        gc_large *l = gc_large_sorted[lo - 1];
        uintptr_t base = (uintptr_t)(l + 1);
        if (addr >= base && addr < base + l->h.size && !l->h.atomic && l->h.mark) {
            if (l->h.kind == RT_GCK_CONSERVATIVE) return;
            size_t off0 = (size_t)(addr - base);
            size_t off1 = off0 + (nbytes > 0 ? nbytes - 1u : 0u);
            if (off1 >= l->h.size) off1 = l->h.size - 1u;
            unsigned c0 = (unsigned)(off0 >> l->h.cshift);
            unsigned c1 = (unsigned)(off1 >> l->h.cshift);
            if (c0 > 63u) c0 = 63u;
            if (c1 > 63u) c1 = 63u;
            if (!l->h.dirty_cards) gc_rem_large_push(l);
            l->h.dirty_cards |= (~0ULL >> (63u - (c1 - c0))) << c0;
        }
    }
}

void rt_gc_wb_slow(const void *ptr)
{
    if (gc_collecting) return;
    uintptr_t addr = (uintptr_t)ptr;
    if (gc_flat_complete) {
        uintptr_t foff = addr - gc_flat_base;
        if (foff < gc_flat_span) {
            size_t pg = (size_t)(foff >> GC_PAGE_SHIFT);
            if ((gc_flat_bits[pg >> 6] >> (pg & 63u)) & 1u) {
                gc_page *p = (gc_page *)(addr & ~(uintptr_t)(GC_PAGE_TOTAL - 1u));
                if (p->h.pool != 0 || !p->h.has_old) return;
                size_t poff = (size_t)(addr & (GC_PAGE_TOTAL - 1u));
                unsigned card = (unsigned)(poff >> 8);
                uint64_t bit = (uint64_t)1 << card;
                if (p->h.dirty_cards & bit) return;
                if (poff < GC_PAGE_BASE_OFF || poff >= p->h.end_off) return;
                size_t idx = (size_t)(((uint64_t)((poff - GC_PAGE_BASE_OFF) >> 3) * (uint64_t)p->h.inv_slot8) >> 24);
                if (idx >= p->h.nslots || !((p->h.u.sc.scanned[idx >> 6] >> (idx & 63u)) & 1u)) return;
                p->h.dirty_cards |= bit;
                if (!p->h.on_rem) gc_rem_push_page(p);
                return;
            }
        }
    } else if (gc_pdir) {
        uintptr_t key = (addr >> GC_PAGE_SHIFT) + 1u;
        size_t i = gc_hash_uptr(key) & gc_pdir_mask;
        for (;;) {
            gc_pdir_ent *e = &gc_pdir[i];
            if (e->key == 0) break;
            if (e->key == key) {
                gc_page *p = e->p;
                if (p && addr >= (uintptr_t)p->h.base && addr < (uintptr_t)p->h.end) {
                    if (p->h.pool != 0 || !p->h.has_old) return;
                    size_t poff = (size_t)(addr & (GC_PAGE_TOTAL - 1u));
                    unsigned card = (unsigned)(poff >> 8);
                    uint64_t bit = (uint64_t)1 << card;
                    if (p->h.dirty_cards & bit) return;
                    size_t idx = (size_t)(((uint64_t)((poff - GC_PAGE_BASE_OFF) >> 3) * (uint64_t)p->h.inv_slot8) >> 24);
                    if (idx >= p->h.nslots || !((p->h.u.sc.scanned[idx >> 6] >> (idx & 63u)) & 1u)) return;
                    p->h.dirty_cards |= bit;
                    if (!p->h.on_rem) gc_rem_push_page(p);
                    return;
                }
                break;
            }
            i = (i + 1) & gc_pdir_mask;
        }
    }
    gc_wb_mark_large(addr, 1u);
}

void rt_gc_wb_range_slow(const void *ptr, size_t nbytes)
{
    if (gc_collecting || nbytes == 0) return;
    uintptr_t addr = (uintptr_t)ptr;
    if (gc_flat_complete) {
        uintptr_t foff = addr - gc_flat_base;
        if (foff < gc_flat_span) {
            size_t pg = (size_t)(foff >> GC_PAGE_SHIFT);
            if ((gc_flat_bits[pg >> 6] >> (pg & 63u)) & 1u) {
                gc_page *p = (gc_page *)(addr & ~(uintptr_t)(GC_PAGE_TOTAL - 1u));
                if (p->h.pool != 0 || !p->h.has_old) return;
                size_t poff = (size_t)(addr & (GC_PAGE_TOTAL - 1u));
                if (poff < GC_PAGE_BASE_OFF || poff >= p->h.end_off) return;
                size_t idx = (size_t)(((uint64_t)((poff - GC_PAGE_BASE_OFF) >> 3) * (uint64_t)p->h.inv_slot8) >> 24);
                if (idx >= p->h.nslots || !((p->h.u.sc.scanned[idx >> 6] >> (idx & 63u)) & 1u)) return;
                size_t pend = poff + nbytes - 1u;
                if (pend >= GC_PAGE_TOTAL) pend = GC_PAGE_TOTAL - 1u;
                unsigned c0 = (unsigned)(poff >> 8);
                unsigned c1 = (unsigned)(pend >> 8);
                uint64_t cmask = (~0ULL >> (63u - (c1 - c0))) << c0;
                if ((p->h.dirty_cards & cmask) != cmask) {
                    p->h.dirty_cards |= cmask;
                    if (!p->h.on_rem) gc_rem_push_page(p);
                }
                return;
            }
        }
    } else if (gc_pdir) {
        uintptr_t key = (addr >> GC_PAGE_SHIFT) + 1u;
        size_t i = gc_hash_uptr(key) & gc_pdir_mask;
        for (;;) {
            gc_pdir_ent *e = &gc_pdir[i];
            if (e->key == 0) break;
            if (e->key == key) {
                gc_page *p = e->p;
                if (p && addr >= (uintptr_t)p->h.base && addr < (uintptr_t)p->h.end) {
                    if (p->h.pool != 0 || !p->h.has_old) return;
                    size_t poff = (size_t)(addr & (GC_PAGE_TOTAL - 1u));
                    size_t idx = (size_t)(((uint64_t)((poff - GC_PAGE_BASE_OFF) >> 3) * (uint64_t)p->h.inv_slot8) >> 24);
                    if (idx >= p->h.nslots || !((p->h.u.sc.scanned[idx >> 6] >> (idx & 63u)) & 1u)) return;
                    size_t pend = poff + nbytes - 1u;
                    if (pend >= GC_PAGE_TOTAL) pend = GC_PAGE_TOTAL - 1u;
                    unsigned c0 = (unsigned)(poff >> 8);
                    unsigned c1 = (unsigned)(pend >> 8);
                    uint64_t cmask = (~0ULL >> (63u - (c1 - c0))) << c0;
                    if ((p->h.dirty_cards & cmask) != cmask) {
                        p->h.dirty_cards |= cmask;
                        if (!p->h.on_rem) gc_rem_push_page(p);
                    }
                    return;
                }
                break;
            }
            i = (i + 1) & gc_pdir_mask;
        }
    }
    gc_wb_mark_large(addr, nbytes);
}

void rt_gc_add_root(const void *addr, size_t size)
{
    if (!addr || size < sizeof(uintptr_t)) return;
    if (gc_nroots == gc_roots_cap) {
        size_t nc = gc_roots_cap ? gc_roots_cap * 2 : 64;
        gc_root_range *nr = realloc(gc_roots, nc * sizeof *nr);
        if (!nr) rt_fail("MemoryError", "");
        gc_roots = nr;
        gc_roots_cap = nc;
    }
    gc_roots[gc_nroots].addr = addr;
    gc_roots[gc_nroots].size = size;
    gc_nroots++;
    gc_roots_dirty = 1;
}

static int gc_addr_in_heap(uintptr_t addr)
{
    if (addr < gc_min_addr || addr >= gc_max_addr) return 0;
    if (gc_pdir) {
        uintptr_t key = (addr >> GC_PAGE_SHIFT) + 1u;
        size_t i = gc_hash_uptr(key) & gc_pdir_mask;
        for (;;) {
            gc_pdir_ent *e = &gc_pdir[i];
            if (e->key == 0) break;
            if (e->key == key) {
                if (e->p && addr >= (uintptr_t)e->p->h.base && addr < (uintptr_t)e->p->h.end) return 1;
                break;
            }
            i = (i + 1) & gc_pdir_mask;
        }
    }
    if (gc_nlarge > 0 && addr >= gc_large_min && addr < gc_large_max) {
        for (gc_large *l = gc_large_list; l; l = l->h.next) {
            uintptr_t base = (uintptr_t)(l + 1);
            if (addr >= base && addr < base + l->h.size) return 1;
        }
    }
    return 0;
}

void rt_gc_register_class(rt_class *c)
{
    if (!c || gc_addr_in_heap((uintptr_t)c)) return;
    for (size_t i = 0; i < gc_nstatic_classes; i++) {
        if (gc_static_classes[i] == c) return;
    }
    if (gc_nstatic_classes == gc_static_classes_cap) {
        size_t nc = gc_static_classes_cap ? gc_static_classes_cap * 2 : 64;
        rt_class **nr = realloc(gc_static_classes, nc * sizeof *nr);
        if (!nr) rt_fail("MemoryError", "");
        gc_static_classes = nr;
        gc_static_classes_cap = nc;
    }
    gc_static_classes[gc_nstatic_classes++] = c;
}

void rt_gc_register_finalizer(rt_obj *o)
{
    if (!o) return;
    if (gc_nfin == gc_fin_cap) {
        size_t nc = gc_fin_cap ? gc_fin_cap * 2 : 32;
        rt_obj **nr = realloc(gc_fin_list, nc * sizeof *nr);
        if (!nr) rt_fail("MemoryError", "");
        gc_fin_list = nr;
        gc_fin_cap = nc;
    }
    gc_fin_list[gc_nfin++] = o;
}

void rt_gc_register_finalizer_unique(rt_obj *o)
{
    if (!o) return;
    for (size_t i = 0; i < gc_nfin; i++) if (gc_fin_list[i] == o) return;
    rt_gc_register_finalizer(o);
}

void rt_gc_mark_subclasses_del(rt_class *base)
{
    for (size_t i = 0; i < gc_nstatic_classes; i++) {
        rt_class *c = gc_static_classes[i];
        if (!(c->ready & RT_CLS_HAS_DEL) && rt_class_is_subclass(c, base)) c->ready |= RT_CLS_HAS_DEL;
    }
    if (cls_created) {
        for (int64_t i = 0; i < cls_created->len; i++) {
            rt_val cv = rt_list_item(cls_created, i);
            if (cv.tag == RT_T_CLASS && !(cv.v.c->ready & RT_CLS_HAS_DEL) && rt_class_is_subclass(cv.v.c, base)) cv.v.c->ready |= RT_CLS_HAS_DEL;
        }
    }
}

/* ---------- marking ---------- */

static void gc_mark_push_grow(const char *base, size_t size, uint8_t kind);

static inline void gc_mark_push(const char *base, size_t size, uint8_t kind)
{
    if (gc_mstack_len < gc_mstack_cap) {
        gc_mstack[gc_mstack_len].base = base;
        gc_mstack[gc_mstack_len].size = size;
        gc_mstack[gc_mstack_len].kind = kind;
        gc_mstack_len++;
        return;
    }
    gc_mark_push_grow(base, size, kind);
}

static void gc_mark_push_grow(const char *base, size_t size, uint8_t kind)
{
    size_t nc = gc_mstack_cap ? gc_mstack_cap * 2 : 1024;
    gc_mark_item *nm = realloc(gc_mstack, nc * sizeof *nm);
    if (!nm) {
        gc_mark_overflow = 1;
        return;
    }
    gc_mstack = nm;
    gc_mstack_cap = nc;
    gc_mstack[gc_mstack_len].base = base;
    gc_mstack[gc_mstack_len].size = size;
    gc_mstack[gc_mstack_len].kind = kind;
    gc_mstack_len++;
}

static void gc_prepare_pq(void)
{
    size_t need = gc_npages + 16u;
    if (!gc_pq || gc_pq_mask + 1u < need) {
        size_t cap = 64u;
        while (cap < need) cap <<= 1;
        gc_page **npq = realloc(gc_pq, cap * sizeof *npq);
        if (npq) {
            gc_pq = npq;
            gc_pq_mask = cap - 1u;
        }
    }
    gc_pq_head = 0;
    gc_pq_tail = 0;
    gc_pq_overflow = 0;
}

static inline void gc_pq_push(gc_page *p)
{
    if (gc_pq && (gc_pq_tail - gc_pq_head) <= gc_pq_mask) {
        gc_pq[gc_pq_tail & gc_pq_mask] = p;
        gc_pq_tail++;
    } else {
        gc_pq_overflow = 1;
    }
}

static inline size_t gc_page_slot_idx(const gc_page *p, uintptr_t addr)
{
    size_t off = (size_t)(addr & (GC_PAGE_TOTAL - 1u)) - GC_PAGE_BASE_OFF;
    return (size_t)(((uint64_t)(off >> 3) * (uint64_t)p->h.inv_slot8) >> 24);
}

static inline uint8_t gc_get_slot_kind(const gc_page *p, size_t idx)
{
    uint8_t b = p->h.u.sc.kinds[idx >> 1];
    return (uint8_t)((idx & 1u) ? (b >> 4) : (b & 0x0Fu));
}

static inline void gc_set_slot_kind(gc_page *p, const void *ptr, uint8_t kind)
{
    size_t idx = gc_page_slot_idx(p, (uintptr_t)ptr);
    uint8_t *kp = &p->h.u.sc.kinds[idx >> 1];
    if (idx & 1u) *kp = (uint8_t)((*kp & 0x0Fu) | (uint8_t)(kind << 4));
    else *kp = (uint8_t)((*kp & 0xF0u) | kind);
    if (p->h.uniform_kind != kind) {
        if (p->h.uniform_kind == 0xFEu) p->h.uniform_kind = kind;
        else p->h.uniform_kind = 0xFFu;
    }
}

static inline void gc_mark_small(gc_page *p, uintptr_t addr)
{
    size_t idx = gc_page_slot_idx(p, addr);
    if (idx >= p->h.nslots) return;
    size_t w = idx >> 6;
    uint64_t bit = (uint64_t)1 << (idx & 63);
    gc_bit_pair *bp = gc_page_bp(p, w);
    if (!((bp->alloc & ~bp->mark) & bit)) return;
    bp->mark |= bit;
    if (!p->h.atomic && !p->h.on_queue) {
        p->h.on_queue = 1;
        gc_pq_push(p);
    }
}

static void gc_mark_large(uintptr_t addr)
{
    size_t lo = 0, hi = gc_mark_large_len;
    gc_large **arr = gc_mark_large_arr;
    if (!arr || hi == 0) return;
    while (lo < hi) {
        size_t mid = lo + ((hi - lo) >> 1);
        uintptr_t base = (uintptr_t)(arr[mid] + 1);
        if (base <= addr) lo = mid + 1;
        else hi = mid;
    }
    if (lo > 0) {
        gc_large *l = arr[lo - 1];
        uintptr_t base = (uintptr_t)(l + 1);
        if (addr >= base && addr < base + l->h.size) {
            if (!l->h.mark) {
                l->h.mark = 1;
                if (!l->h.atomic) gc_mark_push((const char *)base, l->h.size, l->h.kind);
            }
        }
    }
}

static void gc_mark_ptr(uintptr_t addr)
{
    if (addr < gc_mark_min || addr >= gc_mark_max) return;
    if (gc_flat_complete && gc_mark_fbits) {
        uintptr_t foff = addr - gc_flat_base;
        if (foff < gc_flat_span) {
            size_t pg = (size_t)(foff >> GC_PAGE_SHIFT);
            uint64_t pbit = (uint64_t)1 << (pg & 63u);
            if (gc_mark_fbits[pg >> 6] & pbit) {
                gc_page *p = (gc_page *)(addr & ~(uintptr_t)(GC_PAGE_TOTAL - 1u));
                size_t poff = (size_t)(addr & (GC_PAGE_TOTAL - 1u));
                if (poff >= GC_PAGE_BASE_OFF && poff < p->h.end_off) {
                    gc_mark_small(p, addr);
                }
                return;
            }
            if (gc_flat_bits[pg >> 6] & pbit) return;
        }
    } else if (gc_pdir) {
        uintptr_t key = (addr >> GC_PAGE_SHIFT) + 1u;
        size_t i = gc_hash_uptr(key) & gc_pdir_mask;
        for (;;) {
            gc_pdir_ent *e = &gc_pdir[i];
            if (e->key == 0) break;
            if (e->key == key) {
                gc_page *p = e->p;
                if (p && addr >= (uintptr_t)p->h.base && addr < (uintptr_t)p->h.end) {
                    gc_mark_small(p, addr);
                    return;
                }
                break;
            }
            i = (i + 1) & gc_pdir_mask;
        }
    }
    if (gc_nlarge > 0 && addr >= gc_mark_lmin && addr < gc_mark_lmax) {
        gc_mark_large(addr);
    }
}

int rt_gc_is_marked(const void *ptr)
{
    uintptr_t addr = (uintptr_t)ptr;
    if (addr < gc_min_addr || addr >= gc_max_addr) return 0;
    if (gc_flat_complete) {
        uintptr_t foff = addr - gc_flat_base;
        if (foff < gc_flat_span) {
            size_t pg = (size_t)(foff >> GC_PAGE_SHIFT);
            if ((gc_flat_bits[pg >> 6] >> (pg & 63u)) & 1u) {
                gc_page *p = (gc_page *)(addr & ~(uintptr_t)(GC_PAGE_TOTAL - 1u));
                size_t poff = (size_t)(addr & (GC_PAGE_TOTAL - 1u));
                if (poff >= GC_PAGE_BASE_OFF && poff < p->h.end_off) {
                    size_t idx = gc_page_slot_idx(p, addr);
                    return idx < p->h.nslots && ((gc_page_bp(p, idx >> 6)->mark >> (idx & 63)) & 1u) != 0;
                }
                return 0;
            }
        }
    } else if (gc_pdir) {
        uintptr_t key = (addr >> GC_PAGE_SHIFT) + 1u;
        size_t i = gc_hash_uptr(key) & gc_pdir_mask;
        for (;;) {
            gc_pdir_ent *e = &gc_pdir[i];
            if (e->key == 0) break;
            if (e->key == key) {
                gc_page *p = e->p;
                if (p && addr >= (uintptr_t)p->h.base && addr < (uintptr_t)p->h.end) {
                    size_t idx = gc_page_slot_idx(p, addr);
                    return idx < p->h.nslots && ((gc_page_bp(p, idx >> 6)->mark >> (idx & 63)) & 1u) != 0;
                }
                break;
            }
            i = (i + 1) & gc_pdir_mask;
        }
    }
    if (gc_nlarge > 0 && addr >= gc_large_min && addr < gc_large_max) {
        size_t lo = 0, hi = gc_nlarge;
        while (lo < hi) {
            size_t mid = lo + ((hi - lo) >> 1);
            uintptr_t base = (uintptr_t)(gc_large_sorted[mid] + 1);
            if (base <= addr) lo = mid + 1;
            else hi = mid;
        }
        if (lo > 0) {
            gc_large *l = gc_large_sorted[lo - 1];
            uintptr_t base = (uintptr_t)(l + 1);
            if (addr >= base && addr < base + l->h.size) return l->h.mark != 0;
        }
    }
    return 0;
}

static void gc_scan_range(const void *base, size_t size)
{
    const unsigned char *p = (const unsigned char *)base;
    size_t n = size / sizeof(uintptr_t);
    uintptr_t lo = gc_mark_min;
    uintptr_t span = gc_mark_max > lo ? gc_mark_max - lo : 0u;
    if (span == 0u) return;
    if (gc_flat_complete && gc_mark_fbits) {
        uintptr_t fbase = gc_flat_base;
        uintptr_t fspan = gc_flat_span;
        const uint64_t *fbits = gc_mark_fbits;
        uintptr_t lmin = gc_mark_lmin;
        uintptr_t lspan = (gc_nlarge > 0 && gc_mark_lmax > lmin) ? gc_mark_lmax - lmin : 0u;
        for (size_t i = 0; i < n; i++) {
            uintptr_t w;
            memcpy(&w, p + i * sizeof(uintptr_t), sizeof w);
            if (w - lo >= span) continue;
            uintptr_t foff = w - fbase;
            if (foff < fspan) {
                size_t pg = (size_t)(foff >> GC_PAGE_SHIFT);
                uint64_t pbit = (uint64_t)1 << (pg & 63u);
                if (fbits[pg >> 6] & pbit) {
                    gc_page *gp = (gc_page *)(w & ~(uintptr_t)(GC_PAGE_TOTAL - 1u));
                    size_t poff = (size_t)(w & (GC_PAGE_TOTAL - 1u));
                    if (poff >= GC_PAGE_BASE_OFF && poff < gp->h.end_off) {
                        gc_mark_small(gp, w);
                    }
                    continue;
                }
                if (lspan && (gc_flat_bits[pg >> 6] & pbit)) continue;
            }
            if (lspan && (w - lmin) < lspan) gc_mark_large(w);
        }
        return;
    }
    for (size_t i = 0; i < n; i++) {
        uintptr_t w;
        memcpy(&w, p + i * sizeof(uintptr_t), sizeof w);
        if (w - lo < span) gc_mark_ptr(w);
    }
}

typedef struct {
    uintptr_t lo;
    uintptr_t span;
    uintptr_t fbase;
    uintptr_t fspan;
    const uint64_t *fbits;
    uintptr_t lmin;
    uintptr_t lspan;
    int flat;
} gc_scan_ctx;

static inline void gc_init_scan_ctx(gc_scan_ctx *c)
{
    uintptr_t lo = gc_mark_min;
    c->lo = lo;
    c->span = gc_mark_max > lo ? gc_mark_max - lo : 0u;
    c->fbase = gc_flat_base;
    c->fspan = gc_flat_span;
    c->fbits = gc_mark_fbits;
    c->lmin = gc_mark_lmin;
    c->lspan = (gc_nlarge > 0 && gc_mark_lmax > gc_mark_lmin) ? gc_mark_lmax - gc_mark_lmin : 0u;
    c->flat = gc_flat_complete && gc_mark_fbits != NULL;
}

static inline void gc_mark_word_ctx(const gc_scan_ctx *c, uintptr_t w)
{
    if (w - c->lo >= c->span) return;
    if (c->flat) {
        uintptr_t foff = w - c->fbase;
        if (foff < c->fspan) {
            size_t pg = (size_t)(foff >> GC_PAGE_SHIFT);
            uint64_t pbit = (uint64_t)1 << (pg & 63u);
            if (c->fbits[pg >> 6] & pbit) {
                gc_page *gp = (gc_page *)(w & ~(uintptr_t)(GC_PAGE_TOTAL - 1u));
                size_t poff = (size_t)(w & (GC_PAGE_TOTAL - 1u));
                if (poff >= GC_PAGE_BASE_OFF && poff < gp->h.end_off) {
                    gc_mark_small(gp, w);
                }
                return;
            }
            if (c->lspan && (gc_flat_bits[pg >> 6] & pbit)) return;
        }
        if (c->lspan && (w - c->lmin) < c->lspan) gc_mark_large(w);
        return;
    }
    gc_mark_ptr(w);
}

static inline void gc_mark_val_ctx(const gc_scan_ctx *c, rt_val v)
{
    if ((unsigned)(v.tag - RT_T_STR) <= (unsigned)(RT_T_COMPLEX - RT_T_STR)) {
        gc_mark_word_ctx(c, (uintptr_t)v.v.s);
    }
}

static inline void gc_scan_obj_exact(const gc_scan_ctx *c, const void *ptr, size_t sz, uint8_t kind)
{
    switch (kind) {
    case RT_GCK_PTR0:
        gc_mark_word_ctx(c, (uintptr_t)(*(const void *const *)ptr));
        return;
    case RT_GCK_VALS: {
        size_t nv = sz / sizeof(rt_val);
        const rt_val *vs = (const rt_val *)ptr;
        for (size_t i = 0; i < nv; i++) gc_mark_val_ctx(c, vs[i]);
        return;
    }
    case RT_GCK_TUPLE: {
        const rt_tuple *t = (const rt_tuple *)ptr;
        int64_t n = t->len;
        for (int64_t i = 0; i < n; i++) gc_mark_val_ctx(c, t->items[i]);
        return;
    }
    case RT_GCK_LIST:
        gc_mark_word_ctx(c, (uintptr_t)((const rt_list *)ptr)->u.v);
        return;
    case RT_GCK_DICT: {
        const rt_dict *d = (const rt_dict *)ptr;
        gc_mark_word_ctx(c, (uintptr_t)d->ent);
        gc_mark_word_ctx(c, (uintptr_t)d->idx);
        return;
    }
    case RT_GCK_DICT_ENT: {
        size_t ne = sz / sizeof(rt_dict_entry);
        const rt_dict_entry *es = (const rt_dict_entry *)ptr;
        for (size_t i = 0; i < ne; i++) {
            gc_mark_val_ctx(c, es[i].key);
            gc_mark_val_ctx(c, es[i].value);
        }
        return;
    }
    case RT_GCK_SET:
        gc_mark_word_ctx(c, (uintptr_t)((const rt_set *)ptr)->table);
        return;
    case RT_GCK_SET_ENT: {
        size_t ne = sz / sizeof(rt_set_entry);
        const rt_set_entry *es = (const rt_set_entry *)ptr;
        for (size_t i = 0; i < ne; i++) gc_mark_val_ctx(c, es[i].key);
        return;
    }
    case RT_GCK_NTAB: {
        const ntab *t = (const ntab *)ptr;
        gc_mark_word_ctx(c, (uintptr_t)t->ent);
        gc_mark_word_ctx(c, (uintptr_t)t->dict);
        return;
    }
    case RT_GCK_NTAB_ENT: {
        size_t ne = sz / sizeof(ntab_ent);
        const ntab_ent *es = (const ntab_ent *)ptr;
        for (size_t i = 0; i < ne; i++) {
            gc_mark_word_ctx(c, (uintptr_t)es[i].name);
            gc_mark_val_ctx(c, es[i].v);
        }
        return;
    }
    case RT_GCK_OBJ_PLAIN: {
        const rt_obj *o = (const rt_obj *)ptr;
        gc_mark_word_ctx(c, (uintptr_t)o->cls);
        gc_mark_word_ctx(c, (uintptr_t)o->extra);
        return;
    }
    case RT_GCK_FUNC: {
        const rt_func *f = (const rt_func *)ptr;
        gc_mark_word_ctx(c, (uintptr_t)f->name);
        gc_mark_word_ctx(c, (uintptr_t)f->defaults);
        gc_mark_word_ctx(c, (uintptr_t)f->pnames);
        gc_mark_val_ctx(c, f->env);
        gc_mark_word_ctx(c, (uintptr_t)f->sig);
        return;
    }
    case RT_GCK_BYTES: {
        const rt_bytes *b = (const rt_bytes *)ptr;
        gc_mark_word_ctx(c, (uintptr_t)b->p);
        gc_mark_word_ctx(c, (uintptr_t)b->owner);
        return;
    }
    case RT_GCK_PTRS: {
        size_t np = sz / sizeof(void *);
        const void *const *ps = (const void *const *)ptr;
        for (size_t i = 0; i < np; i++) gc_mark_word_ctx(c, (uintptr_t)ps[i]);
        return;
    }
    case RT_GCK_IMMUTABLE:
    default:
        gc_scan_range(ptr, sz);
        return;
    }
}

static void gc_scan_page_slots(const gc_scan_ctx *ctx, gc_page *p)
{
    size_t nwords = ((size_t)p->h.nslots + 63u) >> 6;
    size_t slot_sz = p->h.slot_size;
    const char *base = p->h.base;
    uint8_t uk = p->h.uniform_kind;
    if (uk < 16u) {
        for (size_t w = 0; w < nwords; w++) {
            uint64_t todo = p->h.bits[w].mark & ~p->h.u.sc.scanned[w];
            if (!todo) continue;
            p->h.u.sc.scanned[w] |= todo;
            size_t wbase = w << 6;
            while (todo) {
                unsigned b = gc_ctz64(todo);
                todo &= todo - 1u;
                gc_scan_obj_exact(ctx, base + (wbase + b) * slot_sz, slot_sz, uk);
            }
        }
        return;
    }
    for (size_t w = 0; w < nwords; w++) {
        uint64_t todo = p->h.bits[w].mark & ~p->h.u.sc.scanned[w];
        if (!todo) continue;
        p->h.u.sc.scanned[w] |= todo;
        size_t wbase = w << 6;
        while (todo) {
            unsigned b = gc_ctz64(todo);
            todo &= todo - 1u;
            size_t idx = wbase + b;
            gc_scan_obj_exact(ctx, base + idx * slot_sz, slot_sz, gc_get_slot_kind(p, idx));
        }
    }
}

static void gc_drain_marks(void)
{
    gc_scan_ctx ctx;
    gc_init_scan_ctx(&ctx);
    if (ctx.span == 0u) return;
    for (;;) {
        while (gc_pq_head != gc_pq_tail || gc_mstack_len > 0) {
            while (gc_pq_head != gc_pq_tail) {
                gc_page *p = gc_pq[gc_pq_head & gc_pq_mask];
                gc_pq_head++;
                p->h.on_queue = 0;
                gc_scan_page_slots(&ctx, p);
            }
            while (gc_mstack_len > 0) {
                gc_mark_item it = gc_mstack[--gc_mstack_len];
                gc_scan_obj_exact(&ctx, it.base, it.size, it.kind);
            }
        }
        if (!gc_pq_overflow && !gc_mark_overflow) break;
        gc_pq_overflow = 0;
        gc_mark_overflow = 0;
        for (gc_page *p = gc_all_pages; p; p = p->h.next_all) {
            if (p->h.atomic) continue;
            p->h.on_queue = 0;
            gc_scan_page_slots(&ctx, p);
        }
        for (gc_large *l = gc_large_list; l; l = l->h.next) {
            if (!l->h.atomic && l->h.mark) gc_scan_obj_exact(&ctx, (const char *)(l + 1), l->h.size, l->h.kind);
        }
    }
}



static int gc_cmp_root(const void *a, const void *b)
{
    uintptr_t pa = (uintptr_t)((const gc_root_range *)a)->addr;
    uintptr_t pb = (uintptr_t)((const gc_root_range *)b)->addr;
    return pa < pb ? -1 : pa > pb ? 1 : 0;
}

static void gc_coalesce_roots(void)
{
    if (!gc_roots_dirty || gc_nroots <= 1) { gc_roots_dirty = 0; return; }
    qsort(gc_roots, gc_nroots, sizeof(gc_root_range), gc_cmp_root);
    size_t out = 0;
    for (size_t i = 0; i < gc_nroots; i++) {
        uintptr_t a = (uintptr_t)gc_roots[i].addr;
        size_t sz = gc_roots[i].size;
        if (out > 0 && ((a & 7u) == 0u)) {
            uintptr_t prev_a = (uintptr_t)gc_roots[out - 1].addr;
            size_t prev_sz = gc_roots[out - 1].size;
            if ((prev_a & 7u) == 0u && (prev_sz & 7u) == 0u && a <= prev_a + prev_sz) {
                uintptr_t end = a + sz;
                if (end > prev_a + prev_sz) gc_roots[out - 1].size = (size_t)(end - prev_a);
                continue;
            }
        }
        gc_roots[out++] = gc_roots[i];
    }
    gc_nroots = out;
    gc_roots_dirty = 0;
}

static void gc_mark_runtime_roots(void)
{
    if (gc_roots_dirty) gc_coalesce_roots();
    /* Emitted program globals, function records, default arrays, and class tables */
    for (size_t i = 0; i < gc_nroots; i++) {
        gc_scan_range(gc_roots[i].addr, gc_roots[i].size);
    }
    /* Static rt_class descriptors (runtime builtins, native cores, exceptions, emitted classes) */
    for (size_t i = 0; i < gc_nstatic_classes; i++) {
        rt_class *c = gc_static_classes[i];
        gc_scan_range(c, sizeof *c);
        if (c->fields && c->nfields > 0) gc_scan_range(c->fields, (size_t)c->nfields * sizeof(rt_field));
        if (c->slots && c->nslots > 0) gc_scan_range(c->slots, (size_t)c->nslots * sizeof(rt_slot));
        if (c->cattrs && c->ncattrs > 0) gc_scan_range(c->cattrs, (size_t)c->ncattrs * sizeof(rt_cattr));
    }
    /* Optional runtime subsystem root callbacks (registered lazily on first use) */
    for (size_t i = 0; i < gc_nroot_hooks; i++) {
        gc_root_hooks[i]();
    }
    /* Pending finalizers currently queued to run */
    for (size_t i = gc_fin_qhead; i < gc_fin_qtail; i++) {
        gc_mark_ptr((uintptr_t)gc_fin_queue[i]);
    }
}

static int gc_cmp_large(const void *a, const void *b)
{
    uintptr_t pa = (uintptr_t)(*(const gc_large *const *)a + 1);
    uintptr_t pb = (uintptr_t)(*(const gc_large *const *)b + 1);
    return pa < pb ? -1 : pa > pb ? 1 : 0;
}

static void gc_prepare_large_sorted(int clear_marks)
{
    if (gc_nlarge == 0) { gc_large_sorted_len = 0; gc_large_need_sort = 0; return; }
    if (!clear_marks && !gc_large_need_sort && gc_large_sorted_len == gc_nlarge) return;
    if (gc_nlarge > gc_large_sorted_cap) {
        size_t nc = gc_large_sorted_cap ? gc_large_sorted_cap * 2 : 64;
        while (nc < gc_nlarge) nc *= 2;
        gc_large **ns = realloc(gc_large_sorted, nc * sizeof *ns);
        if (!ns) { gc_large_sorted_len = 0; return; }
        gc_large_sorted = ns;
        gc_large_sorted_cap = nc;
    }
    size_t k = 0;
    for (gc_large *l = gc_large_list; l; l = l->h.next) {
        if (clear_marks) { l->h.mark = 0; l->h.dirty_cards = 0; }
        gc_large_sorted[k++] = l;
    }
    qsort(gc_large_sorted, gc_nlarge, sizeof(gc_large *), gc_cmp_large);
    gc_large_sorted_len = gc_nlarge;
    gc_large_need_sort = 0;
}

static void gc_flush_bins(void)
{
    for (int a = 0; a < GC_NPOOLS; a++) {
        for (int c = 0; c < GC_NCLASSES; c++) {
            gc_bin *b = &gc_bins[a][c];
            gc_page *p = b->cur_page;
            if (!p) continue;
            uint16_t new_bump = (uint16_t)((size_t)(b->bump_cur - p->h.base) / p->h.slot_size);
            for (uint16_t idx = p->h.bump_used; idx < new_bump; idx++) {
                gc_page_bp(p, idx >> 6)->alloc |= ((uint64_t)1 << (idx & 63));
            }
            p->h.bump_used = new_bump;
            void *q = b->fl;
            while (q) {
                void *next = *(void **)q;
                size_t idx = (size_t)((char *)q - p->h.base) / p->h.slot_size;
                gc_page_bp(p, idx >> 6)->alloc &= ~((uint64_t)1 << (idx & 63));
                q = next;
            }
            b->fl = NULL;
            b->bump_cur = NULL;
            b->bump_end = NULL;
            b->cur_page = NULL;
        }
    }
}

static void gc_enqueue_finalizer(rt_obj *o)
{
    if (gc_fin_qhead == gc_fin_qtail) {
        gc_fin_qhead = 0;
        gc_fin_qtail = 0;
    } else if (gc_fin_qhead > 0 && gc_fin_qtail == gc_fin_qcap) {
        size_t n = gc_fin_qtail - gc_fin_qhead;
        memmove(gc_fin_queue, gc_fin_queue + gc_fin_qhead, n * sizeof(rt_obj *));
        gc_fin_qhead = 0;
        gc_fin_qtail = n;
    }
    if (gc_fin_qtail == gc_fin_qcap) {
        size_t nc = gc_fin_qcap ? gc_fin_qcap * 2 : 32;
        rt_obj **nq = realloc(gc_fin_queue, nc * sizeof *nq);
        if (!nq) return;
        gc_fin_queue = nq;
        gc_fin_qcap = nc;
    }
    gc_fin_queue[gc_fin_qtail++] = o;
}

static void gc_drain_finalizers(void)
{
    if (gc_in_finalizer || gc_fin_qhead >= gc_fin_qtail) return;
    gc_in_finalizer = 1;
    while (gc_fin_qhead < gc_fin_qtail) {
        rt_obj *o = gc_fin_queue[gc_fin_qhead++];
        if (gc_fin_runner) gc_fin_runner(o);
    }
    gc_fin_qhead = 0;
    gc_fin_qtail = 0;
    gc_in_finalizer = 0;
}

static void gc_scan_large_dirty_cards(const gc_scan_ctx *ctx, gc_large *l)
{
    uint64_t cards = l->h.dirty_cards;
    l->h.dirty_cards = 0;
    if (!cards) return;
    const char *base = (const char *)(l + 1);
    size_t sz = l->h.size;
    uint8_t kind = l->h.kind;
    size_t esize;
    switch (kind) {
    case RT_GCK_DICT_ENT: esize = sizeof(rt_dict_entry); break;
    case RT_GCK_VALS:     esize = sizeof(rt_val); break;
    case RT_GCK_SET_ENT:  esize = sizeof(rt_set_entry); break;
    case RT_GCK_NTAB_ENT: esize = sizeof(ntab_ent); break;
    case RT_GCK_PTRS:     esize = sizeof(void *); break;
    default:
        gc_scan_obj_exact(ctx, base, sz, kind);
        return;
    }
    size_t ne = sz / esize;
    if (ne == 0) return;
    size_t cshift = l->h.cshift;
    size_t csize = (size_t)1 << cshift;
    size_t last_idx = SIZE_MAX;
    while (cards) {
        unsigned card = gc_ctz64(cards);
        cards &= cards - 1u;
        size_t card_lo = (size_t)card << cshift;
        if (card_lo >= sz) continue;
        size_t card_hi = card_lo + csize;
        if (card_hi > sz) card_hi = sz;
        size_t i_lo = card_lo / esize;
        size_t i_hi = (card_hi - 1u) / esize;
        if (i_hi >= ne) i_hi = ne - 1u;
        if (last_idx != SIZE_MAX && i_lo <= last_idx) i_lo = last_idx + 1u;
        if (i_lo > i_hi) continue;
        switch (kind) {
        case RT_GCK_DICT_ENT: {
            const rt_dict_entry *es = (const rt_dict_entry *)base;
            for (size_t i = i_lo; i <= i_hi; i++) {
                gc_mark_val_ctx(ctx, es[i].key);
                gc_mark_val_ctx(ctx, es[i].value);
            }
            break;
        }
        case RT_GCK_VALS: {
            const rt_val *vs = (const rt_val *)base;
            for (size_t i = i_lo; i <= i_hi; i++) gc_mark_val_ctx(ctx, vs[i]);
            break;
        }
        case RT_GCK_SET_ENT: {
            const rt_set_entry *es = (const rt_set_entry *)base;
            for (size_t i = i_lo; i <= i_hi; i++) gc_mark_val_ctx(ctx, es[i].key);
            break;
        }
        case RT_GCK_NTAB_ENT: {
            const ntab_ent *es = (const ntab_ent *)base;
            for (size_t i = i_lo; i <= i_hi; i++) {
                gc_mark_word_ctx(ctx, (uintptr_t)es[i].name);
                gc_mark_val_ctx(ctx, es[i].v);
            }
            break;
        }
        case RT_GCK_PTRS: {
            const void *const *ps = (const void *const *)base;
            for (size_t i = i_lo; i <= i_hi; i++) gc_mark_word_ctx(ctx, (uintptr_t)ps[i]);
            break;
        }
        default: break;
        }
        last_idx = i_hi;
    }
}

static void gc_scan_remembered(const gc_scan_ctx *ctx)
{
    /* 1. Dirty 256-byte cards on old exact/mixed pages */
    for (size_t i = 0; i < gc_rem_pages_len; i++) {
        gc_page *p = gc_rem_pages[i];
        uint64_t cards = p->h.dirty_cards;
        p->h.dirty_cards = 0;
        p->h.on_rem = 0;
        if (p->h.pool != 0 || !cards || !p->h.has_old) continue;
        size_t slot_sz = p->h.slot_size;
        const char *base = p->h.base;
        uint8_t uk = p->h.uniform_kind;
        size_t last_scanned = SIZE_MAX;
        while (cards) {
            unsigned card = gc_ctz64(cards);
            cards &= cards - 1u;
            size_t card_lo = (size_t)card << 8;
            size_t card_hi = card_lo + 256u;
            if (card_hi <= GC_PAGE_BASE_OFF || card_lo >= p->h.end_off) continue;
            size_t eff_lo = card_lo > GC_PAGE_BASE_OFF ? card_lo : GC_PAGE_BASE_OFF;
            size_t eff_hi = card_hi < p->h.end_off ? card_hi : p->h.end_off;
            size_t s_lo = (size_t)(((uint64_t)((eff_lo - GC_PAGE_BASE_OFF) >> 3) * (uint64_t)p->h.inv_slot8) >> 24);
            size_t s_hi = (size_t)(((uint64_t)(((eff_hi - 1u) - GC_PAGE_BASE_OFF) >> 3) * (uint64_t)p->h.inv_slot8) >> 24);
            if (s_hi >= p->h.nslots) s_hi = p->h.nslots - 1u;
            if (last_scanned != SIZE_MAX && s_lo <= last_scanned) s_lo = last_scanned + 1u;
            for (size_t idx = s_lo; idx <= s_hi; idx++) {
                /* scanned[] holds the exact pre-minor OLD bitmap before gc_drain_marks runs */
                if (!((p->h.u.sc.scanned[idx >> 6] >> (idx & 63u)) & 1u)) continue;
                uint8_t k = uk < 16u ? uk : gc_get_slot_kind(p, idx);
                if (k == RT_GCK_CONSERVATIVE) continue; /* handled in step 2 below */
                gc_scan_obj_exact(ctx, base + idx * slot_sz, slot_sz, k);
            }
            last_scanned = s_hi;
        }
    }
    gc_rem_pages_len = 0;

    /* 2. Old unbarriered RT_GCK_CONSERVATIVE pages (Pool 2: 100% uniform conservative) */
    for (size_t i = 0; i < gc_cons_old_len; i++) {
        gc_page *p = gc_cons_old_pages[i];
        if (!p->h.has_cons_old) continue;
        size_t nwords = ((size_t)p->h.nslots + 63u) >> 6;
        size_t slot_sz = p->h.slot_size;
        const char *base = p->h.base;
        for (size_t w = 0; w < nwords; w++) {
            uint64_t old_m = p->h.u.sc.scanned[w];
            if (!old_m) continue;
            size_t wb = w << 6;
            while (old_m) {
                unsigned b = gc_ctz64(old_m);
                old_m &= old_m - 1u;
                gc_scan_range(base + (wb + b) * slot_sz, slot_sz);
            }
        }
    }

    /* 3. Old large scannable objects that have dirty cards or are conservative */
    if (gc_rem_large_overflow) {
        for (gc_large *l = gc_large_list; l; l = l->h.next) {
            if (l->h.atomic || !l->h.mark) continue;
            if (l->h.kind == RT_GCK_CONSERVATIVE) {
                l->h.dirty_cards = 0;
                gc_scan_range((const char *)(l + 1), l->h.size);
            } else if (l->h.dirty_cards) {
                gc_scan_large_dirty_cards(ctx, l);
            }
        }
        gc_rem_large_overflow = 0;
    } else {
        for (size_t i = 0; i < gc_rem_large_len; i++) {
            gc_large *l = gc_rem_large[i];
            if (l->h.mark && !l->h.atomic && l->h.dirty_cards) {
                gc_scan_large_dirty_cards(ctx, l);
            }
        }
        for (size_t i = 0; i < gc_cons_large_len; i++) {
            gc_large *l = gc_cons_large[i];
            if (l->h.mark && !l->h.atomic) {
                gc_scan_range((const char *)(l + 1), l->h.size);
            }
        }
    }
    gc_rem_large_len = 0;
}

static void gc_collect_body(int scan_stack, int run_finalizers, int force_major, const void *regs_ptr, size_t regs_size)
{
    if (gc_collecting) return;
    gc_collecting = 1;
    gc_flush_bins();
    int is_major = force_major || !rt_gc_gen_active || gc_live_bytes >= gc_major_threshold || gc_minor_count >= GC_MAX_MINORS;
    if (is_major) {
        for (gc_page *p = gc_all_pages; p; p = p->h.next_all) {
            size_t nwords = ((size_t)p->h.nslots + 63u) >> 6;
            p->h.on_queue = 0;
            p->h.on_rem = 0;
            p->h.dirty_cards = 0;
            p->h.has_old = 0;
            p->h.has_cons_old = 0;
            if (!p->h.atomic) {
                for (size_t w = 0; w < nwords; w++) {
                    p->h.bits[w].mark = 0;
                    p->h.u.sc.scanned[w] = 0;
                }
            } else {
                for (size_t w = 0; w < nwords; w++) {
                    gc_page_bp(p, w)->mark = 0;
                }
            }
        }
        gc_rem_pages_len = 0;
        gc_rem_large_len = 0;
        gc_rem_large_overflow = 0;
    }
    gc_prepare_large_sorted(is_major);
    if (!is_major && gc_flat_complete && !gc_flat_need_rebuild) {
        for (size_t i = 0; i < gc_young_pages_len; i++) {
            size_t pg = (size_t)(((uintptr_t)gc_young_pages[i] - gc_flat_base) >> GC_PAGE_SHIFT);
            gc_flat_bits[pg >> 6] |= (uint64_t)1 << (pg & 63u);
        }
        gc_young_pages_len = 0;
    } else {
        gc_prepare_flat_map();
        gc_young_pages_len = 0;
        gc_flat_need_rebuild = 0;
    }
    if (!is_major && gc_flat_complete && gc_minor_fbits) {
        size_t fwords = ((gc_flat_span >> GC_PAGE_SHIFT) + 63u) >> 6;
        memset(gc_minor_fbits, 0, fwords * sizeof(uint64_t));
        uintptr_t mmin = UINTPTR_MAX, mmax = 0;
        if (gc_dirty_overflow) {
            for (gc_page *p = gc_all_pages; p; p = p->h.next_all) {
                if (!p->h.alloc_dirty) continue;
                size_t pg = (size_t)(((uintptr_t)p - gc_flat_base) >> GC_PAGE_SHIFT);
                gc_minor_fbits[pg >> 6] |= (uint64_t)1 << (pg & 63u);
                if ((uintptr_t)p->h.base < mmin) mmin = (uintptr_t)p->h.base;
                if ((uintptr_t)p->h.end > mmax) mmax = (uintptr_t)p->h.end;
            }
        } else {
            for (size_t i = 0; i < gc_dirty_pages_len; i++) {
                gc_page *p = gc_dirty_pages[i];
                size_t pg = (size_t)(((uintptr_t)p - gc_flat_base) >> GC_PAGE_SHIFT);
                gc_minor_fbits[pg >> 6] |= (uint64_t)1 << (pg & 63u);
                if ((uintptr_t)p->h.base < mmin) mmin = (uintptr_t)p->h.base;
                if ((uintptr_t)p->h.end > mmax) mmax = (uintptr_t)p->h.end;
            }
        }
        uintptr_t lmin = UINTPTR_MAX, lmax = 0;
        gc_young_large_len = 0;
        for (size_t i = 0; i < gc_large_sorted_len; i++) {
            gc_large *l = gc_large_sorted[i];
            if (l->h.mark) continue;
            if (gc_young_large_len == gc_young_large_cap) {
                size_t nc = gc_young_large_cap ? gc_young_large_cap * 2 : 32;
                gc_large **nr = realloc(gc_young_large, nc * sizeof *nr);
                if (nr) { gc_young_large = nr; gc_young_large_cap = nc; }
            }
            if (gc_young_large_len < gc_young_large_cap) {
                gc_young_large[gc_young_large_len++] = l;
            }
            uintptr_t lb = (uintptr_t)(l + 1);
            uintptr_t le = lb + l->h.size;
            if (lb < lmin) lmin = lb;
            if (le > lmax) lmax = le;
            if (lb < mmin) mmin = lb;
            if (le > mmax) mmax = le;
        }
        gc_mark_fbits = gc_minor_fbits;
        gc_mark_min = mmin;
        gc_mark_max = mmax;
        gc_mark_lmin = lmin;
        gc_mark_lmax = lmax;
        if (gc_young_large_len == 0 || gc_young_large_len < gc_young_large_cap || gc_young_large_len == gc_large_sorted_len) {
            gc_mark_large_arr = gc_young_large;
            gc_mark_large_len = gc_young_large_len;
        } else {
            gc_mark_large_arr = gc_large_sorted;
            gc_mark_large_len = gc_large_sorted_len;
        }
    } else {
        gc_mark_fbits = gc_flat_bits;
        gc_mark_min = gc_min_addr;
        gc_mark_max = gc_max_addr;
        gc_mark_lmin = gc_large_min;
        gc_mark_lmax = gc_large_max;
        gc_mark_large_arr = gc_large_sorted;
        gc_mark_large_len = gc_large_sorted_len;
    }
    gc_prepare_pq();
    gc_mark_overflow = 0;
    gc_mstack_len = 0;

    /* Phase 1: in minor GC, scan remembered old->young sources first (while scanned[] is pure pre-minor old) */
    if (!is_major) {
        gc_scan_ctx rctx;
        gc_init_scan_ctx(&rctx);
        if (rctx.span != 0u) gc_scan_remembered(&rctx);
    }
    /* Mark from saved registers, caller stack (above regs), and static/runtime roots */
    if (scan_stack && rt_gc_stack_base && regs_ptr) {
        gc_scan_range(regs_ptr, regs_size);
        uintptr_t base = rt_gc_stack_base;
        uintptr_t rlo = (uintptr_t)regs_ptr;
        uintptr_t rhi = rlo + regs_size;
        uintptr_t lo = rlo < base ? rhi : base;
        uintptr_t hi = rlo < base ? base : rlo;
        lo = (lo + sizeof(uintptr_t) - 1u) & ~(sizeof(uintptr_t) - 1u);
        hi = hi & ~(sizeof(uintptr_t) - 1u);
        if (hi > lo) gc_scan_range((const void *)lo, (size_t)(hi - lo));
    }
    gc_mark_runtime_roots();
    gc_drain_marks();

    /* Phase 2: detect unreachable finalizable objects (never finalize twice), queue and rescue them */
    if (gc_nfin > 0) {
        size_t qstart = gc_fin_qtail;
        size_t keep = 0;
        for (size_t i = 0; i < gc_nfin; i++) {
            rt_obj *o = gc_fin_list[i];
            if (rt_gc_is_marked(o)) {
                gc_fin_list[keep++] = o;
            } else {
                gc_enqueue_finalizer(o);
            }
        }
        gc_nfin = keep;
        if (gc_fin_qtail > qstart) {
            for (size_t i = qstart; i < gc_fin_qtail; i++) {
                gc_mark_ptr((uintptr_t)gc_fin_queue[i]);
            }
            gc_drain_marks();
        }
    }

    /* Phase 3: weak caches (before any dead blocks are freed or reused) */
    for (size_t i = 0; i < gc_nsweep_hooks; i++) {
        gc_sweep_hooks[i]();
    }

    /* Phase 4: sweep small pages and large objects */
    gc_cons_old_len = 0;
    gc_cons_large_len = 0;
    gc_dirty_pages_len = 0;
    gc_dirty_overflow = 0;
    gc_page *high_tail[GC_NPOOLS][GC_NCLASSES];
    gc_page *low_avail[GC_NPOOLS][GC_NCLASSES];
    for (int a = 0; a < GC_NPOOLS; a++) {
        for (int c = 0; c < GC_NCLASSES; c++) {
            gc_avail[a][c] = NULL;
            high_tail[a][c] = NULL;
            low_avail[a][c] = NULL;
        }
    }
    size_t live_bytes = 0;
    size_t freed_pages = 0;
    uintptr_t new_min = UINTPTR_MAX, new_max = 0;
    gc_page **pp = &gc_all_pages;
    while (*pp) {
        gc_page *p = *pp;
        size_t live;
        if (!is_major && !p->h.alloc_dirty) {
            live = p->h.live_count;
            p->h.on_queue = 0;
        } else {
            live = 0;
            size_t nwords = ((size_t)p->h.nslots + 63u) >> 6;
            if (!p->h.atomic) {
                p->h.on_queue = 0;
                for (size_t w = 0; w < nwords; w++) {
                    uint64_t m = p->h.bits[w].mark;
                    p->h.bits[w].alloc = m;
                    p->h.u.sc.scanned[w] = m;
                    if (m) live += gc_popcount64(m);
                }
                p->h.has_cons_old = (p->h.pool == 2 && live > 0) ? 1 : 0;
            } else {
                for (size_t w = 0; w < nwords; w++) {
                    gc_bit_pair *bp = gc_page_bp(p, w);
                    uint64_t m = bp->mark;
                    bp->alloc = m;
                    if (m) live += gc_popcount64(m);
                }
            }
            p->h.live_count = (uint16_t)live;
            p->h.alloc_dirty = 0;
            p->h.dirty_cards = 0;
            p->h.on_rem = 0;
        }
        if (live == 0) {
            *pp = p->h.next_all;
            gc_npages--;
            freed_pages++;
            if (gc_flat_complete) {
                uintptr_t foff = (uintptr_t)p - gc_flat_base;
                if (foff < gc_flat_span) {
                    size_t pg = (size_t)(foff >> GC_PAGE_SHIFT);
                    gc_flat_bits[pg >> 6] &= ~((uint64_t)1 << (pg & 63u));
                }
            }
            free(p);
        } else {
            p->h.has_old = 1;
            if (p->h.has_cons_old) gc_cons_old_push(p);
            live_bytes += live * p->h.slot_size;
            if ((uintptr_t)p->h.base < new_min) new_min = (uintptr_t)p->h.base;
            if ((uintptr_t)p->h.end > new_max) new_max = (uintptr_t)p->h.end;
            if (live < p->h.nslots) {
                uint8_t a = p->h.pool, c = p->h.cls_idx;
                if (live * 2u >= p->h.nslots) {
                    p->h.next_avail = gc_avail[a][c];
                    gc_avail[a][c] = p;
                    if (!high_tail[a][c]) high_tail[a][c] = p;
                } else {
                    p->h.next_avail = low_avail[a][c];
                    low_avail[a][c] = p;
                }
            } else {
                p->h.next_avail = NULL;
            }
            pp = &p->h.next_all;
        }
    }
    for (int a = 0; a < GC_NPOOLS; a++) {
        for (int c = 0; c < GC_NCLASSES; c++) {
            if (high_tail[a][c]) high_tail[a][c]->h.next_avail = low_avail[a][c];
            else gc_avail[a][c] = low_avail[a][c];
        }
    }
    if (freed_pages > 0) gc_pdir_rebuild(64);

    uintptr_t new_lmin = UINTPTR_MAX, new_lmax = 0;
    size_t freed_large = 0;
    gc_large **lp = &gc_large_list;
    while (*lp) {
        gc_large *l = *lp;
        if (!l->h.mark) {
            *lp = l->h.next;
            gc_nlarge--;
            freed_large++;
            free(l);
        } else {
            l->h.dirty_cards = 0;
            if (!l->h.atomic && l->h.kind == RT_GCK_CONSERVATIVE) gc_cons_large_push(l);
            live_bytes += l->h.size;
            uintptr_t base = (uintptr_t)(l + 1);
            uintptr_t end = base + l->h.size;
            if (base < new_lmin) new_lmin = base;
            if (end > new_lmax) new_lmax = end;
            if (base < new_min) new_min = base;
            if (end > new_max) new_max = end;
            lp = &l->h.next;
        }
    }
    gc_large_min = new_lmin;
    gc_large_max = new_lmax;
    gc_min_addr = new_min;
    gc_max_addr = new_max;
    gc_live_bytes = live_bytes;
    gc_alloc_since_gc = 0;
    if (is_major) {
        gc_minor_count = 0;
        size_t mth = live_bytes + (live_bytes >> 1);
        if (mth < GC_MAJOR_MIN_THRESHOLD) mth = GC_MAJOR_MIN_THRESHOLD;
        gc_major_threshold = mth;
    } else {
        gc_minor_count++;
    }
    size_t minor_th = live_bytes >> 1;
    if (minor_th < GC_MINOR_MIN_THRESHOLD) minor_th = GC_MINOR_MIN_THRESHOLD;
    if (minor_th > GC_MINOR_MAX_THRESHOLD) minor_th = GC_MINOR_MAX_THRESHOLD;
    gc_threshold = minor_th;
    if (freed_large > 0) {
        gc_large_need_sort = 1;
        gc_prepare_large_sorted(0);
    }
    rt_gc_gen_active = 1;
    gc_collecting = 0;

    /* Phase 5: run queued finalizers outside the collecting lock */
    if (run_finalizers) gc_drain_finalizers();
}

static void (*volatile gc_collect_body_fn)(int, int, int, const void *, size_t) = gc_collect_body;

/* Invoked through a volatile function pointer so -O2 cannot inline it into callers.
 * Its tiny frame captures all live callee-saved registers into `regs`, and `gc_collect_body`
 * scans `regs` plus only the caller stack above `regs` — never dead scratch slots inside
 * `gc_collect_body` itself. */
static void gc_collect_entry(int scan_stack, int run_finalizers, int force_major)
{
    if (gc_collecting) return;
    if (scan_stack && rt_gc_stack_base) {
        jmp_buf regs;
        memset(&regs, 0, sizeof regs);
        if (setjmp(regs) != 0) return;
        gc_collect_body_fn(1, run_finalizers, force_major, &regs, sizeof regs);
    } else {
        gc_collect_body_fn(0, run_finalizers, force_major, NULL, 0);
    }
}

static void (*volatile gc_collect_internal)(int, int, int) = gc_collect_entry;

void rt_gc_collect(void)
{
    gc_collect_internal(1, 1, 1);
}

static void rt_gc_shutdown(void)
{
    if (gc_nfin == 0 && gc_fin_qhead >= gc_fin_qtail) return;
    /* First collect unreachable objects (stack is back at main) and run their __del__. */
    gc_collect_internal(0, 1, 1);
    /* Then run __del__ once on any remaining unfinalized objects (e.g. still held by module globals),
     * bounded to the objects present before shutdown so infinite creation in __del__ cannot loop. */
    if (gc_nfin > 0) {
        size_t n = gc_nfin;
        for (size_t i = 0; i < n; i++) gc_enqueue_finalizer(gc_fin_list[i]);
        gc_nfin = 0;
        gc_drain_finalizers();
    }
}

/* ---------- allocation ---------- */

static void gc_adopt_page(gc_page *p, gc_bin *b)
{
    void *fl = NULL;
    size_t free_slots = 0;
    if (p->h.bump_used > 0) {
        size_t nwords = ((size_t)p->h.bump_used + 63u) >> 6;
        for (size_t w = 0; w < nwords; w++) {
            uint64_t mask = (w * 64u + 64u <= p->h.bump_used)
                ? ~0ULL
                : (((uint64_t)1 << (p->h.bump_used & 63u)) - 1u);
            gc_bit_pair *bp = gc_page_bp(p, w);
            uint64_t free_w = (~bp->alloc) & mask;
            while (free_w) {
                unsigned bit = gc_ctz64(free_w);
                free_w &= free_w - 1;
                size_t idx = (w << 6) + bit;
                char *slot = p->h.base + idx * p->h.slot_size;
                *(void **)slot = fl;
                fl = slot;
                free_slots++;
            }
            bp->alloc |= mask;
        }
    }
    b->cur_page = p;
    b->fl = fl;
    b->bump_cur = p->h.base + (size_t)p->h.bump_used * p->h.slot_size;
    b->bump_end = p->h.base + (size_t)p->h.nslots * p->h.slot_size;
    gc_dirty_page_push(p);
    gc_alloc_since_gc += (free_slots + (size_t)(p->h.nslots - p->h.bump_used)) * p->h.slot_size;
}

static gc_page *gc_new_page(size_t cls_idx, int pool)
{
    int atomic = (pool == 1);
    gc_page *p = aligned_alloc(GC_PAGE_TOTAL, GC_PAGE_TOTAL);
    if (!p) {
        if (!gc_collecting && rt_gc_stack_base) {
            gc_collect_internal(1, 1, 1);
            p = aligned_alloc(GC_PAGE_TOTAL, GC_PAGE_TOTAL);
        }
        if (!p) rt_fail("MemoryError", "");
    }
    if (atomic) memset(&p->h, 0, sizeof p->h);
    else memset(p, 0, sizeof *p);
    uint16_t slot_sz = gc_class_size[cls_idx];
    char *base = (char *)p + GC_PAGE_BASE_OFF;
    size_t avail = (size_t)((p->raw + sizeof p->raw) - base);
    uint16_t nslots = (uint16_t)(avail / slot_sz);
    uint32_t slot8 = (uint32_t)(slot_sz >> 3);
    p->h.base = base;
    p->h.end = base + (size_t)nslots * slot_sz;
    p->h.end_off = (uint16_t)(GC_PAGE_BASE_OFF + (size_t)nslots * slot_sz);
    p->h.slot_size = slot_sz;
    p->h.nslots = nslots;
    p->h.inv_slot8 = (uint32_t)((((uint64_t)1 << 24) + slot8 - 1u) / slot8);
    p->h.cls_idx = (uint8_t)cls_idx;
    p->h.atomic = (uint8_t)atomic;
    p->h.pool = (uint8_t)pool;
    p->h.uniform_kind = (pool == 2) ? RT_GCK_CONSERVATIVE : 0xFEu;
    gc_dirty_page_push(p);
    p->h.next_all = gc_all_pages;
    gc_all_pages = p;
    gc_npages++;
    if ((uintptr_t)p->h.base < gc_min_addr) gc_min_addr = (uintptr_t)p->h.base;
    if ((uintptr_t)p->h.end > gc_max_addr) gc_max_addr = (uintptr_t)p->h.end;
    gc_pdir_register(p);
    gc_young_page_push(p);
    return p;
}

static inline void gc_zero_slot(void *p, size_t c)
{
    uint64_t *q = (uint64_t *)p;
    switch (c) {
    case 1: q[0] = 0; q[1] = 0; return;
    case 2: q[0] = 0; q[1] = 0; q[2] = 0; q[3] = 0; return;
    case 3: q[0] = 0; q[1] = 0; q[2] = 0; q[3] = 0; q[4] = 0; q[5] = 0; return;
    case 4: q[0] = 0; q[1] = 0; q[2] = 0; q[3] = 0; q[4] = 0; q[5] = 0; q[6] = 0; q[7] = 0; return;
    default: memset(p, 0, gc_class_size[c]); return;
    }
}

static void *gc_refill(size_t cls_idx, int pool, int zero, uint8_t kind)
{
    if (!rt_gc_shutdown_hook) rt_gc_shutdown_hook = rt_gc_shutdown;
    gc_bin *b = &gc_bins[pool][cls_idx];
    if (b->cur_page) {
        gc_page *old = b->cur_page;
        for (uint16_t idx = old->h.bump_used; idx < old->h.nslots; idx++) {
            gc_page_bp(old, idx >> 6)->alloc |= ((uint64_t)1 << (idx & 63));
        }
        old->h.bump_used = old->h.nslots;
        b->cur_page = NULL;
        b->fl = NULL;
        b->bump_cur = NULL;
        b->bump_end = NULL;
    }
    if (!gc_collecting && rt_gc_stack_base && gc_alloc_since_gc >= gc_threshold) {
        gc_collect_internal(1, 1, 0);
    }
    gc_page *p = gc_avail[pool][cls_idx];
    if (p) {
        gc_avail[pool][cls_idx] = p->h.next_avail;
        p->h.next_avail = NULL;
        gc_adopt_page(p, b);
    } else {
        p = gc_new_page(cls_idx, pool);
        b->cur_page = p;
        b->fl = NULL;
        b->bump_cur = p->h.base;
        b->bump_end = p->h.end;
        gc_alloc_since_gc += (size_t)p->h.nslots * p->h.slot_size;
    }
    if (b->fl) {
        void *r = b->fl;
        b->fl = *(void **)r;
        if (pool != 1) {
            if (zero) gc_zero_slot(r, cls_idx);
            if (pool == 0) gc_set_slot_kind(b->cur_page, r, kind);
        }
        return r;
    }
    void *r = b->bump_cur;
    b->bump_cur += gc_class_size[cls_idx];
    if (pool == 0) gc_set_slot_kind(b->cur_page, r, kind);
    return r;
}

static void *gc_alloc_large(size_t n, int atomic, uint8_t kind)
{
    if (!rt_gc_shutdown_hook) rt_gc_shutdown_hook = rt_gc_shutdown;
    if (n > SIZE_MAX - sizeof(gc_large)) rt_fail("MemoryError", "");
    /* Round medium-large total size (<= 256 KB) to exact powers of two so OS malloc
     * reuses freed blocks cleanly without internal rounding waste or fragmentation. */
    size_t total = sizeof(gc_large) + n;
    if (total <= ((size_t)256 << 10)) {
        size_t r = 4096u;
        while (r < total) r <<= 1;
        total = r;
    }
    size_t alloc_n = total - sizeof(gc_large);
    if (!gc_collecting && rt_gc_stack_base && gc_alloc_since_gc > 0 && gc_alloc_since_gc + alloc_n >= gc_threshold) {
        gc_collect_internal(1, 1, 0);
    }
    gc_large *l = atomic ? malloc(total) : calloc(1, total);
    if (!l) {
        if (!gc_collecting && rt_gc_stack_base) {
            gc_collect_internal(1, 1, 1);
            l = atomic ? malloc(total) : calloc(1, total);
        }
        if (!l) rt_fail("MemoryError", "");
    }
    l->h.next = gc_large_list;
    l->h.size = alloc_n;
    l->h.dirty_cards = 0;
    l->h.atomic = (uint8_t)atomic;
    l->h.mark = 0;
    l->h.kind = kind;
    uint8_t cshift = 8;
    while (cshift < 24 && alloc_n > ((size_t)64 << cshift)) cshift++;
    l->h.cshift = cshift;
    gc_large_list = l;
    gc_nlarge++;
    gc_large_need_sort = 1;
    uintptr_t base = (uintptr_t)(l + 1);
    uintptr_t end = base + alloc_n;
    if (base < gc_large_min) gc_large_min = base;
    if (end > gc_large_max) gc_large_max = end;
    if (base < gc_min_addr) gc_min_addr = base;
    if (end > gc_max_addr) gc_max_addr = end;
    gc_alloc_since_gc += alloc_n;
    if (alloc_n >= gc_threshold) {
        size_t bump = gc_threshold < GC_MIN_THRESHOLD ? GC_MIN_THRESHOLD : gc_threshold;
        gc_threshold = alloc_n + bump;
    }
    return (void *)(l + 1);
}

void *rt_alloc(size_t n)
{
    if (n <= GC_SMALL_MAX) {
        size_t c = gc_size_class(n, 0);
        gc_bin *b = &gc_bins[2][c];
        void *p = b->fl;
        if (p) {
            b->fl = *(void **)p;
            gc_zero_slot(p, c);
            return p;
        }
        if (b->bump_cur < b->bump_end) {
            p = b->bump_cur;
            b->bump_cur += gc_class_size[c];
            return p;
        }
        return gc_refill(c, 2, 1, RT_GCK_CONSERVATIVE);
    }
    return gc_alloc_large(n, 0, RT_GCK_CONSERVATIVE);
}

void *rt_alloc_uninit(size_t n)
{
    if (n <= GC_SMALL_MAX) {
        size_t c = gc_size_class(n, 0);
        gc_bin *b = &gc_bins[2][c];
        void *p = b->fl;
        if (p) {
            b->fl = *(void **)p;
            return p;
        }
        if (b->bump_cur < b->bump_end) {
            p = b->bump_cur;
            b->bump_cur += gc_class_size[c];
            return p;
        }
        return gc_refill(c, 2, 0, RT_GCK_CONSERVATIVE);
    }
    return gc_alloc_large(n, 0, RT_GCK_CONSERVATIVE);
}

void *rt_alloc_kind(size_t n, uint8_t kind)
{
    if (kind == RT_GCK_CONSERVATIVE) return rt_alloc(n);
    if (n <= GC_SMALL_MAX) {
        size_t c = gc_size_class(n, 0);
        gc_bin *b = &gc_bins[0][c];
        void *p = b->fl;
        if (p) {
            b->fl = *(void **)p;
            gc_zero_slot(p, c);
            gc_set_slot_kind(b->cur_page, p, kind);
            return p;
        }
        if (b->bump_cur < b->bump_end) {
            p = b->bump_cur;
            b->bump_cur += gc_class_size[c];
            gc_set_slot_kind(b->cur_page, p, kind);
            return p;
        }
        return gc_refill(c, 0, 1, kind);
    }
    return gc_alloc_large(n, 0, kind);
}

void *rt_alloc_kind_uninit(size_t n, uint8_t kind)
{
    if (kind == RT_GCK_CONSERVATIVE) return rt_alloc_uninit(n);
    if (n <= GC_SMALL_MAX) {
        size_t c = gc_size_class(n, 0);
        gc_bin *b = &gc_bins[0][c];
        void *p = b->fl;
        if (p) {
            b->fl = *(void **)p;
            gc_set_slot_kind(b->cur_page, p, kind);
            return p;
        }
        if (b->bump_cur < b->bump_end) {
            p = b->bump_cur;
            b->bump_cur += gc_class_size[c];
            gc_set_slot_kind(b->cur_page, p, kind);
            return p;
        }
        return gc_refill(c, 0, 0, kind);
    }
    return gc_alloc_large(n, 0, kind);
}

void *rt_alloc_atomic(size_t n)
{
    if (n <= GC_SMALL_MAX) {
        size_t c = gc_size_class(n, 1);
        gc_bin *b = &gc_bins[1][c];
        void *p = b->fl;
        if (p) {
            b->fl = *(void **)p;
            return p;
        }
        if (b->bump_cur < b->bump_end) {
            p = b->bump_cur;
            b->bump_cur += gc_class_size[c];
            return p;
        }
        return gc_refill(c, 1, 0, 0);
    }
    return gc_alloc_large(n, 1, 0);
}