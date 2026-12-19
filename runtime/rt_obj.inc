/* canopy runtime, part 5: interned names, classes, instances, attributes by name, function values, calls, the globals table
 * (docs/DESIGN.md M2.3, M2.6, M2.8; data layouts in rt.h). Included by rt.c after rt_val.inc. */

/* ---------- interned names ---------- */

static const rt_name **name_tab;
static int64_t name_cap, name_len;

static uint64_t name_hash(const char *p, int64_t n)
{
    uint64_t h = 1469598103934665603ULL;
    for (int64_t i = 0; i < n; i++) h = (h ^ (unsigned char)p[i]) * 1099511628211ULL;
    return h ^ (h >> 29);
}

static void name_grow(void)
{
    int64_t ncap = name_cap ? name_cap * 2 : 128;
    const rt_name **nt = rt_alloc_kind((size_t)ncap * sizeof *nt, RT_GCK_PTRS);
    for (int64_t i = 0; i < name_cap; i++) {
        const rt_name *n = name_tab[i];
        if (!n) continue;
        uint64_t j = name_hash(n->s.p, n->s.len) & (uint64_t)(ncap - 1);
        while (nt[j]) j = (j + 1) & (uint64_t)(ncap - 1);
        nt[j] = n;
    }
    name_tab = nt;
    name_cap = ncap;
}

static bool obj_roots_done;
static void obj_roots_init(void);
static void rt_obj_run_finalizer(rt_obj *o);

const rt_name *rt_name_intern(rt_str s)
{
    if (!obj_roots_done) obj_roots_init();
    if ((name_len + 1) * 2 > name_cap) name_grow();
    uint64_t mask = (uint64_t)(name_cap - 1), j = name_hash(s.p, s.len) & mask;
    while (name_tab[j]) {
        const rt_name *n = name_tab[j];
        if (n->s.len == s.len && (s.len == 0 || memcmp(n->s.p, s.p, (size_t)s.len) == 0)) return n;
        j = (j + 1) & mask;
    }
    rt_name *n = rt_alloc_kind(sizeof *n, RT_GCK_PTR0);
    char *p = rt_alloc_atomic((size_t)s.len + 1);
    if (s.len) memcpy(p, s.p, (size_t)s.len);
    p[s.len] = 0;
    n->s = (rt_str){ p, s.len };
    rt_gc_wb(n);
    n->id = name_len++;
    n->py_hash = str_py_hash(n->s);
    n->dict_hash = mix64((uint64_t)n->py_hash);
    n->flags = (s.len >= 4 && p[0] == '_' && p[1] == '_' && p[s.len - 2] == '_' && p[s.len - 1] == '_') ? RT_NMF_DUNDER : 0u;
    n->wk = RT_WK_NONE;
    n->bm = 0;
    name_tab[j] = n;
    rt_gc_wb(&name_tab[j]);
    return n;
}

const rt_name *rt_wk_names[RT_WK_COUNT];
bool rt_wk_inited;

static void rt_wk_reg(int k, const char *s, uint32_t extra_flags)
{
    rt_name *nm = (rt_name *)rt_name_c(s);
    nm->wk = (uint16_t)k;
    nm->flags |= extra_flags;
    rt_wk_names[k] = nm;
}

void rt_wk_init(void)
{
    if (rt_wk_inited) return;
    rt_wk_inited = true;
    if (!obj_roots_done) obj_roots_init();
    rt_wk_reg(RT_WK_SET, "__set__", 0u);
    rt_wk_reg(RT_WK_DELETE, "__delete__", 0u);
    rt_wk_reg(RT_WK_GET, "__get__", 0u);
    rt_wk_reg(RT_WK_DICT, "__dict__", RT_NMF_CLS_TAIL);
    rt_wk_reg(RT_WK_CLASS, "__class__", RT_NMF_CLS_TAIL);
    rt_wk_reg(RT_WK_GETATTR, "__getattr__", 0u);
    rt_wk_reg(RT_WK_GETATTRIBUTE, "__getattribute__", RT_NMF_CLS_BUILTIN);
    rt_wk_reg(RT_WK_SETATTR, "__setattr__", RT_NMF_CLS_BUILTIN);
    rt_wk_reg(RT_WK_DELATTR, "__delattr__", RT_NMF_CLS_BUILTIN);
    rt_wk_reg(RT_WK_HASH, "__hash__", RT_NMF_CLS_BUILTIN);
    rt_wk_reg(RT_WK_EQ, "__eq__", RT_NMF_CLS_BUILTIN);
    rt_wk_reg(RT_WK_NE, "__ne__", RT_NMF_CLS_BUILTIN);
    rt_wk_reg(RT_WK_LT, "__lt__", RT_NMF_CLS_BUILTIN);
    rt_wk_reg(RT_WK_LE, "__le__", RT_NMF_CLS_BUILTIN);
    rt_wk_reg(RT_WK_GT, "__gt__", RT_NMF_CLS_BUILTIN);
    rt_wk_reg(RT_WK_GE, "__ge__", RT_NMF_CLS_BUILTIN);
    rt_wk_reg(RT_WK_CALL, "__call__", RT_NMF_CLS_BUILTIN);
    rt_wk_reg(RT_WK_INIT, "__init__", RT_NMF_CLS_BUILTIN);
    rt_wk_reg(RT_WK_NEW, "__new__", RT_NMF_CLS_BUILTIN);
    rt_wk_reg(RT_WK_DEL, "__del__", 0u);
    rt_wk_reg(RT_WK_SLOTS, "__slots__", 0u);
    rt_wk_reg(RT_WK_MRO, "__mro__", RT_NMF_CLS_TAIL);
    rt_wk_reg(RT_WK_BASES, "__bases__", RT_NMF_CLS_TAIL);
    rt_wk_reg(RT_WK_NAME, "__name__", RT_NMF_CLS_TAIL);
    rt_wk_reg(RT_WK_QUALNAME, "__qualname__", RT_NMF_CLS_TAIL);
    rt_wk_reg(RT_WK_MODULE, "__module__", RT_NMF_CLS_TAIL);
    rt_wk_reg(RT_WK_DOC, "__doc__", RT_NMF_CLS_TAIL);
    rt_wk_reg(RT_WK_ANNOTATIONS, "__annotations__", 0u);
    rt_wk_reg(RT_WK_PREPARE, "__prepare__", RT_NMF_CLS_BUILTIN);
    rt_wk_reg(RT_WK_SUBCLASSHOOK, "__subclasshook__", RT_NMF_CLS_BUILTIN);
    rt_wk_reg(RT_WK_INIT_SUBCLASS, "__init_subclass__", RT_NMF_CLS_BUILTIN);
    rt_wk_reg(RT_WK_CLASS_GETITEM, "__class_getitem__", 0u);
    rt_wk_reg(RT_WK_SET_NAME, "__set_name__", 0u);
    rt_wk_reg(RT_WK_ITER, "__iter__", 0u);
    rt_wk_reg(RT_WK_NEXT, "__next__", 0u);
    rt_wk_reg(RT_WK_GETITEM, "__getitem__", 0u);
    rt_wk_reg(RT_WK_MISSING, "__missing__", 0u);
    rt_wk_reg(RT_WK_LEN, "__len__", 0u);
    rt_wk_reg(RT_WK_REPR, "__repr__", RT_NMF_CLS_BUILTIN);
    rt_wk_reg(RT_WK_STR, "__str__", RT_NMF_CLS_BUILTIN);
    rt_wk_reg(RT_WK_FORMAT, "__format__", RT_NMF_CLS_BUILTIN);
    rt_wk_reg(RT_WK_REDUCE, "__reduce__", RT_NMF_CLS_BUILTIN);
    rt_wk_reg(RT_WK_REDUCE_EX, "__reduce_ex__", RT_NMF_CLS_BUILTIN);
    rt_wk_reg(RT_WK_DIR, "__dir__", RT_NMF_CLS_BUILTIN);
    rt_wk_reg(RT_WK_GETSTATE, "__getstate__", RT_NMF_CLS_BUILTIN);
    rt_wk_reg(RT_WK_SIZEOF, "__sizeof__", RT_NMF_CLS_BUILTIN);
    rt_wk_reg(RT_WK_ISABSTRACTMETHOD, "__isabstractmethod__", 0u);
    rt_wk_reg(RT_WK_SELF, "__self__", 0u);
    rt_wk_reg(RT_WK_FUNC, "__func__", 0u);
    rt_wk_reg(RT_WK_THISCLASS, "__thisclass__", 0u);
    rt_wk_reg(RT_WK_SELF_CLASS, "__self_class__", 0u);
    rt_wk_reg(RT_WK_DEFAULTS, "__defaults__", 0u);
    rt_wk_reg(RT_WK_CODE, "__code__", 0u);
    rt_wk_reg(RT_WK_WEAKREF, "__weakref__", 0u);
    rt_wk_reg(RT_WK_MATCH_ARGS, "__match_args__", 0u);
    rt_wk_reg(RT_WK_MRO_METHOD, "mro", RT_NMF_CLS_TAIL);
    rt_wk_reg(RT_WK_FROMKEYS, "fromkeys", 0u);
    rt_wk_reg(RT_WK_MAKETRANS, "maketrans", RT_NMF_BUILTIN_CLS_ATTR);
    rt_wk_reg(RT_WK_FROM_BYTES, "from_bytes", RT_NMF_BUILTIN_CLS_ATTR);
    rt_wk_reg(RT_WK_FROMHEX, "fromhex", RT_NMF_BUILTIN_CLS_ATTR);
    rt_wk_reg(RT_WK_INSTANCECHECK, "__instancecheck__", 0u);
    rt_wk_reg(RT_WK_SUBCLASSCHECK, "__subclasscheck__", 0u);
    rt_wk_reg(RT_WK_INDEX, "__index__", 0u);
    rt_wk_reg(RT_WK_BOOL, "__bool__", 0u);
    rt_wk_reg(RT_WK_INT, "__int__", 0u);
    rt_wk_reg(RT_WK_FLOAT, "__float__", 0u);
    rt_wk_reg(RT_WK_BYTES, "__bytes__", 0u);
    rt_wk_reg(RT_WK_SETITEM, "__setitem__", 0u);
    rt_wk_reg(RT_WK_DELITEM, "__delitem__", 0u);
    rt_wk_reg(RT_WK_CONTAINS, "__contains__", 0u);
    rt_wk_reg(RT_WK_REVERSED, "__reversed__", 0u);
    rt_wk_reg(RT_WK_ADD, "__add__", 0u);
    rt_wk_reg(RT_WK_RADD, "__radd__", 0u);
    rt_wk_reg(RT_WK_IADD, "__iadd__", 0u);
    rt_wk_reg(RT_WK_SUB, "__sub__", 0u);
    rt_wk_reg(RT_WK_RSUB, "__rsub__", 0u);
    rt_wk_reg(RT_WK_MUL, "__mul__", 0u);
    rt_wk_reg(RT_WK_RMUL, "__rmul__", 0u);
    rt_wk_reg(RT_WK_TRUEDIV, "__truediv__", 0u);
    rt_wk_reg(RT_WK_RTRUEDIV, "__rtruediv__", 0u);
    rt_wk_reg(RT_WK_FLOORDIV, "__floordiv__", 0u);
    rt_wk_reg(RT_WK_RFLOORDIV, "__rfloordiv__", 0u);
    rt_wk_reg(RT_WK_MOD, "__mod__", 0u);
    rt_wk_reg(RT_WK_RMOD, "__rmod__", 0u);
    rt_wk_reg(RT_WK_DIVMOD, "__divmod__", 0u);
    rt_wk_reg(RT_WK_RDIVMOD, "__rdivmod__", 0u);
    rt_wk_reg(RT_WK_POW, "__pow__", 0u);
    rt_wk_reg(RT_WK_RPOW, "__rpow__", 0u);
    rt_wk_reg(RT_WK_LSHIFT, "__lshift__", 0u);
    rt_wk_reg(RT_WK_RLSHIFT, "__rlshift__", 0u);
    rt_wk_reg(RT_WK_RSHIFT, "__rshift__", 0u);
    rt_wk_reg(RT_WK_RRSHIFT, "__rrshift__", 0u);
    rt_wk_reg(RT_WK_AND, "__and__", 0u);
    rt_wk_reg(RT_WK_RAND, "__rand__", 0u);
    rt_wk_reg(RT_WK_OR, "__or__", 0u);
    rt_wk_reg(RT_WK_ROR, "__ror__", 0u);
    rt_wk_reg(RT_WK_XOR, "__xor__", 0u);
    rt_wk_reg(RT_WK_RXOR, "__rxor__", 0u);
    rt_wk_reg(RT_WK_MATMUL, "__matmul__", 0u);
    rt_wk_reg(RT_WK_RMATMUL, "__rmatmul__", 0u);
    rt_wk_reg(RT_WK_IMATMUL, "__imatmul__", 0u);
    rt_wk_reg(RT_WK_NEG, "__neg__", 0u);
    rt_wk_reg(RT_WK_POS, "__pos__", 0u);
    rt_wk_reg(RT_WK_INVERT, "__invert__", 0u);
    rt_wk_reg(RT_WK_ABS, "__abs__", 0u);
    rt_wk_reg(RT_WK_KEYS, "keys", 0u);
    rt_wk_reg(RT_WK_SORT, "sort", 0u);
    rt_wk_reg(RT_WK_UPDATE, "update", 0u);
}

const rt_name *rt_name_c(const char *s) { return rt_name_intern((rt_str){ s, (int64_t)strlen(s) }); }

const rt_name *rt_name_of_val(rt_val v)
{
    if (v.tag != RT_T_STR) rt_fail_fmt("TypeError", "attribute name must be string, not '%s'", tag_name(v));
    return rt_name_intern(*v.v.s);
}

/* ---------- name -> value tables (instance extra tables, class extra tables, function attributes) ---------- */

const rt_name ntab_tomb = { { { { "", 0 }, -1 } }, -1, 0, 0, 0, 0 };
static ntab_ent ntab_dscratch;                                      /* what ntab_find answers for a table in dict mode: a copy, valid until the next call */
static rt_val ntab_key(const rt_name *n) { rt_val k = { RT_T_STR, { 0 } }; k.v.s = &n->s; return k; }   /* names are never freed: the key can point into one */

static uint64_t ntab_hash(const rt_name *n) { return ((uint64_t)n->id * 0x9E3779B97F4A7C15ULL) >> 32; }

ntab_ent *ntab_find(const ntab *t, const rt_name *n)
{
    if (t && t->dict) {
        rt_val v;
        if (!dict_lookup_name(t->dict, n, &v)) return NULL;
        ntab_dscratch.name = n;
        ntab_dscratch.v = v;
        return &ntab_dscratch;
    }
    if (!t || !t->cap) return NULL;
    uint64_t mask = (uint64_t)t->cap - 1, i = ntab_hash(n) & mask;
    for (;;) {
        ntab_ent *e = &t->ent[i];
        if (!e->name) return NULL;
        if (e->name == n) return e;
        i = (i + 1) & mask;
    }
}

static void ntab_insert_raw(ntab *t, const rt_name *n, rt_val v, int64_t seq)
{
    uint64_t mask = (uint64_t)t->cap - 1, i = ntab_hash(n) & mask;
    while (t->ent[i].name) i = (i + 1) & mask;
    t->ent[i].name = n;
    t->ent[i].v = v;
    t->ent[i].seq = seq;
    t->used++;
    rt_gc_wb(&t->ent[i]);
}

static void ntab_rehash(ntab *t)
{
    int64_t ncap = 4;
    while (ncap < (t->live + 2) * 2) ncap <<= 1;
    ntab_ent *old = t->ent;
    int64_t ocap = t->cap;
    t->ent = rt_alloc_kind((size_t)ncap * sizeof(ntab_ent), RT_GCK_NTAB_ENT);
    t->cap = ncap;
    t->used = 0;
    rt_gc_wb(t);
    for (int64_t i = 0; i < ocap; i++) if (old[i].name && old[i].name != &ntab_tomb) ntab_insert_raw(t, old[i].name, old[i].v, old[i].seq);
}

void ntab_put(ntab **tp, const rt_name *n, rt_val v)
{
    ntab *t = *tp;
    if (!t) {
        t = rt_alloc_kind(sizeof *t, RT_GCK_NTAB);
        *tp = t;
        rt_gc_wb(tp);
    }
    if (t->dict) { dict_set_name(t->dict, n, v); return; }
    ntab_ent *e = ntab_find(t, n);
    if (e) { e->v = v; rt_gc_wb_val(e, v); return; }
    if ((t->used + 1) * 3 > t->cap * 2) ntab_rehash(t);
    ntab_insert_raw(t, n, v, t->next++);
    t->live++;
}

static bool ntab_del(ntab *t, const rt_name *n)
{
    if (t && t->dict) {
        return dict_delete_name(t->dict, n);
    }
    ntab_ent *e = ntab_find(t, n);
    if (!e) return false;
    e->name = &ntab_tomb;
    t->live--;
    return true;
}

/* ---------- classes and instances ---------- */

int cls_live;                                                          /* rt_cls.inc: set by the first class made at run time */
int abc_live;                                                          /* rt_core_abc.inc: _abc_init has run */
static bool descr_isabstract(rt_val d, rt_val *out);                          /* rt_descr.inc: property / classmethod / staticmethod `__isabstractmethod__` */
rt_list *cls_created;                                                  /* rt_cls.inc: every class made at run time, in creation order */

/* ---------- versioned MRO attribute lookup cache (plain ISO C11, GC-safe via sweep-hook clear) ---------- */
#define MRO_CACHE_BITS 14u
#define MRO_CACHE_SZ   (1u << MRO_CACHE_BITS)
#define MRO_CACHE_MASK (MRO_CACHE_SZ - 1u)
enum { MRO_MODE_OBJ = 0, MRO_MODE_CLASS = 1, MRO_MODE_METHOD = 2, MRO_MODE_HASH = 3 };
enum { MRO_RES_MISS = 0, MRO_RES_DATA_DESCR = 1, MRO_RES_NONDATA = 2 };
enum { MRO_HASH_IDENTITY = 0, MRO_HASH_UNHASHABLE = 1, MRO_HASH_CUSTOM = 2 };
typedef struct {
    uint64_t epoch;
    const rt_class *cls;
    const rt_name *name;
    rt_val val;
    uint8_t mode;
    uint8_t res;
} mro_cache_ent;
uint64_t rt_mro_epoch = 1;
#define mro_epoch rt_mro_epoch
static mro_cache_ent mro_cache[MRO_CACHE_SZ];
static int getattribute_mutated = 0;
static int getattr_mutated = 0;
static int setattr_mutated = 0;

void rt_mro_cache_invalidate(void) { mro_epoch++; }

static void mro_cache_gc_clear(void)
{
    mro_epoch++;
    memset(mro_cache, 0, sizeof mro_cache);
}

static inline uint32_t mro_cache_slot(const rt_class *c, const rt_name *n, uint8_t mode)
{
    uint64_t h = (((uint64_t)(uintptr_t)c >> 4) * 0x9E3779B97F4A7C15ULL)
               ^ ((uint64_t)n->id * 0xBF58476D1CE4E5B9ULL)
               ^ ((uint64_t)mode * 0x94D049BB133111EBULL);
    return (uint32_t)((h ^ (h >> 32)) & MRO_CACHE_MASK);
}

/* The C3 linearisation of c (CPython's type.mro): c, then the merge of the bases' mros and the list of bases. */
static void class_compute_mro(rt_class *c)
{
    int32_t nb = c->nbases, total = 1;
    for (int32_t i = 0; i < nb; i++) total += c->bases[i]->nmro;
    rt_class **out = rt_alloc_kind((size_t)(total + 1) * sizeof *out, RT_GCK_PTRS);
    int32_t n = 0;
    out[n++] = c;
    if (nb == 1) {
        for (int32_t i = 0; i < c->bases[0]->nmro; i++) out[n++] = c->bases[0]->mro[i];
    } else if (nb > 1) {
        for (int32_t i = 0; i < nb; i++)
            for (int32_t j = i + 1; j < nb; j++)
                if (c->bases[i] == c->bases[j]) rt_fail_fmt("TypeError", "duplicate base class %s", c->bases[i]->name);
        int32_t nl = nb + 1;
        rt_class ***lists = rt_alloc((size_t)nl * sizeof *lists);
        int32_t *len = rt_alloc_atomic((size_t)nl * sizeof *len), *pos = rt_alloc_atomic((size_t)nl * sizeof *pos);
        for (int32_t i = 0; i < nb; i++) { lists[i] = c->bases[i]->mro; len[i] = c->bases[i]->nmro; pos[i] = 0; }
        lists[nb] = rt_alloc((size_t)nb * sizeof(rt_class *));
        for (int32_t i = 0; i < nb; i++) lists[nb][i] = c->bases[i];
        len[nb] = nb;
        pos[nb] = 0;
        for (;;) {
            bool any = false;
            rt_class *cand = NULL;
            for (int32_t i = 0; i < nl && !cand; i++) {
                if (pos[i] >= len[i]) continue;
                any = true;
                rt_class *h = lists[i][pos[i]];
                bool bad = false;
                for (int32_t j = 0; j < nl && !bad; j++)
                    for (int32_t k = pos[j] + 1; k < len[j]; k++) if (lists[j][k] == h) { bad = true; break; }
                if (!bad) cand = h;
            }
            if (!any) break;
            if (!cand) {
                size_t mark = g_sb.len;
                sb_puts("Cannot create a consistent method resolution order (MRO) for bases ");
                for (int32_t i = 0; i < nb; i++) { if (i) sb_puts(", "); sb_puts(c->bases[i]->name); }
                rt_fail_str("TypeError", sb_take(mark));
            }
            out[n++] = cand;
            for (int32_t j = 0; j < nl; j++) if (pos[j] < len[j] && lists[j][pos[j]] == cand) pos[j]++;
        }
    }
    rt_gc_wb_range(out, (size_t)n * sizeof *out);
    c->mro = out;
    c->nmro = n;
    for (int32_t k = 0; k < n; k++) {
        if (out[k]->size > c->size) c->size = out[k]->size;
        if (out[k] == &rt_exc_BaseException) c->is_exc = 1;
    }
}

#undef class_ready
void class_ready(rt_class *c)
{
    if (c->ready & RT_CLS_READY) return;
    c->ready |= RT_CLS_READY;
    rt_gc_register_class(c);
    for (int32_t i = 0; i < c->nbases; i++) class_ready(c->bases[i]);
    class_compute_mro(c);
    for (int32_t i = 0; i < c->nfields; i++) c->fields[i].id = rt_name_c(c->fields[i].name);
    for (int32_t i = 0; i < c->nslots; i++) c->slots[i].id = rt_name_c(c->slots[i].name);
    for (int32_t i = 0; i < c->ncattrs; i++) c->cattrs[i].id = rt_name_c(c->cattrs[i].name);
    for (int32_t i = 0; i < c->nslots; i++) {
        c->slots[i].shadow = 0;
        for (int32_t k = 0; k < c->nfields; k++) if (c->fields[k].id == c->slots[i].id) c->slots[i].shadow = 1;
    }
    for (int32_t k = 0; k < c->nmro; k++) {
        if (c->mro[k]->nfields > 0) { c->ready |= RT_CLS_HAS_FIELDS; break; }
    }
    for (int32_t k = 0; k < c->nmro; k++) {
        if (c->mro[k]->ready & RT_CLS_MODULE) { c->ready |= RT_CLS_MODULE; break; }
    }
    if (!(c->ready & RT_CLS_HAS_DEL)) {
        const rt_name *dn = rt_wk(RT_WK_DEL);
        for (int32_t k = 0; k < c->nmro; k++) {
            rt_class *m = c->mro[k];
            if (m->ready & RT_CLS_HAS_DEL) { c->ready |= RT_CLS_HAS_DEL; break; }
            for (int32_t i = 0; i < m->nslots; i++) {
                if (m->slots[i].id == dn && m->slots[i].set) { c->ready |= RT_CLS_HAS_DEL; break; }
            }
            if (c->ready & RT_CLS_HAS_DEL) break;
            if (m->extra && ntab_find((const ntab *)m->extra, dn)) { c->ready |= RT_CLS_HAS_DEL; break; }
        }
    }
    if (!(c->ready & RT_CLS_HAS_GETATTRIBUTE)) {
        const rt_name *gn = rt_wk(RT_WK_GETATTRIBUTE);
        for (int32_t k = 0; k < c->nmro; k++) {
            rt_class *m = c->mro[k];
            if (m->ready & RT_CLS_HAS_GETATTRIBUTE) { c->ready |= RT_CLS_HAS_GETATTRIBUTE; break; }
            for (int32_t i = 0; i < m->nslots; i++) {
                if (m->slots[i].id == gn && m->slots[i].set) { c->ready |= RT_CLS_HAS_GETATTRIBUTE; break; }
            }
            if (c->ready & RT_CLS_HAS_GETATTRIBUTE) break;
            if (m->extra && ntab_find((const ntab *)m->extra, gn)) { c->ready |= RT_CLS_HAS_GETATTRIBUTE; break; }
        }
    }
    if (!(c->ready & RT_CLS_HAS_GETATTR)) {
        const rt_name *ga = rt_wk(RT_WK_GETATTR);
        for (int32_t k = 0; k < c->nmro; k++) {
            rt_class *m = c->mro[k];
            if (m->ready & RT_CLS_HAS_GETATTR) { c->ready |= RT_CLS_HAS_GETATTR; break; }
            for (int32_t i = 0; i < m->nslots; i++) {
                if (m->slots[i].id == ga && m->slots[i].set) { c->ready |= RT_CLS_HAS_GETATTR; break; }
            }
            if (c->ready & RT_CLS_HAS_GETATTR) break;
            if (m->extra && ntab_find((const ntab *)m->extra, ga)) { c->ready |= RT_CLS_HAS_GETATTR; break; }
        }
    }
    if (!(c->ready & RT_CLS_HAS_SETATTR)) {
        const rt_name *sa = rt_wk(RT_WK_SETATTR);
        for (int32_t k = 0; k < c->nmro; k++) {
            rt_class *m = c->mro[k];
            if (m->ready & RT_CLS_HAS_SETATTR) { c->ready |= RT_CLS_HAS_SETATTR; break; }
            for (int32_t i = 0; i < m->nslots; i++) {
                if (m->slots[i].id == sa && m->slots[i].set) { c->ready |= RT_CLS_HAS_SETATTR; break; }
            }
            if (c->ready & RT_CLS_HAS_SETATTR) break;
            if (m->extra && ntab_find((const ntab *)m->extra, sa)) { c->ready |= RT_CLS_HAS_SETATTR; break; }
        }
    }
}
#define class_ready(c) rt_class_ready_inline(c)

rt_slot *rt_class_slot(rt_class *c, const rt_name *n)
{
    class_ready(c);
    for (int32_t i = 0; i < c->nslots; i++) if (c->slots[i].id == n) return &c->slots[i];
    return NULL;
}

rt_field *rt_class_field(rt_class *c, const rt_name *n)
{
    class_ready(c);
    for (int32_t i = 0; i < c->nfields; i++) if (c->fields[i].id == n) return &c->fields[i];
    return NULL;
}

rt_cattr *rt_class_cattr(rt_class *c, const rt_name *n)
{
    class_ready(c);
    for (int32_t i = 0; i < c->ncattrs; i++) if (c->cattrs[i].id == n) return &c->cattrs[i];
    return NULL;
}

rt_obj *rt_obj_new(rt_class *c, size_t size)
{
    if (!obj_roots_done) obj_roots_init();
    class_ready(c);
    if (size < sizeof(rt_obj)) size = sizeof(rt_obj);
    rt_obj *o = size == sizeof(rt_obj) ? rt_alloc_kind(size, RT_GCK_OBJ_PLAIN) : rt_alloc(size);
    o->cls = c;
    if (c->ready & RT_CLS_HAS_DEL) {
        rt_gc_set_finalizer_runner(rt_obj_run_finalizer);
        rt_gc_register_finalizer(o);
    }
    return o;
}

void rt_class_define(rt_class *c, const char *const *method_names, rt_val *funcs, int64_t n)
{
    for (int64_t k = 0; k < n; k++) {
        rt_slot *s = rt_class_slot(c, rt_name_c(method_names[k]));
        if (!s) rt_fail_fmt("SystemError", "class %s has no method slot '%s'", c->name, method_names[k]);
        s->fn = funcs[k];
        s->set = 1;
        if (strcmp(method_names[k], "__del__") == 0) {
            c->ready |= RT_CLS_HAS_DEL;
            rt_gc_mark_subclasses_del(c);
        }
        if (strcmp(method_names[k], "__getattribute__") == 0) {
            c->ready |= RT_CLS_HAS_GETATTRIBUTE;
        }
        if (strcmp(method_names[k], "__getattr__") == 0) {
            c->ready |= RT_CLS_HAS_GETATTR;
        }
        if (strcmp(method_names[k], "__setattr__") == 0) {
            c->ready |= RT_CLS_HAS_SETATTR;
        }
    }
    rt_mro_cache_invalidate();
}

rt_val rt_class_set_names(rt_val cv)
{
    if (cv.tag != RT_T_CLASS) return rt_val_none();
    rt_class *c = cv.v.c;
    class_ready(c);
    const rt_name *n_sn = rt_wk(RT_WK_SET_NAME);
    for (int32_t i = 0; i < c->ncattrs; i++) {
        if (!c->cattrs[i].present || c->cattrs[i].value.tag != RT_T_OBJ) continue;
        rt_val sn;
        if (mro_method(c->cattrs[i].value.v.o->cls, n_sn, &sn)) {
            rt_val args[2] = { cv, rt_val_str(c->cattrs[i].id->s) };
            call_self(sn, c->cattrs[i].value, args, 2);
        }
    }
    return rt_val_none();
}

rt_bool rt_class_is_subclass(rt_class *c, rt_class *base)
{
    if (c == base) return true;
    class_ready(c);
    for (int32_t k = 1; k < c->nmro; k++) if (c->mro[k] == base) return true;
    return false;
}

rt_bool rt_val_isinstance_class(rt_val v, rt_class *c) { return v.tag == RT_T_OBJ && rt_class_is_subclass(v.v.o->cls, c); }

/* the first method named n along the mro of c (a slot that is set); *fn is the function */
bool mro_method(rt_class *c, const rt_name *n, rt_val *fn)
{
    class_ready(c);
    uint32_t slot = mro_cache_slot(c, n, MRO_MODE_METHOD);
    mro_cache_ent *ce = &mro_cache[slot];
    if (ce->epoch == mro_epoch && ce->cls == c && ce->name == n && ce->mode == MRO_MODE_METHOD) {
        if (ce->res) { *fn = ce->val; return true; }
        return false;
    }
    rt_val found_val = { RT_T_NONE, { 0 } };
    uint8_t found = 0;
    for (int32_t k = 0; k < c->nmro; k++) {
        rt_class *m = c->mro[k];
        for (int32_t i = 0; i < m->nslots; i++) if (m->slots[i].id == n && m->slots[i].set) { found_val = m->slots[i].fn; found = 1; goto done; }
        if (m->extra) {                                     /* a function put on the class at run time (a class made by type(), or C.f = g) */
            const ntab_ent *e = ntab_find((const ntab *)m->extra, n);
            if (e && e->v.tag != RT_T_NONE) { found_val = e->v; found = 1; goto done; }
        }
        if (rt_cls_ops && rt_cls_ops->pl_member(m, n, &found_val)) { found = 1; goto done; }   /* the special methods of a builtin type on the mro */
    }
done:
    ce = &mro_cache[slot];
    ce->epoch = mro_epoch;
    ce->cls = c;
    ce->name = n;
    ce->val = found_val;
    ce->mode = MRO_MODE_METHOD;
    ce->res = found;
    if (found) { *fn = found_val; return true; }
    return false;
}

/* which user class an attribute error is about, for the "Did you mean" of an uncaught one (rt_suggest.inc); sg_hint_recv is the instance when known */
static const rt_class *sg_hint_cls;
static rt_val sg_hint_recv;
void rt_attr_fail_obj(const rt_class *c, const char *name)
{
    sg_hint_cls = c;
    sg_hint_recv = (rt_val){ RT_T_NONE, { 0 } };
    rt_fail_fmt("AttributeError", "'%s' object has no attribute '%s'", c->name, name);
}
void rt_attr_fail_class(const rt_class *c, const char *name)
{
    sg_hint_cls = c;
    sg_hint_recv = (rt_val){ RT_T_NONE, { 0 } };
    rt_fail_fmt("AttributeError", "type object '%s' has no attribute '%s'", c->name, name);
}

rt_bool rt_obj_extra_get(const rt_obj *o, const rt_name *name, rt_val *out)
{
    const ntab_ent *e = ntab_find((const ntab *)o->extra, name);
    if (!e) return false;
    if (out) *out = e->v;
    return true;
}

static rt_val *field_ref(rt_obj *o, const rt_field *f) { return (rt_val *)((char *)o + f->offset); }
static bool field_present(const rt_obj *o, const rt_field *f) { return f->present_offset < 0 || *((const uint8_t *)o + f->present_offset) != 0; }
static void field_set_present(rt_obj *o, const rt_field *f, uint8_t flag) { if (f->present_offset >= 0) *((uint8_t *)o + f->present_offset) = flag; }

/* ---------- function values, bound methods ---------- */

rt_func *rt_func_new_pn(rt_val (*fn)(rt_val *args, int64_t nargs), const char *name, int64_t nparams, int64_t ndefaults, rt_val *defaults,
                        const char *const *pnames)
{
    rt_func *f = rt_alloc_kind(sizeof *f, RT_GCK_FUNC);
    f->fn = fn;
    f->name = name;
    f->nparams = nparams;
    f->ndefaults = ndefaults;
    f->defaults = defaults;
    f->pnames = pnames;
    f->sig = NULL;
    f->env = rt_val_none();
    f->has_env = 0;
    f->co_flags = 0;
    return f;
}

rt_func *rt_func_new(rt_val (*fn)(rt_val *args, int64_t nargs), const char *name, int64_t nparams, int64_t ndefaults, rt_val *defaults)
{
    return rt_func_new_pn(fn, name, nparams, ndefaults, defaults, NULL);
}

rt_val rt_bound_new(rt_val self, rt_val fn)
{
    rt_bound *b = rt_alloc_kind_uninit(sizeof *b, RT_GCK_VALS);
    b->self = self;
    b->fn = fn;
    return rt_val_bound(b);
}

/* descriptors (rt_descr.inc): descr_live counts the property / classmethod / staticmethod objects made, so that the hooks cost one load
 * in a program that has none. A function found on the class binds to the receiver; so does a descriptor, by its own rule. */
int descr_live;
static rt_val descr_static_fn(rt_val d);
static bool descr_set(rt_obj *o, const rt_name *name, rt_val v);
static bool descr_del(rt_obj *o, const rt_name *name);

static rt_val bind_func(rt_val self, rt_val v)
{
    if (v.tag == RT_T_FUNC) return (v.v.fn->has_env & RT_FUNC_NOBIND) ? v : rt_bound_new(self, v);
    if (v.tag == RT_T_OBJ) {
        if (descr_live && descr_kind(v) != 0) return descr_get(v, self, true, self.v.o->cls);
        rt_val get_fn;
        if (cls_live && mro_method(v.v.o->cls, rt_wk(RT_WK_GET), &get_fn)) {
            rt_val args[2] = { self, rt_val_class(self.v.o->cls) };
            return call_self(get_fn, v, args, 2);
        }
    }
    return v;
}

static const char *func_short_name(const rt_func *f)       /* __name__: the part of the qualified name after the last '.' */
{
    const char *n = f->name ? f->name : "?";
    const char *dot = strrchr(n, '.');
    return dot && dot[1] != '\0' && strncmp(n, "<lambda>", 8) != 0 ? dot + 1 : n;
}

static _Noreturn void arg_count_fail(const rt_func *fn, int64_t nargs)
{
    int64_t required = fn->nparams - fn->ndefaults;
    const char *name = fn->name ? fn->name : "?";
    char b[24];
    size_t mark = g_sb.len;
    sb_puts(name);
    if (nargs > fn->nparams) {
        sb_puts("() takes ");
        if (fn->ndefaults) { sb_puts("from "); sb_put(b, fmt_int(required, b)); sb_puts(" to "); }
        sb_put(b, fmt_int(fn->nparams, b));
        sb_puts(!fn->ndefaults && fn->nparams == 1 ? " positional argument but " : " positional arguments but ");
        sb_put(b, fmt_int(nargs, b));
        sb_puts(nargs == 1 ? " was given" : " were given");
    } else {
        int64_t miss = required - nargs;
        sb_puts("() missing ");
        sb_put(b, fmt_int(miss, b));
        sb_puts(miss == 1 ? " required positional argument" : " required positional arguments");
        if (fn->pnames) {
            sb_puts(": ");
            for (int64_t k = 0; k < miss; k++) {
                if (k > 0) sb_puts(miss == 2 ? " and " : k == miss - 1 ? ", and " : ", ");
                sb_putc('\'');
                sb_puts(fn->pnames[nargs + k]);
                sb_putc('\'');
            }
        }
    }
    rt_fail_str("TypeError", sb_take(mark));
}

/* the C function of a function value; a closure gets its environment in front of the arguments */
static rt_val invoke_func(const rt_func *fn, rt_val *args, int64_t nargs)
{
    rt_val r;
    if (!(fn->has_env & 1)) {
        r = fn->fn(args, nargs);
    } else if (nargs == 0) {
        rt_val env = fn->env;
        r = fn->fn(&env, 1);
    } else {
        rt_val sbuf[16];
        rt_val *buf = nargs < 16 ? sbuf : rt_alloc((size_t)(nargs + 1) * sizeof(rt_val));
        buf[0] = fn->env;
        for (int64_t i = 0; i < nargs; i++) buf[i + 1] = args[i];
        r = fn->fn(buf, nargs + 1);
    }
    if ((fn->co_flags & 0x100) && r.tag == RT_T_OBJ && r.v.o->cls && strcmp(r.v.o->cls->name, "generator") == 0)
        ((rt_gen *)r.v.o)->iter_coro = 1;
    return r;
}

static rt_val *bind_sig(const rt_func *fn, rt_val *pos, int64_t npos, const char *const *kn, rt_val *kv, int64_t nkw, int64_t *out_n, rt_val *sbuf, int64_t scap);   /* rt_sig.inc */
static _Noreturn void kw_unexpected(const rt_func *fn, const char *bad, int64_t first);   /* rt_sig.inc */

static rt_val call_func(const rt_func *fn, rt_val *args, int64_t nargs)
{
    if (fn->sig) {
        int64_t n;
        rt_val sbuf[16];
        rt_val *full = bind_sig(fn, args, nargs, NULL, NULL, 0, &n, sbuf, 16);
        return invoke_func(fn, full, n);
    }
    if (fn->nparams < 0) return invoke_func(fn, args, nargs);
    int64_t required = fn->nparams - fn->ndefaults;
    if (nargs > fn->nparams || nargs < required) arg_count_fail(fn, nargs);
    if (nargs == fn->nparams) return invoke_func(fn, args, nargs);
    rt_val fbuf[16];
    rt_val *full = fn->nparams <= 16 ? fbuf : rt_alloc((size_t)fn->nparams * sizeof(rt_val));
    for (int64_t i = 0; i < fn->nparams; i++) full[i] = i < nargs ? args[i] : fn->defaults[i - required];
    return invoke_func(fn, full, fn->nparams);
}

rt_val rt_closure_new(rt_val fnv, rt_val env, rt_val defaults, const char *qualname)
{
    const rt_func *base = rt_val_as_func(fnv);
    rt_tuple *d = rt_val_as_tuple(defaults);
    rt_func *f = rt_alloc_kind(sizeof *f, RT_GCK_FUNC);
    *f = *base;
    f->has_env = 1;
    f->env = env;
    f->name = qualname;
    if (f->nparams > 0) {                                   /* the environment parameter is not one of the visible ones */
        f->nparams -= 1;
        if (f->pnames) f->pnames += 1;
    }
    int64_t npd = d->len;                                   /* the positional defaults come first in the tuple */
    if (f->sig) {                                           /* a signature counts the environment parameter among the leading positional-only ones */
        rt_sig *sg = rt_alloc_kind(sizeof *sg, RT_GCK_IMMUTABLE);
        *sg = *f->sig;
        if (sg->nposonly > 0) sg->nposonly -= 1;
        int64_t nk2 = 0;
        if (sg->kwhasdef) for (int32_t i = 0; i < sg->nkwonly; i++) if (sg->kwhasdef[i] == 2) nk2++;
        if (nk2 > 0 && nk2 <= d->len) {                     /* keyword-only defaults evaluated where the closure was made: the last items of the tuple */
            rt_val *kvals = rt_alloc_kind((size_t)sg->nkwonly * sizeof(rt_val), RT_GCK_VALS);
            int64_t next = d->len - nk2;
            for (int32_t i = 0; i < sg->nkwonly; i++) {
                if (sg->kwhasdef[i] == 2) kvals[i] = d->items[next++];
                else { kvals[i] = rt_val_none(); kvals[i].tag = RT_T_DUMMY; }
            }
            sg->kwvals = kvals;
            rt_gc_wb(sg);
            npd = d->len - nk2;
        }
        f->sig = sg;
    }
    f->ndefaults = npd;
    f->defaults = NULL;
    if (npd > 0) {
        f->defaults = rt_alloc_kind((size_t)npd * sizeof(rt_val), RT_GCK_VALS);
        for (int64_t i = 0; i < npd; i++) f->defaults[i] = d->items[i];
    }
    rt_gc_wb(f);
    return rt_val_func(f);
}

rt_val rt_cell_new(void)
{
    rt_list *l = rt_list_new_cap(1);
    l->u.v[0].tag = RT_T_DUMMY;
    l->u.v[0].v.i = 0;
    l->len = 1;
    return rt_val_list(l);
}

rt_val rt_cell_get(rt_val cell, const char *name, int64_t free_var)
{
    rt_list *l = rt_val_as_list(cell);
    rt_val v = l->kind == RT_LIST_VAL ? l->u.v[0] : rt_list_item(l, 0);
    if (v.tag == RT_T_DUMMY) {
        if (free_var) rt_fail_fmt("NameError", "cannot access free variable '%s' where it is not associated with a value in enclosing scope", name);
        rt_fail_fmt("UnboundLocalError", "cannot access local variable '%s' where it is not associated with a value", name);
    }
    return v;
}

rt_val rt_cell_del(rt_val cell, const char *name, int64_t free_var)
{
    rt_list *l = rt_val_as_list(cell);
    if (l->kind != RT_LIST_VAL) rt_list_box(l);
    (void)rt_cell_get(cell, name, free_var);                /* raises when the variable is not associated with a value */
    l->u.v[0].tag = RT_T_DUMMY;
    l->u.v[0].v.i = 0;
    return rt_val_none();
}

rt_val rt_cell_set(rt_val cell, rt_val v)
{
    rt_list *l = rt_val_as_list(cell);
    if (l->kind != RT_LIST_VAL) rt_list_box(l);
    l->u.v[0] = v;
    rt_gc_wb_val(&l->u.v[0], v);
    return v;
}

static const rt_func *descr_prop_fget_info(rt_val d, uint8_t *out_kind);
static const rt_func *descr_wrap_func(rt_val d, int kind);

static inline bool cls_has_getattribute(rt_class *c)
{
    if (!getattribute_mutated) return (c->ready & RT_CLS_HAS_GETATTRIBUTE) != 0;
    rt_val dummy;
    return (c->ready & RT_CLS_HAS_GETATTRIBUTE) != 0 || mro_method(c, rt_wk(RT_WK_GETATTRIBUTE), &dummy);
}
static inline bool cls_has_getattr(rt_class *c)
{
    if (!getattr_mutated) return (c->ready & RT_CLS_HAS_GETATTR) != 0;
    rt_val dummy;
    return (c->ready & RT_CLS_HAS_GETATTR) != 0 || mro_method(c, rt_wk(RT_WK_GETATTR), &dummy);
}
static inline bool cls_has_setattr(rt_class *c)
{
    if (!setattr_mutated) return (c->ready & RT_CLS_HAS_SETATTR) != 0;
    rt_val dummy;
    return (c->ready & RT_CLS_HAS_SETATTR) != 0 || mro_method(c, rt_wk(RT_WK_SETATTR), &dummy);
}

rt_val call_self(rt_val fn, rt_val self, rt_val *args, int64_t nargs)     /* fn(self, *args) */
{
    if (nargs == 0) return fn.tag == RT_T_FUNC ? call_func(fn.v.fn, &self, 1) : rt_val_call(fn, &self, 1);
    rt_val sbuf[16];
    rt_val *buf = nargs < 16 ? sbuf : rt_alloc((size_t)(nargs + 1) * sizeof(rt_val));
    buf[0] = self;
    for (int64_t i = 0; i < nargs; i++) buf[i + 1] = args[i];
    return fn.tag == RT_T_FUNC ? call_func(fn.v.fn, buf, nargs + 1) : rt_val_call(fn, buf, nargs + 1);
}

/* Bind and call a special method (`__neg__`, `__call__`, `__init__`, ...) looked up on class `c` for receiver `o`.
 * Respects staticmethod, classmethod, property, custom __get__ descriptors, RT_FUNC_NOBIND, and non-descriptor callables. */
static rt_val call_special(rt_val o, rt_class *c, rt_val fn, rt_val *args, int64_t nargs)
{
    if (fn.tag == RT_T_FUNC) {
        if (fn.v.fn->has_env & RT_FUNC_NOBIND) return rt_val_call(fn, args, nargs);
        return call_self(fn, o, args, nargs);
    }
    if (fn.tag == RT_T_OBJ) {
        if (descr_live && descr_kind(fn) != 0) {
            return rt_val_call(descr_get(fn, o, true, c), args, nargs);
        }
        rt_val get_fn;
        if (cls_live && mro_method(fn.v.o->cls, rt_wk(RT_WK_GET), &get_fn)) {
            rt_val gargs[2] = { o, rt_val_class(c) };
            return rt_val_call(call_self(get_fn, fn, gargs, 2), args, nargs);
        }
    }
    return rt_val_call(fn, args, nargs);
}

static rt_val call_special_kw(rt_val o, rt_class *c, rt_val fn, rt_val *args, int64_t nargs, const char *const *kn, rt_val *kv, int64_t nkw)
{
    if (nkw == 0) return call_special(o, c, fn, args, nargs);
    if (fn.tag == RT_T_FUNC) {
        if (fn.v.fn->has_env & RT_FUNC_NOBIND) return rt_call_kw(fn, args, nargs, kn, kv, nkw);
        rt_val sbuf[16];
        rt_val *buf = nargs < 16 ? sbuf : rt_alloc((size_t)(nargs + 1) * sizeof(rt_val));
        buf[0] = o;
        for (int64_t i = 0; i < nargs; i++) buf[i + 1] = args[i];
        return rt_call_kw(fn, buf, nargs + 1, kn, kv, nkw);
    }
    if (fn.tag == RT_T_OBJ) {
        if (descr_live && descr_kind(fn) != 0) {
            return rt_call_kw(descr_get(fn, o, true, c), args, nargs, kn, kv, nkw);
        }
        rt_val get_fn;
        if (cls_live && mro_method(fn.v.o->cls, rt_wk(RT_WK_GET), &get_fn)) {
            rt_val gargs[2] = { o, rt_val_class(c) };
            return rt_call_kw(call_self(get_fn, fn, gargs, 2), args, nargs, kn, kv, nkw);
        }
    }
    return rt_call_kw(fn, args, nargs, kn, kv, nkw);
}

rt_val rt_call_special_kw(rt_val o, rt_class *c, rt_val fn, rt_val *args, int64_t nargs, const char *const *kn, rt_val *kv, int64_t nkw)
{
    return call_special_kw(o, c, fn, args, nargs, kn, kv, nkw);
}

rt_val class_construct(rt_class *c, rt_val *args, int64_t nargs)
{
    class_ready(c);
    if (rt_cls_ops) {
        rt_val made;
        if (rt_cls_ops->construct_hook(c, args, nargs, NULL, NULL, 0, &made)) return made;
    }
    return class_construct_plain(c, args, nargs);
}

rt_val class_construct_plain(rt_class *c, rt_val *args, int64_t nargs)
{
    class_ready(c);
    if (c->is_exc && !rt_exc_inited) rt_exc_init();
    if (c->construct) return c->construct(args, nargs);
    rt_val init_fn;
    bool has_init = mro_method(c, rt_wk(RT_WK_INIT), &init_fn);
    if (!has_init && nargs != 0 && !(rt_cls_ops && rt_cls_ops->pl_takes_args(c))) rt_fail_fmt("TypeError", "%s() takes no arguments", c->name);
    rt_val self = c->is_exc ? exc_new_instance(c, args, nargs) : rt_cls_ops ? rt_cls_ops->alloc(c, args, nargs) : rt_val_obj(rt_obj_new(c, c->size));
    if (has_init) {
        rt_enter();   /* CPython 3.13+ runs __init__ behind a shim frame: a constructor call uses two frames (see emc_construct) */
        rt_val r = call_special(self, c, init_fn, args, nargs);
        rt_leave();
        if (r.tag != RT_T_NONE) rt_fail_fmt("TypeError", "__init__() should return None, not '%s'", tag_name(r));
    }
    return self;
}

static rt_val rt_val_call_slow(rt_val f, rt_val *args, int64_t nargs)
{
    switch (f.tag) {
    case RT_T_FUNC: return call_func(f.v.fn, args, nargs);
    case RT_T_BOUND: return call_self(f.v.m->fn, f.v.m->self, args, nargs);
    case RT_T_CLASS: return class_construct(f.v.c, args, nargs);
    case RT_T_OBJ: {
        rt_val fn;
        if (descr_live && descr_kind(f) == 3) return rt_val_call(descr_static_fn(f), args, nargs);   /* a staticmethod object is callable */
        if (mro_method(f.v.o->cls, rt_wk(RT_WK_CALL), &fn)) {
            return call_special(f, f.v.o->cls, fn, args, nargs);
        }
        rt_fail_fmt("TypeError", "'%s' object is not callable", tag_name(f));
    }
    default: rt_fail_fmt("TypeError", "'%s' object is not callable", tag_name(f));
    }
}
static rt_val (*volatile rt_val_call_slow_fp)(rt_val, rt_val *, int64_t) = rt_val_call_slow;

rt_val rt_val_call(rt_val f, rt_val *args, int64_t nargs)
{
    if (f.tag == RT_T_FUNC) {
        const rt_func *fn = f.v.fn;
        if (!fn->sig && !(fn->has_env & 1) && !(fn->co_flags & 0x100)
            && (fn->nparams < 0 || nargs == fn->nparams)) {
            return fn->fn(args, nargs);
        }
    }
    return rt_val_call_slow_fp(f, args, nargs);
}

/* o.name(*args) for a special method (`__str__`, `__len__`, ...) found on the class, not on the instance (CPython's implicit special lookup) */
bool obj_dunder(rt_val o, const char *name, rt_val *args, int64_t nargs, rt_val *out)
{
    return obj_dunder_nm(o, rt_name_c(name), args, nargs, out);
}

bool obj_dunder_nm(rt_val o, const rt_name *nm, rt_val *args, int64_t nargs, rt_val *out)
{
    rt_val fn;
    rt_class *c = o.tag == RT_T_OBJ ? o.v.o->cls : (o.tag == RT_T_CLASS && cls_live ? cls_meta(o.v.c) : NULL);
    if (!c || (o.tag == RT_T_CLASS && c == &rt_type_type)) return false;
    if (!mro_method(c, nm, &fn)) return false;
    *out = call_special(o, c, fn, args, nargs);
    return true;
}

/* ---------- builtin methods as values: [].append, d.keys, s.upper ---------- */

/* a method of a builtin value; out == NULL: presence test only (an unsupported but real method counts as present) */
static bool builtin_attr(rt_val recv, const rt_name *n, rt_val *out)
{
    rt_val tmp;
    if (n->wk == RT_WK_DOC) { if (out) *out = rt_val_none(); return true; }
    if (n->wk == RT_WK_NEW && rt_cls_ops) {
        rt_val tv = recv.tag == RT_T_BIG ? rt_val_class(&rt_type_int) : rt_val_type(recv);
        return rt_cls_ops->builtin_attr(tv.v.c, n, out ? out : &tmp);
    }
    int r = builtin_member_nm(recv, n, out ? out : &tmp);
    if (r == 2 && out) rt_fail_fmt("NotImplementedError", "method %s.%s is not supported", tag_name(recv), n->s.p);
    return r != 0;
}

/* ---------- function attributes (f.counter = 0 is legal Python) ---------- */

typedef struct { const rt_func *f; ntab *t; } fattr;
static fattr *fattrs;
static int64_t nfattrs, cfattrs;

static inline uint64_t fattr_hash(const rt_func *f)
{
    uint64_t x = (uint64_t)(uintptr_t)f >> 3;
    x ^= x >> 33; x *= 0xff51afd7ed558ccdULL; x ^= x >> 33;
    return x;
}

static ntab **func_attrs(const rt_func *f, bool create)
{
    if (cfattrs) {
        uint64_t mask = (uint64_t)(cfattrs - 1), i = fattr_hash(f) & mask;
        for (;;) {
            if (fattrs[i].f == f) return &fattrs[i].t;
            if (!fattrs[i].f) break;
            i = (i + 1) & mask;
        }
    }
    if (!create) return NULL;
    if ((nfattrs + 1) * 2 > cfattrs) {
        int64_t ncap = cfattrs ? cfattrs * 2 : 32;
        fattr *nf = rt_alloc_kind((size_t)ncap * sizeof *nf, RT_GCK_PTRS);
        uint64_t nmask = (uint64_t)(ncap - 1);
        for (int64_t k = 0; k < cfattrs; k++) {
            if (!fattrs[k].f) continue;
            uint64_t j = fattr_hash(fattrs[k].f) & nmask;
            while (nf[j].f) j = (j + 1) & nmask;
            nf[j] = fattrs[k];
        }
        fattrs = nf;
        cfattrs = ncap;
    }
    uint64_t mask = (uint64_t)(cfattrs - 1), i = fattr_hash(f) & mask;
    while (fattrs[i].f) i = (i + 1) & mask;
    fattrs[i].f = f;
    fattrs[i].t = NULL;
    rt_gc_wb(&fattrs[i]);
    nfattrs++;
    return &fattrs[i].t;
}

/* ---------- attribute lookup by name ---------- */

/* the raw attribute of an instance: *bind is set when the value came from the class (a function there binds to the receiver) */
static void obj_mro_lookup(rt_class *c, const rt_name *n, uint8_t *out_res, rt_val *out_val)
{
    uint32_t slot = mro_cache_slot(c, n, MRO_MODE_OBJ);
    mro_cache_ent *ce = &mro_cache[slot];
    if (ce->epoch == mro_epoch && ce->cls == c && ce->name == n && ce->mode == MRO_MODE_OBJ) {
        *out_res = ce->res;
        *out_val = ce->val;
        return;
    }
    rt_val v = { RT_T_NONE, { 0 } };
    uint8_t res = MRO_RES_MISS;
    bool shadowed_by_desc = false;
    for (int32_t k = 0; k < c->nmro; k++) {
        rt_class *m = c->mro[k];
        for (int32_t i = 0; i < m->nslots; i++) {
            if (m->slots[i].id == n && m->slots[i].set) { v = m->slots[i].fn; res = MRO_RES_NONDATA; goto classify; }
        }
        for (int32_t i = 0; i < m->ncattrs; i++) {
            if (m->cattrs[i].id == n && m->cattrs[i].present) { v = m->cattrs[i].value; res = MRO_RES_NONDATA; goto classify; }
        }
        const ntab_ent *e = ntab_find((const ntab *)m->extra, n);
        if (e) {
            rt_val ev = e->v;
            if (rt_cls_ops && rt_cls_ops->is_desc(ev)) {
                /* __dict__, __weakref__ and slot member descriptors on a class shadow superclass data descriptors in class_find,
                 * and are skipped for instance fallback unless a user made them data descriptors. */
                if (!shadowed_by_desc && cls_live && ev.tag == RT_T_OBJ) {
                    rt_val dummy;
                    if ((descr_live && descr_kind(ev) == 1) ||
                        mro_method(ev.v.o->cls, rt_wk(RT_WK_SET), &dummy) ||
                        mro_method(ev.v.o->cls, rt_wk(RT_WK_DELETE), &dummy)) {
                        v = ev;
                        res = MRO_RES_DATA_DESCR;
                        goto store;
                    }
                }
                shadowed_by_desc = true;
                continue;
            }
            v = ev;
            res = MRO_RES_NONDATA;
            goto classify;
        }
        if (rt_cls_ops && rt_cls_ops->pl_member(m, n, &v)) { res = MRO_RES_NONDATA; goto store; }
    }
    goto store;
classify:
    if (!shadowed_by_desc && cls_live && v.tag == RT_T_OBJ) {
        rt_val dummy;
        if ((descr_live && descr_kind(v) == 1) ||
            mro_method(v.v.o->cls, rt_wk(RT_WK_SET), &dummy) ||
            mro_method(v.v.o->cls, rt_wk(RT_WK_DELETE), &dummy)) {
            res = MRO_RES_DATA_DESCR;
        }
    }
store:
    ce = &mro_cache[slot];
    ce->epoch = mro_epoch;
    ce->cls = c;
    ce->name = n;
    ce->val = v;
    ce->mode = MRO_MODE_OBJ;
    ce->res = res;
    *out_res = res;
    *out_val = v;
}

bool obj_find(rt_val recv, const rt_name *n, rt_val *out, bool *bind)
{
    rt_obj *o = recv.v.o;
    rt_class *c = o->cls;
    class_ready(c);
    *bind = false;
    uint8_t mres;
    rt_val mval;
    obj_mro_lookup(c, n, &mres, &mval);
    if (mres == MRO_RES_DATA_DESCR && n->wk != RT_WK_CLASS && n->wk != RT_WK_DICT) {
        *out = mval;
        *bind = true;
        return true;
    }
    const ntab_ent *e = ntab_find((const ntab *)o->extra, n);
    if (e) { *out = e->v; return true; }
    if (c->ready & RT_CLS_HAS_FIELDS) {
        for (int32_t k = 0; k < c->nmro; k++) {
            rt_class *m = c->mro[k];
            for (int32_t i = 0; i < m->nfields; i++) {
                if (m->fields[i].id != n) continue;
                if (field_present(o, &m->fields[i])) { *out = *field_ref(o, &m->fields[i]); return true; }
                break;                                          /* absent field: the class attribute shows through, as in CPython */
            }
        }
    }
    if (mres != MRO_RES_MISS) {
        *out = mval;
        *bind = true;
        return true;
    }
    if (n->wk == RT_WK_CLASS) { *out = rt_val_class(c); return true; }
    return false;
}
rt_class object_cls = { "object", NULL, 0, NULL, 0, NULL, 0, 0, NULL, NULL, RT_CLS_BUILTIN, NULL, 0, NULL, 0, 0, NULL, NULL };   /* `object` as the last of every __mro__ and the default of __bases__ */

static rt_val type_mro_fn(rt_val *a, int64_t n)
{
    if (n != 1 || a[0].tag != RT_T_CLASS) rt_fail("TypeError", "descriptor 'mro' requires a 'type' object");
    rt_class *c = a[0].v.c;
    class_ready(c);
    rt_list *res = rt_list_new();
    for (int32_t i = 0; i < c->nmro; i++) rt_list_append(res, rt_val_class(c->mro[i]));
    if (c != &object_cls) rt_list_append(res, rt_val_class(&object_cls));
    return rt_val_list(res);
}
static rt_func type_fn_mro = { .fn = type_mro_fn, .name = "type.mro", .nparams = -1 };

static rt_val dict_fromkeys_fn(rt_val *a, int64_t n)
{
    if (n < 2) rt_fail("TypeError", "fromkeys expected at least 1 argument, got 0");
    if (n > 3) rt_fail_fmt("TypeError", "fromkeys expected at most 2 arguments, got %lld", (long long)(n - 1));
    rt_val val = n == 3 ? a[2] : rt_val_none();
    if (a[0].tag == RT_T_CLASS && a[0].v.c == &rt_type_dict) {
        rt_dict *d = rt_dict_new();
        rt_iter it = rt_val_iter(a[1]);
        rt_val k;
        while (rt_iter_next(&it, &k)) rt_dict_set(d, k, val);
        return rt_val_dict(d);
    }
    rt_val d = rt_val_call(a[0], NULL, 0);
    rt_iter it = rt_val_iter(a[1]);
    rt_val k;
    while (rt_iter_next(&it, &k)) rt_val_setitem(d, k, val);
    return d;
}
static rt_func dict_fn_fromkeys = { .fn = dict_fromkeys_fn, .name = "dict.fromkeys", .nparams = -1 };
static rt_func str_fn_maketrans = { .fn = rt_str_maketrans, .name = "str.maketrans", .nparams = -1 };

bool class_find(rt_class *c, const rt_name *n, rt_val *out)
{
    class_ready(c);
    if (rt_cls_ops && n->wk == RT_WK_DICT) { *out = rt_cls_ops->dict_view(c); return true; }   /* found on type, before the namespace of the class */
    if (n->wk == RT_WK_ANNOTATIONS) {
        const ntab_ent *e = ntab_find((const ntab *)c->extra, n);
        if (e) { *out = e->v; return true; }
        const ntab_ent *ae = ntab_find((const ntab *)c->extra, rt_name_c("__annotate__"));
        if (ae && ae->v.tag != RT_T_NONE) {
            rt_val fmt = rt_val_int(1);
            rt_val r = rt_val_call(ae->v, &fmt, 1);
            if (r.tag != RT_T_DICT) rt_fail_fmt("TypeError", "__annotate__ returned non-dict of type '%s'", tag_name(r));
            *out = r;
            return true;
        }
        *out = rt_val_dict(rt_dict_new());
        return true;
    }
    if (is_name(n, "__annotate__")) {
        extern int rt_class_is_builtin(rt_class *c);
        const ntab_ent *e = ntab_find((const ntab *)c->extra, n);
        if (e) { *out = e->v; return true; }
        if (rt_class_is_builtin(c)) return false;
        *out = rt_val_none();
        return true;
    }
    bool cacheable = (n->flags & RT_NMF_CLS_TAIL) == 0;
    uint32_t slot = 0;
    if (cacheable) {
        slot = mro_cache_slot(c, n, MRO_MODE_CLASS);
        mro_cache_ent *ce = &mro_cache[slot];
        if (ce->epoch == mro_epoch && ce->cls == c && ce->name == n && ce->mode == MRO_MODE_CLASS) {
            if (ce->res) { *out = ce->val; return true; }
            return false;
        }
    }
    rt_val v = { RT_T_NONE, { 0 } };
    uint8_t found = 0;
    for (int32_t k = 0; k < c->nmro; k++) {
        rt_class *m = c->mro[k];
        for (int32_t i = 0; i < m->nslots; i++) if (m->slots[i].id == n && m->slots[i].set) { v = m->slots[i].fn; found = 1; goto done; }
        for (int32_t i = 0; i < m->ncattrs; i++) if (m->cattrs[i].id == n && m->cattrs[i].present) { v = m->cattrs[i].value; found = 1; goto done; }
        const ntab_ent *e = ntab_find((const ntab *)m->extra, n);
        if (e) { v = e->v; found = 1; goto done; }
        if ((n->flags & RT_NMF_BUILTIN_CLS_ATTR) && rt_builtin_class_attr(m, n, &v)) { found = 1; goto done; }   /* int.from_bytes, bytes.fromhex: class methods, which take no instance first */
        if (m == &rt_type_dict && n->wk == RT_WK_FROMKEYS) { v = rt_bound_new(rt_val_class(c), rt_val_func(&dict_fn_fromkeys)); found = 1; goto done; }
        if (m == &rt_type_str && n->wk == RT_WK_MAKETRANS) { v = rt_val_func(&str_fn_maketrans); found = 1; goto done; }
        if (rt_cls_ops && rt_cls_ops->pl_member(m, n, &v)) { found = 1; goto done; }
        if (!rt_cls_ops) {
            int bt = -1, bf = 0;
            if (m == &rt_type_list) bt = RT_T_LIST;
            else if (m == &rt_type_dict) bt = RT_T_DICT;
            else if (m == &rt_type_str) bt = RT_T_STR;
            else if (m == &rt_type_tuple) bt = RT_T_TUPLE;
            else if (m == &rt_type_set) bt = RT_T_SET;
            else if (m == &rt_type_frozenset) { bt = RT_T_SET; bf = 1; }
            else if (m == &rt_type_range) bt = RT_T_RANGE;
            else if (m == &rt_type_bytes) bt = RT_T_BYTES;
            else if (m == &rt_type_bytearray) bt = RT_T_BYTEARRAY;
            else if (m == &rt_type_int) bt = RT_T_INT;
            else if (m == &rt_type_float) bt = RT_T_FLOAT;
            else if (m == &rt_type_complex) bt = RT_T_COMPLEX;
            if (bt >= 0 && builtin_type_method_by_tag_nm(bt, bf, n, &v)) { found = 1; goto done; }
        }
    }
    if ((n->flags & RT_NMF_BUILTIN_CLS_ATTR) && rt_builtin_class_attr(c, n, &v)) { found = 1; goto done; }
    if (rt_cls_ops && (n->flags & RT_NMF_CLS_BUILTIN) && rt_cls_ops->builtin_attr(c, n, &v)) { found = 1; goto done; }
    if (n->flags & RT_NMF_CLS_TAIL) {
        switch (n->wk) {
        case RT_WK_NAME: *out = cstr_val(c->name); return true;
        case RT_WK_QUALNAME: *out = cstr_val(c->qual ? c->qual : c->name); return true;
        case RT_WK_CLASS: *out = rt_val_class(cls_meta(c)); return true;
        case RT_WK_DICT: *out = cls_dict_snapshot(c); return true;
        case RT_WK_DOC: *out = rt_val_none(); return true;
        case RT_WK_MODULE: { extern int rt_class_is_builtin(rt_class *c); *out = cstr_val(rt_class_is_builtin(c) ? "builtins" : "__main__"); return true; }
        case RT_WK_BASES: {
            int32_t nb = (c->nbases == 0 && c != &object_cls) ? 1 : c->nbases;
            rt_tuple *t = rt_tuple_new(nb);
            for (int32_t i = 0; i < c->nbases; i++) t->items[i] = rt_val_class(c->bases[i]);
            if (c->nbases == 0 && nb == 1) t->items[0] = rt_val_class(&object_cls);
            *out = rt_val_tuple(t);
            return true;
        }
        case RT_WK_MRO: {
            rt_tuple *t = rt_tuple_new(c->nmro + (c == &object_cls ? 0 : 1));
            for (int32_t i = 0; i < c->nmro; i++) t->items[i] = rt_val_class(c->mro[i]);
            if (c != &object_cls) t->items[c->nmro] = rt_val_class(&object_cls);
            *out = rt_val_tuple(t);
            return true;
        }
        case RT_WK_MRO_METHOD:
            *out = c == &rt_type_type ? rt_val_func(&type_fn_mro) : rt_bound_new(rt_val_class(c), rt_val_func(&type_fn_mro));
            return true;
        default: break;
        }
    }
done:
    if (cacheable) {
        mro_cache_ent *ce = &mro_cache[slot];
        ce->epoch = mro_epoch;
        ce->cls = c;
        ce->name = n;
        ce->val = v;
        ce->mode = MRO_MODE_CLASS;
        ce->res = found;
    }
    if (found) { *out = v; return true; }
    return false;
}

static rt_val func_dunder_get(rt_val *a, int64_t n)
{
    if (n < 2 || n > 3) rt_fail("TypeError", "function.__get__() takes 1 or 2 arguments");
    if (a[1].tag == RT_T_NONE) return a[0];
    return rt_bound_new(a[1], a[0]);
}
rt_func func_fn_get = { .fn = func_dunder_get, .name = "function.__get__", .nparams = -1 };

static bool func_find(const rt_func *f, const rt_name *n, rt_val *out)
{
    if (!(n->flags & RT_NMF_DUNDER)) {
        ntab **t = func_attrs(f, false);
        const ntab_ent *e = t ? ntab_find(*t, n) : NULL;
        if (e) { *out = e->v; return true; }
        return false;
    }
    if (n->wk == RT_WK_DICT) {
        ntab **tp = func_attrs(f, true);
        ntab *t = *tp;
        if (t && t->dict) { *out = rt_val_dict(t->dict); return true; }
        rt_dict *d = rt_dict_new();
        if (t && t->cap) {
            const ntab_ent **order = rt_alloc((size_t)t->cap * sizeof *order);
            int64_t cnt = 0;
            for (int64_t i = 0; i < t->cap; i++) {
                const ntab_ent *e = &t->ent[i];
                if (e->name && e->name != &ntab_tomb) order[cnt++] = e;
            }
            for (int64_t i = 1; i < cnt; i++) {
                const ntab_ent *key = order[i];
                int64_t j = i - 1;
                while (j >= 0 && order[j]->seq > key->seq) { order[j + 1] = order[j]; j--; }
                order[j + 1] = key;
            }
            for (int64_t i = 0; i < cnt; i++) rt_dict_set(d, ntab_key(order[i]->name), order[i]->v);
        }
        if (!t) {
            t = rt_alloc_kind(sizeof *t, RT_GCK_NTAB);
            *tp = t;
            rt_gc_wb(tp);
        }
        t->dict = d;
        rt_gc_wb(t);
        t->ent = NULL;
        t->cap = t->used = t->live = 0;
        *out = rt_val_dict(d);
        return true;
    }
    ntab **t = func_attrs(f, false);
    const ntab_ent *e = t ? ntab_find(*t, n) : NULL;
    if (e) { *out = e->v; return true; }
    switch (n->wk) {
    case RT_WK_NAME: *out = cstr_val(func_short_name(f)); return true;
    case RT_WK_QUALNAME: *out = cstr_val(f->name ? f->name : "?"); return true;
    case RT_WK_DOC: *out = rt_val_none(); return true;                      /* the docstring of a function is not kept (GAPS.md) */
    case RT_WK_MODULE: *out = cstr_val("__main__"); return true;
    case RT_WK_GET: *out = rt_bound_new(rt_val_func((rt_func *)f), rt_val_func(&func_fn_get)); return true;
    default: break;
    }
    if (is_name(n, "__defaults__")) { *out = f->ndefaults > 0 ? rt_val_tuple(rt_tuple_from(f->ndefaults, f->defaults)) : rt_val_none(); return true; }
    if (is_name(n, "__kwdefaults__")) { *out = rt_val_none(); return true; }
    if (is_name(n, "__globals__")) {
        rt_val gd = rt_val_dict(rt_globals_dict());
        ntab_put(func_attrs(f, true), n, gd);
        *out = gd;
        return true;
    }
    if (is_name(n, "__type_params__")) { *out = rt_val_tuple(rt_tuple_from(0, NULL)); return true; }
    if (is_name(n, "__annotate__")) { *out = rt_val_none(); return true; }
    if (is_name(n, "__annotations__")) {
        const ntab_ent *ae = t ? ntab_find(*t, rt_name_c("__annotate__")) : NULL;
        if (ae && ae->v.tag != RT_T_NONE) {
            rt_val fmt = rt_val_int(1);
            rt_val r = rt_val_call(ae->v, &fmt, 1);
            if (r.tag != RT_T_DICT) rt_fail_fmt("TypeError", "__annotate__ returned non-dict of type '%s'", tag_name(r));
            *out = r;
            return true;
        }
        rt_val ad = rt_val_dict(rt_dict_new());
        ntab_put(func_attrs(f, true), n, ad);
        *out = ad;
        return true;
    }
    if (is_name(n, "__code__")) {
        rt_obj *co = rt_obj_new(&rt_type_code, sizeof(rt_obj));
        rt_val cv = rt_val_obj(co);
        int64_t npos = f->nparams > 0 ? f->nparams : 0;
        int64_t nkw = f->sig ? f->sig->nkwonly : 0;
        int64_t has_va = (f->sig && f->sig->varargs) ? 1 : 0;
        int64_t has_vkw = (f->sig && f->sig->varkw) ? 1 : 0;
        int64_t nvars = npos + nkw + has_va + has_vkw;
        rt_tuple *vnames = rt_tuple_new(nvars);
        int64_t vi = 0;
        for (int64_t i = 0; i < npos + nkw; i++) {
            if (f->pnames && f->pnames[i]) {
                vnames->items[vi++] = cstr_val(f->pnames[i]);
            } else {
                char buf[32];
                snprintf(buf, sizeof buf, "arg%lld", (long long)i);
                vnames->items[vi++] = cstr_val(buf);
            }
        }
        if (has_va) vnames->items[vi++] = cstr_val("args");
        if (has_vkw) vnames->items[vi++] = cstr_val("kwargs");
        rt_val empty_t = rt_val_tuple(rt_tuple_empty());
        ntab_put((ntab **)&co->extra, rt_name_c("co_name"), cstr_val(func_short_name(f)));
        ntab_put((ntab **)&co->extra, rt_name_c("co_qualname"), cstr_val(f->name ? f->name : "?"));
        ntab_put((ntab **)&co->extra, rt_name_c("co_filename"), cstr_val("<compiled>"));
        ntab_put((ntab **)&co->extra, rt_name_c("co_firstlineno"), rt_val_int(1));
        ntab_put((ntab **)&co->extra, rt_name_c("co_argcount"), rt_val_int(npos));
        ntab_put((ntab **)&co->extra, rt_name_c("co_posonlyargcount"), rt_val_int(f->sig ? f->sig->nposonly : 0));
        ntab_put((ntab **)&co->extra, rt_name_c("co_kwonlyargcount"), rt_val_int(nkw));
        ntab_put((ntab **)&co->extra, rt_name_c("co_nlocals"), rt_val_int(nvars));
        ntab_put((ntab **)&co->extra, rt_name_c("co_flags"), rt_val_int((has_va ? 4 : 0) | (has_vkw ? 8 : 0) | f->co_flags));
        ntab_put((ntab **)&co->extra, rt_name_c("co_varnames"), rt_val_tuple(vnames));
        ntab_put((ntab **)&co->extra, rt_name_c("co_consts"), empty_t);
        ntab_put((ntab **)&co->extra, rt_name_c("co_names"), empty_t);
        ntab_put((ntab **)&co->extra, rt_name_c("co_freevars"), empty_t);
        ntab_put((ntab **)&co->extra, rt_name_c("co_cellvars"), empty_t);
        ntab_put((ntab **)&co->extra, rt_name_c("co_code"), rt_bytes_lit("", 0));
        ntab_put(func_attrs(f, true), n, cv);
        *out = cv;
        return true;
    }
    if (is_name(n, "__get__")) { *out = rt_bound_new(rt_val_func((rt_func *)f), rt_val_func(&func_fn_get)); return true; }
    return false;
}

/* What every CPython instance has through `object`: hasattr is true; a value canopy cannot give aborts (it exists, but is not supported). */
static const char *const object_attrs[] = {
    "__delattr__", "__dict__", "__dir__", "__doc__", "__eq__", "__firstlineno__", "__format__", "__ge__", "__getattribute__",
    "__getstate__", "__gt__", "__hash__", "__init__", "__init_subclass__", "__le__", "__lt__", "__ne__", "__new__", "__reduce__",
    "__reduce_ex__", "__repr__", "__setattr__", "__sizeof__", "__static_attributes__", "__str__", "__subclasshook__", NULL };

bool object_attr(rt_val recv, const rt_name *n, bool probe, rt_val *out)
{
    if (is_name(n, "__module__")) { if (!probe) *out = cstr_val("__main__"); return true; }
    if (is_name(n, "__weakref__")) { if (!probe) *out = rt_val_none(); return true; }
    if (is_name(n, "__doc__")) { if (!probe) *out = rt_val_none(); return true; }
    if (!name_in(n->s.p, object_attrs)) return false;
    if (!probe && obj_native_attr(recv, n, out)) return true;
    if (!probe) rt_fail_fmt("NotImplementedError", "the value of the attribute '%s' of an instance is not supported", n->s.p);
    return true;
}
static int ntab_seq_cmp(const void *a, const void *b)
{
    int64_t x = (*(const ntab_ent *const *)a)->seq, y = (*(const ntab_ent *const *)b)->seq;
    return x < y ? -1 : x > y;
}

/* an instance of a built-in exception class holds attributes of the C side (errno, the value of a StopIteration, ...) in its table */
static bool obj_hidden_attrs(rt_class *c) { return rt_class_is_subclass(c, &rt_exc_OSError) || rt_class_is_subclass(c, &rt_exc_StopIteration); }
static bool obj_hidden_name(const rt_name *n)
{
    return n->s.p[0] == '\1' || strcmp(n->s.p, "errno") == 0 || strcmp(n->s.p, "strerror") == 0 || strcmp(n->s.p, "filename") == 0 ||
           strcmp(n->s.p, "filename2") == 0 || strcmp(n->s.p, "characters_written") == 0 || strcmp(n->s.p, "value") == 0;
}

/* does an instance of c keep attributes in C struct fields (a class that is not a hierarchy class)? */
static bool cls_has_fields(rt_class *c)
{
    class_ready(c);
    for (int32_t k = 0; k < c->nmro; k++) if (c->mro[k]->nfields > 0) return true;
    return false;
}

/* `o.__dict__` of an instance: the table of its attributes becomes a dict, in the order the attributes were first set (as CPython's), and
 * that dict then holds the attributes: a change through it is a change of the instance and the other way round. An instance that keeps
 * attributes in C struct fields (a class compiled without run-time dispatch; the compiler makes every class a hierarchy class when the
 * program reads an instance `__dict__`, so it is reached only through a computed attribute name) and an instance of an OSError or
 * StopIteration class get a copy of their attributes: a change of such a dict is not seen by the instance (GAPS.md). */
static rt_val obj_dict(rt_obj *o)
{
    ntab *t = (ntab *)o->extra;
    if (t && t->dict) return rt_val_dict(t->dict);
    rt_class *c = o->cls;
    class_ready(c);
    rt_dict *d = rt_dict_new();
    bool copy = obj_hidden_attrs(c);
    for (int32_t k = 0; k < c->nmro; k++) {
        rt_class *m = c->mro[k];
        for (int32_t i = 0; i < m->nfields; i++) {
            if (!field_present(o, &m->fields[i])) continue;
            rt_val key = ntab_key(m->fields[i].id);
            if (!rt_dict_has(d, key)) rt_dict_set(d, key, *field_ref(o, &m->fields[i]));
            copy = true;
        }
    }
    int64_t n = 0;
    if (t && t->cap) {
        const ntab_ent **order = rt_alloc((size_t)t->cap * sizeof *order);
        for (int64_t i = 0; i < t->cap; i++) {
            const ntab_ent *e = &t->ent[i];
            if (e->name && e->name != &ntab_tomb) order[n++] = e;
        }
        qsort(order, (size_t)n, sizeof *order, ntab_seq_cmp);
        for (int64_t i = 0; i < n; i++) {
            if (obj_hidden_attrs(c) && obj_hidden_name(order[i]->name)) continue;
            rt_dict_set(d, ntab_key(order[i]->name), order[i]->v);
        }
    }
    if (copy) return rt_val_dict(d);
    if (!t) {
        t = rt_alloc_kind(sizeof *t, RT_GCK_NTAB);
        o->extra = t;
        rt_gc_wb(o);
    }
    t->dict = d;
    rt_gc_wb(t);
    t->ent = NULL;
    t->cap = t->used = t->live = 0;
    return rt_val_dict(d);
}

/* `o.__dict__ = d`: the instance now uses the dict d itself; in the copy cases of obj_dict its string keys are set one by one */
static void obj_dict_assign(rt_obj *o, rt_dict *d)
{
    rt_class *c = o->cls;
    ntab *t = (ntab *)o->extra;
    if (!t) {
        t = rt_alloc_kind(sizeof *t, RT_GCK_NTAB);
        o->extra = t;
        rt_gc_wb(o);
    }
    if (!cls_has_fields(c) && !obj_hidden_attrs(c)) {
        t->dict = d;
        rt_gc_wb(t);
        t->ent = NULL;
        t->cap = t->used = t->live = 0;
        return;
    }
    for (int64_t i = 0; i < d->nent; i++) {
        const rt_dict_entry *e = &d->ent[i];
        if (e->key.tag != RT_T_STR) continue;
        ntab_put((ntab **)&o->extra, rt_name_intern(*e->key.v.s), e->value);
    }
}

/* `o.__class__ = C`: allowed between two classes of the program whose instances have the same layout (no C struct fields on either) */
static bool obj_class_swap(rt_obj *o, rt_class *nc)
{
    extern int rt_class_is_builtin(rt_class *c);
    rt_class *oc = o->cls;
    if (cls_has_fields(nc) || cls_has_fields(oc)) return false;
    bool ok_mod = rt_class_is_subclass(oc, &rt_native_module_class) && rt_class_is_subclass(nc, &rt_native_module_class);
    if (!ok_mod && (rt_class_is_builtin(nc) || rt_class_is_builtin(oc))) return false;
    size_t osz = oc->size ? oc->size : sizeof(rt_obj);
    size_t nsz = nc->size ? nc->size : sizeof(rt_obj);
    if (osz != nsz || oc->is_exc != nc->is_exc) return false;
    o->cls = nc;
    rt_gc_wb(o);
    return true;
}

static rt_class rt_super_cls;
static bool super_obj_attr(rt_val recv, const rt_name *n, rt_val *out);
static bool super_attr_lookup(rt_class *cls, rt_val self, const rt_name *n, rt_val *out);

static bool attr_lookup_impl(rt_val recv, const rt_name *n, rt_val *out, bool raw)      /* out == NULL: presence only */
{
    rt_val tmp;
    bool probe = out == NULL;
    if (!out) out = &tmp;
    switch (recv.tag) {
    case RT_T_OBJ: {
        if (recv.v.o->cls == &rt_super_cls) {
            return super_obj_attr(recv, n, out);
        }
        if (!raw && (class_ready(recv.v.o->cls), cls_has_getattribute(recv.v.o->cls))) {
            rt_val gat;
            if (mro_method(recv.v.o->cls, rt_wk(RT_WK_GETATTRIBUTE), &gat)) {
                rt_val arg = rt_val_str(n->s);
                rt_try t;
                rt_try_push(&t);
                if (RT_SETJMP(t.jb) == 0) {
                    rt_val r = call_self(gat, recv, &arg, 1);
                    rt_try_pop(&t);
                    *out = r;
                    return true;
                }
                rt_val exc = rt_try_caught(&t);
                if (rt_exc_match(exc, &rt_exc_AttributeError)) {
                    rt_val ga;
                    if (mro_method(recv.v.o->cls, rt_wk(RT_WK_GETATTR), &ga)) {
                        rt_try t2;
                        rt_try_push(&t2);
                        if (RT_SETJMP(t2.jb) == 0) {
                            rt_val r = call_self(ga, recv, &arg, 1);
                            rt_try_pop(&t2);
                            *out = r;
                            return true;
                        }
                        rt_val exc2 = rt_try_caught(&t2);
                        if (rt_exc_match(exc2, &rt_exc_AttributeError)) {
                            if (probe) return false;
                            rt_raise_val(exc2);
                        }
                        rt_raise_val(exc2);
                    }
                    if (probe) return false;
                    rt_raise_val(exc);
                }
                rt_raise_val(exc);
            }
        }
        bool bind;
        if (!obj_find(recv, n, out, &bind)) {
            if (descr_live && n->wk == RT_WK_ISABSTRACTMETHOD && descr_isabstract(recv, out)) return true;
            if (n->wk == RT_WK_DICT) {
                if (rt_cls_ops && rt_cls_ops->slots_deny(recv.v.o->cls, n)) return false;   /* an instance of a class with __slots__ has no __dict__ */
                if (!probe) *out = obj_dict(recv.v.o);
                return true;
            }
            if (object_attr(recv, n, probe, out)) return true;
            if (rt_cls_ops) {
                rt_val pv = rt_cls_ops->pl_self(recv);
                if (pv.tag != RT_T_OBJ && builtin_attr(pv, n, probe ? NULL : out)) return true;
            }
            rt_val ga;
            if (!raw && cls_live && mro_method(recv.v.o->cls, rt_wk(RT_WK_GETATTR), &ga)) {
                rt_val arg = rt_val_str(n->s);
                rt_try t;
                rt_try_push(&t);
                if (RT_SETJMP(t.jb) == 0) {
                    rt_val r = call_self(ga, recv, &arg, 1);
                    rt_try_pop(&t);
                    *out = r;
                    return true;
                }
                rt_val exc = rt_try_caught(&t);
                if (rt_exc_match(exc, &rt_exc_AttributeError)) return false;
                rt_raise_val(exc);
            }
            if (!raw && n->wk != RT_WK_GETATTR && (recv.v.o->cls->ready & RT_CLS_MODULE)) {
                rt_val mga;
                if (rt_obj_extra_get(recv.v.o, rt_wk(RT_WK_GETATTR), &mga)) {
                    rt_val arg = rt_val_str(n->s);
                    rt_try t;
                    rt_try_push(&t);
                    if (RT_SETJMP(t.jb) == 0) {
                        rt_val r = rt_val_call(mga, &arg, 1);
                        rt_try_pop(&t);
                        if (!probe) *out = r;
                        return true;
                    }
                    rt_val exc = rt_try_caught(&t);
                    if (rt_exc_match(exc, &rt_exc_AttributeError)) return false;
                    rt_raise_val(exc);
                }
            }
            return false;
        }
        if (bind) {
            if (out->tag == RT_T_FUNC) {
                if (!(out->v.fn->has_env & RT_FUNC_NOBIND)) *out = rt_bound_new(recv, *out);
                return true;
            }
            if (out->tag != RT_T_OBJ) return true;
            rt_val ga;
            bool has_ga = !raw && cls_live && cls_has_getattr(recv.v.o->cls) && mro_method(recv.v.o->cls, rt_wk(RT_WK_GETATTR), &ga);
            if (!probe && !has_ga) {
                *out = bind_func(recv, *out);
                return true;
            }
            rt_try t;
            rt_try_push(&t);
            if (RT_SETJMP(t.jb) == 0) {
                rt_val r = bind_func(recv, *out);
                rt_try_pop(&t);
                *out = r;
                return true;
            }
            rt_val exc = rt_try_caught(&t);
            if (rt_exc_match(exc, &rt_exc_AttributeError)) {
                if (has_ga) {
                    rt_val arg = rt_val_str(n->s);
                    rt_try t2;
                    rt_try_push(&t2);
                    if (RT_SETJMP(t2.jb) == 0) {
                        rt_val r = call_self(ga, recv, &arg, 1);
                        rt_try_pop(&t2);
                        *out = r;
                        return true;
                    }
                    rt_val exc2 = rt_try_caught(&t2);
                    if (rt_exc_match(exc2, &rt_exc_AttributeError)) return false;
                    rt_raise_val(exc2);
                }
                if (probe) return false;
            }
            rt_raise_val(exc);
        }
        return true;
    }
    case RT_T_CLASS: {
        bool found = class_find(recv.v.c, n, out);
        if (found) {
            if (out->tag == RT_T_OBJ) {
                if (descr_live && descr_kind(*out) != 0) {
                    *out = descr_get(*out, rt_val_none(), false, recv.v.c);
                    return true;
                }
                rt_val get_fn;
                if (cls_live && mro_method(out->v.o->cls, rt_wk(RT_WK_GET), &get_fn)) {
                    rt_val args[2] = { rt_val_none(), recv };
                    rt_try t;
                    rt_try_push(&t);
                    if (RT_SETJMP(t.jb) == 0) {
                        rt_val r = call_self(get_fn, *out, args, 2);
                        rt_try_pop(&t);
                        *out = r;
                        return true;
                    }
                    rt_val exc = rt_try_caught(&t);
                    if (!rt_exc_match(exc, &rt_exc_AttributeError)) rt_raise_val(exc);
                    found = false;
                }
            }
            if (found) return true;
        }
        if (rt_cls_ops) {
            rt_try t;
            rt_try_push(&t);
            if (RT_SETJMP(t.jb) == 0) {
                bool ok = rt_cls_ops->meta_attr(recv, n, out);
                rt_try_pop(&t);
                if (ok) return true;
            } else {
                rt_val exc = rt_try_caught(&t);
                if (!rt_exc_match(exc, &rt_exc_AttributeError)) rt_raise_val(exc);
            }
            rt_class *m = cls_meta(recv.v.c);
            rt_val ga;
            if (m != &rt_type_type && mro_method(m, rt_wk(RT_WK_GETATTR), &ga)) {
                rt_val arg = rt_val_str(n->s);
                rt_try t2;
                rt_try_push(&t2);
                if (RT_SETJMP(t2.jb) == 0) {
                    rt_val r = call_self(ga, recv, &arg, 1);
                    rt_try_pop(&t2);
                    *out = r;
                    return true;
                }
                rt_val exc2 = rt_try_caught(&t2);
                if (rt_exc_match(exc2, &rt_exc_AttributeError)) {
                    if (probe) return false;
                    rt_raise_val(exc2);
                }
                rt_raise_val(exc2);
            }
        }
        return false;
    }
    case RT_T_FUNC:
        if (n->wk == RT_WK_CLASS) { *out = rt_val_class(&rt_type_function); return true; }
        return func_find(recv.v.fn, n, out);
    case RT_T_BOUND:
        if (n->wk == RT_WK_CLASS) { *out = rt_val_class(&rt_type_method); return true; }
        if (n->wk == RT_WK_SELF) { *out = recv.v.m->self; return true; }
        if (n->wk == RT_WK_FUNC) { *out = recv.v.m->fn; return true; }
        return recv.v.m->fn.tag == RT_T_FUNC && func_find(recv.v.m->fn.v.fn, n, out);
    default:
        if (n->wk == RT_WK_CLASS) { *out = recv.tag == RT_T_BIG ? rt_val_class(&rt_type_int) : rt_val_type(recv); return true; }   /* x.__class__ of a builtin value */
        return builtin_attr(recv, n, out == &tmp ? NULL : out);
    }
}

static _Noreturn void attr_fail(rt_val recv, const rt_name *n)
{
    if (recv.tag == RT_T_OBJ) {
        sg_hint_cls = recv.v.o->cls;
        sg_hint_recv = recv;
        rt_fail_fmt("AttributeError", "'%s' object has no attribute '%s'", recv.v.o->cls->name, n->s.p);
    }
    if (recv.tag == RT_T_CLASS) rt_attr_fail_class(recv.v.c, n->s.p);
    rt_fail_fmt("AttributeError", "'%s' object has no attribute '%s'", tag_name(recv), n->s.p);
}

rt_val rt_val_getattr(rt_val o, const rt_name *name)
{
    rt_val out;
    if (!attr_lookup(o, name, &out)) attr_fail(o, name);
    return out;
}

bool attr_lookup(rt_val recv, const rt_name *n, rt_val *out)
{
    return attr_lookup_impl(recv, n, out, false);
}

rt_val rt_raw_getattr(rt_val o, const rt_name *name)
{
    rt_val out;
    if (!attr_lookup_impl(o, name, &out, true)) attr_fail(o, name);
    return out;
}

/* ---------- super() ---------- */

/* the attribute n of `self` found on the MRO of its class after `cls` (the class of the super() call); *bind: a function found there binds to self */
bool super_find(rt_class *cls, rt_val self, const rt_name *n, rt_val *out, bool *bind)
{
    rt_class *t = self.tag == RT_T_OBJ ? self.v.o->cls : self.tag == RT_T_CLASS ? self.v.c : NULL;
    if (!t) rt_fail("TypeError", "super(type, obj): obj must be an instance or subtype of type");
    class_ready(t);
    int32_t k = 0;
    while (k < t->nmro && t->mro[k] != cls) k++;
    if (k == t->nmro && cls_live && self.tag == RT_T_CLASS) {      /* a metaclass method: the receiver is a class and the mro is its metaclass's */
        t = cls_meta(self.v.c);
        class_ready(t);
        k = 0;
        while (k < t->nmro && t->mro[k] != cls) k++;
    }
    if (k == t->nmro) rt_fail("TypeError", "super(type, obj): obj must be an instance or subtype of type");
    *bind = true;
    for (k++; k < t->nmro; k++) {
        rt_class *m = t->mro[k];
        for (int32_t i = 0; i < m->nslots; i++) if (m->slots[i].id == n && m->slots[i].set) { *out = m->slots[i].fn; return true; }
        for (int32_t i = 0; i < m->ncattrs; i++) if (m->cattrs[i].id == n && m->cattrs[i].present) { *out = m->cattrs[i].value; return true; }
        const ntab_ent *e = ntab_find((const ntab *)m->extra, n);
        if (e) { *out = e->v; return true; }
        if (rt_cls_ops && rt_cls_ops->pl_member(m, n, out)) return true;
    }
    return false;
}

/* super(C, cls).name where the receiver is a class (the first argument of a classmethod): a classmethod binds to cls, a staticmethod gives its
 * function, anything else (a plain function, a property object) stays unbound, as in CPython */
rt_val super_class_get(rt_val cls, rt_val v)
{
    int k = descr_live ? descr_kind(v) : 0;
    if (k == 2 || k == 3) return descr_get(v, rt_val_none(), false, cls.v.c);
    return v;
}

static rt_val super_object_init(const rt_name *n, int64_t nargs)
{
    if (nargs > 0) rt_fail("TypeError", "object.__init__() takes exactly one argument (the instance to initialize)");
    (void)n;
    return rt_val_none();
}

rt_val rt_super_call(rt_class *cls, rt_val self, const rt_name *n, rt_val *args, int64_t nargs)
{
    rt_val fn;
    bool bind;
    if (super_find(cls, self, n, &fn, &bind)) {
        if (self.tag == RT_T_CLASS && !(cls_live && !rt_class_is_subclass(self.v.c, cls))) return rt_val_call(super_class_get(self, fn), args, nargs);
        if (descr_live && descr_kind(fn) != 0) return rt_val_call(bind_func(self, fn), args, nargs);
        if (fn.tag == RT_T_FUNC && (fn.v.fn->has_env & RT_FUNC_NOBIND)) return rt_val_call(fn, args, nargs);
        return call_self(fn, self, args, nargs);
    }
    if (rt_cls_ops) {
        rt_val made;
        if (rt_cls_ops->super_fallback(self, n, args, nargs, &made)) return made;
    }
    if (is_name(n, "__init__")) return super_object_init(n, nargs);
    if (n->wk == RT_WK_DIR && nargs == 0) return rt_dir_default(self);
    rt_fail_fmt("AttributeError", "'super' object has no attribute '%s'", n->s.p);
}

rt_val rt_super_attr(rt_class *cls, rt_val self, const rt_name *n)
{
    rt_val out;
    if (super_attr_lookup(cls, self, n, &out)) return out;
    rt_fail_fmt("AttributeError", "'super' object has no attribute '%s'", n->s.p);
}

typedef struct { rt_obj hdr; rt_class *type; rt_val self; rt_class *self_class; } rt_super_obj;

static rt_val super_obj_init_wrap(rt_val *a, int64_t n)
{
    (void)a;
    if (n > 1) rt_fail("TypeError", "object.__init__() takes exactly one argument (the instance to initialize)");
    return rt_val_none();
}

static rt_func super_obj_init_fn = { .fn = super_obj_init_wrap, .name = "__init__", .nparams = -1 };

static rt_val super_obj_repr(rt_val *a, int64_t n)
{
    (void)n;
    rt_super_obj *so = (rt_super_obj *)a[0].v.o;
    size_t mark = g_sb.len;
    sb_puts("<super: <class '");
    sb_puts(so->type->name);
    sb_puts("'>, <");
    sb_puts(so->self_class ? so->self_class->name : "NULL");
    sb_puts(" object>>");
    return rt_val_str(sb_take(mark));
}

static rt_func super_obj_repr_fn = { .fn = super_obj_repr, .name = "__repr__", .nparams = 1 };
static rt_slot super_obj_slots[] = { RT_SLOT("__repr__") };
static rt_class rt_super_cls = { .name = "super", .size = sizeof(rt_super_obj), .slots = super_obj_slots, .nslots = 1 };
static bool super_cls_ready;

static bool super_attr_lookup(rt_class *cls, rt_val self, const rt_name *n, rt_val *out)
{
    rt_val fn;
    bool bind;
    if (super_find(cls, self, n, &fn, &bind)) {
        if (self.tag != RT_T_CLASS) { *out = bind_func(self, fn); return true; }
        if (cls_live && !rt_class_is_subclass(self.v.c, cls)) { *out = fn.tag == RT_T_FUNC ? rt_bound_new(self, fn) : fn; return true; }
        *out = super_class_get(self, fn);
        return true;
    }
    if (rt_cls_ops && rt_cls_ops->super_attr_fallback(self, n, out)) return true;
    if (n->wk == RT_WK_INIT) { *out = rt_bound_new(self, rt_val_func(&super_obj_init_fn)); return true; }
    return false;
}

static bool super_obj_attr(rt_val recv, const rt_name *n, rt_val *out)
{
    rt_super_obj *so = (rt_super_obj *)recv.v.o;
    switch (n->wk) {
    case RT_WK_THISCLASS: *out = rt_val_class(so->type); return true;
    case RT_WK_SELF: *out = so->self; return true;
    case RT_WK_SELF_CLASS: *out = rt_val_class(so->self_class); return true;
    case RT_WK_CLASS: *out = rt_val_class(&rt_super_cls); return true;
    case RT_WK_REPR: *out = rt_bound_new(recv, rt_val_func(&super_obj_repr_fn)); return true;
    default: break;
    }
    return super_attr_lookup(so->type, so->self, n, out);
}

rt_val rt_super_new(rt_class *cls, rt_val self)
{
    rt_class *t = self.tag == RT_T_OBJ ? self.v.o->cls : self.tag == RT_T_CLASS ? self.v.c : NULL;
    if (!t) rt_fail("TypeError", "super(type, obj): obj must be an instance or subtype of type");
    class_ready(t);
    int32_t k = 0;
    while (k < t->nmro && t->mro[k] != cls) k++;
    if (k == t->nmro && cls_live && self.tag == RT_T_CLASS) {
        t = cls_meta(self.v.c);
        class_ready(t);
        k = 0;
        while (k < t->nmro && t->mro[k] != cls) k++;
    }
    if (k == t->nmro) rt_fail("TypeError", "super(type, obj): obj must be an instance or subtype of type");
    if (!super_cls_ready) {
        super_cls_ready = true;
        static const char *const names[] = { "__repr__" };
        rt_val f1 = rt_val_func(&super_obj_repr_fn);
        rt_class_define(&rt_super_cls, names, &f1, 1);
    }
    rt_super_obj *so = (rt_super_obj *)rt_obj_new(&rt_super_cls, sizeof *so);
    so->type = cls;
    so->self = self;
    so->self_class = t;
    return rt_val_obj(&so->hdr);
}

rt_val rt_super_new_v(rt_val cls, rt_val self)
{
    if (cls.tag != RT_T_CLASS) rt_fail("TypeError", "super(type, obj): type must be a class");
    return rt_super_new(cls.v.c, self);
}

/* ---------- special methods of user classes ---------- */

/* ---------- calls with keyword arguments ---------- */

static _Noreturn void kw_missing(const rt_func *fn, const bool *set)
{
    int64_t required = fn->nparams - fn->ndefaults, miss = 0;
    for (int64_t i = 0; i < required; i++) if (!set[i]) miss++;
    char b[24];
    size_t mark = g_sb.len;
    sb_puts(fn->name ? fn->name : "?");
    sb_puts("() missing ");
    sb_put(b, fmt_int(miss, b));
    sb_puts(miss == 1 ? " required positional argument: " : " required positional arguments: ");
    int64_t k = 0;
    for (int64_t i = 0; i < required; i++) {
        if (set[i]) continue;
        if (k > 0) sb_puts(miss == 2 ? " and " : k == miss - 1 ? ", and " : ", ");
        sb_putc('\'');
        sb_puts(fn->pnames ? fn->pnames[i] : "?");
        sb_putc('\'');
        k++;
    }
    rt_fail_str("TypeError", sb_take(mark));
}

rt_val call_func_kw(const rt_func *fn, rt_val *pos, int64_t npos, const char *const *kn, rt_val *kv, int64_t nkw)
{
    if (fn->sig) {
        int64_t n;
        rt_val sbuf[16];
        rt_val *full = bind_sig(fn, pos, npos, kn, kv, nkw, &n, sbuf, 16);
        return invoke_func(fn, full, n);
    }
    {
        rt_val native;
        if (rt_cls_ops && rt_cls_ops->native_kw(fn, pos, npos, kn, kv, nkw, &native)) return native;
    }
    if (fn->nparams < 0 || !fn->pnames) rt_fail_fmt("TypeError", "%s() takes no keyword arguments", fn->name ? fn->name : "?");
    int64_t n = fn->nparams;
    if (npos > n) arg_count_fail(fn, npos);
    rt_val fbuf[16];
    bool set_buf[32];
    rt_val *full = n <= 16 ? fbuf : rt_alloc((size_t)n * sizeof(rt_val));
    bool *set = n <= 32 ? set_buf : rt_alloc_atomic((size_t)n);
    if (n > 0) memset(set, 0, (size_t)n);
    for (int64_t i = 0; i < npos; i++) { full[i] = pos[i]; set[i] = true; }
    for (int64_t j = 0; j < nkw; j++) {
        int64_t idx = -1;
        for (int64_t i = 0; i < n; i++) if (strcmp(fn->pnames[i], kn[j]) == 0) { idx = i; break; }
        if (idx < 0) kw_unexpected(fn, kn[j], 0);
        if (set[idx]) rt_fail_fmt("TypeError", "%s() got multiple values for argument '%s'", fn->name ? fn->name : "?", kn[j]);
        full[idx] = kv[j];
        set[idx] = true;
    }
    int64_t required = n - fn->ndefaults;
    for (int64_t i = 0; i < n; i++) {
        if (set[i]) continue;
        if (i < required) kw_missing(fn, set);
        full[i] = fn->defaults[i - required];
    }
    return invoke_func(fn, full, n);
}

static rt_val type_construct_dict(rt_val *a, int64_t n);
static rt_val type_construct_sentinel_kw(rt_val *a, int64_t n, const char *const *kn, rt_val *kv, int64_t nkw);

rt_val rt_call_kw(rt_val f, rt_val *args, int64_t nargs, const char *const *kn, rt_val *kv, int64_t nkw)
{
    if (nkw == 0) return rt_val_call(f, args, nargs);
    switch (f.tag) {
    case RT_T_FUNC: return call_func_kw(f.v.fn, args, nargs, kn, kv, nkw);
    case RT_T_BOUND: {
        rt_val bout;
        if (bm_bound_call_kw(f.v.m->self, f.v.m->fn, args, nargs, kn, kv, nkw, &bout)) return bout;
        rt_val sbuf[16];
        rt_val *buf = nargs < 16 ? sbuf : rt_alloc((size_t)(nargs + 1) * sizeof(rt_val));
        buf[0] = f.v.m->self;
        for (int64_t i = 0; i < nargs; i++) buf[i + 1] = args[i];
        return rt_call_kw(f.v.m->fn, buf, nargs + 1, kn, kv, nkw);
    }
    case RT_T_CLASS: {
        rt_class *c = f.v.c;
        class_ready(c);
        rt_val init_fn;
        if (rt_cls_ops) {
            rt_val made;
            if (rt_cls_ops->construct_hook(c, args, nargs, kn, kv, nkw, &made)) return made;
        }
        if (c->is_exc && !rt_exc_inited) rt_exc_init();
        if (c == &rt_type_complex) return rt_complex_construct_kw(args, nargs, kn, kv, nkw);
        if (c == &rt_type_sentinel) return type_construct_sentinel_kw(args, nargs, kn, kv, nkw);
        if (c == &rt_type_dict || c == &rt_type_frozendict) {
            rt_val dv = type_construct_dict(args, nargs);
            for (int64_t i = 0; i < nkw; i++) {
                rt_str ks = { kn[i], (int64_t)strlen(kn[i]) };
                rt_dict_set(dv.v.d, rt_val_str(ks), kv[i]);
            }
            if (c == &rt_type_frozendict) dv.v.d->proxy = true;
            return dv;
        }
        bool has_init = !c->construct && mro_method(c, rt_wk(RT_WK_INIT), &init_fn);
        if (!has_init) rt_fail_fmt("TypeError", "%s() takes no arguments", c->name);
        rt_val self = c->is_exc ? exc_new_instance(c, args, nargs) : rt_cls_ops ? rt_cls_ops->alloc(c, args, nargs) : rt_val_obj(rt_obj_new(c, c->size));
        rt_enter();
        rt_val r = call_special_kw(self, c, init_fn, args, nargs, kn, kv, nkw);
        rt_leave();
        if (r.tag != RT_T_NONE) rt_fail_fmt("TypeError", "__init__() should return None, not '%s'", tag_name(r));
        return self;
    }
    case RT_T_OBJ: {
        rt_val fn;
        if (descr_live && descr_kind(f) == 3) return rt_call_kw(descr_static_fn(f), args, nargs, kn, kv, nkw);
        if (mro_method(f.v.o->cls, rt_wk(RT_WK_CALL), &fn)) {
            return call_special_kw(f, f.v.o->cls, fn, args, nargs, kn, kv, nkw);
        }
        rt_fail_fmt("TypeError", "'%s' object is not callable", tag_name(f));
    }
    default: rt_fail_fmt("TypeError", "'%s' object is not callable", tag_name(f));
    }
}

rt_class notimpl_cls = { .name = "NotImplementedType", .ready = RT_CLS_BUILTIN };
static rt_obj notimpl_obj = { &notimpl_cls, NULL };
rt_val rt_not_implemented(void) { return rt_val_obj(&notimpl_obj); }
rt_class ellipsis_cls = { .name = "ellipsis", .ready = RT_CLS_BUILTIN };
static rt_obj ellipsis_obj = { &ellipsis_cls, NULL };
rt_val rt_ellipsis(void) { return rt_val_obj(&ellipsis_obj); }

void rt_class_init(rt_class *c) { class_ready(c); }

/* The builtin types called through a class value (`key=int`, `f = float; f(x)`, `type(x)(y)`): CPython's argument counts, conversions and
 * errors. Called by name, int(s, base) and dict(a=1) are compile errors; keyword arguments through a value are one too. The one form that
 * is not modelled is type(name, bases, dict), which creates a class at run time (docs/GAPS.md). */
static _Noreturn void construct_too_many(const char *type, int64_t most, int64_t n)
{
    rt_fail_fmt("TypeError", "%s expected at most %lld argument%s, got %lld", type, (long long)most, most == 1 ? "" : "s", (long long)n);
}

static rt_val type_construct_int(rt_val *a, int64_t n)
{
    if (n == 0) return rt_val_int(0);
    if (n == 1) return rt_val_to_int(a[0]);
    if (n > 2) construct_too_many("int", 2, n);
    rt_val bv = a[1];
    if (bv.tag == RT_T_OBJ) {
        rt_val idx;
        if (obj_dunder_nm(bv, rt_wk(RT_WK_INDEX), NULL, 0, &idx) && (idx.tag == RT_T_INT || idx.tag == RT_T_BOOL || idx.tag == RT_T_BIG)) bv = idx;
        else if (rt_cls_ops && rt_cls_ops->pl_unwrap_tag(&bv, RT_T_INT)) { /* unwrapped int subclass */ }
    }
    if (bv.tag == RT_T_BIG) rt_fail("ValueError", "int() base must be >= 2 and <= 36, or 0");
    if (bv.tag != RT_T_INT && bv.tag != RT_T_BOOL) rt_fail_fmt("TypeError", "'%s' object cannot be interpreted as an integer", tag_name(a[1]));
    int64_t base = bv.tag == RT_T_BOOL ? (bv.v.b ? 1 : 0) : bv.v.i;
    if ((base != 0 && base < 2) || base > 36) rt_fail("ValueError", "int() base must be >= 2 and <= 36, or 0");
    if (a[0].tag == RT_T_STR) return rt_str_to_pint_base(*a[0].v.s, (int)base, 0);
    if (RT_BYTESLIKE_P(a[0])) {
        rt_str bs = { (const char *)a[0].v.by->p, a[0].v.by->len };
        return rt_str_to_pint_base(bs, (int)base, 1);
    }
    if (a[0].tag == RT_T_OBJ && rt_cls_ops) {
        rt_val su = a[0];
        if (rt_cls_ops->pl_unwrap_tag(&su, RT_T_STR)) return rt_str_to_pint_base(*su.v.s, (int)base, 0);
        if (rt_cls_ops->pl_unwrap_tag(&su, RT_T_BYTES) || rt_cls_ops->pl_unwrap_tag(&su, RT_T_BYTEARRAY)) {
            rt_str bs = { (const char *)su.v.by->p, su.v.by->len };
            return rt_str_to_pint_base(bs, (int)base, 1);
        }
    }
    rt_fail("TypeError", "int() can't convert non-string with explicit base");
}

static rt_val type_construct_float(rt_val *a, int64_t n)
{
    if (n > 1) construct_too_many("float", 1, n);
    return n == 0 ? rt_val_float(0.0) : rt_val_to_float(a[0]);
}

static rt_val type_construct_str(rt_val *a, int64_t n)
{
    if (n == 0) return cstr_val("");
    if (n == 1) return rt_val_str(rt_val_to_str(a[0]));
    if (n > 3) construct_too_many("str", 3, n);
    /* str(object, encoding, errors) decodes a bytes-like object; any other object ends in a TypeError */
    if (a[1].tag != RT_T_STR) rt_fail_fmt("TypeError", "str() argument 'encoding' must be str, not %s", tag_name(a[1]));
    if (n == 3 && a[2].tag != RT_T_STR) rt_fail_fmt("TypeError", "str() argument 'errors' must be str, not %s", tag_name(a[2]));
    if (RT_BYTESLIKE_P(a[0])) return rt_bytes_ops->decode_val(a[0], a + 1, n - 1);
    if (a[0].tag == RT_T_STR) rt_fail("TypeError", "decoding str is not supported");
    rt_fail_fmt("TypeError", "decoding to str: need a bytes-like object, %s found", tag_name(a[0]));
}

static rt_val type_construct_bool(rt_val *a, int64_t n)
{
    if (n > 1) construct_too_many("bool", 1, n);
    return n == 0 ? rt_val_bool(0) : rt_val_bool(rt_val_truthy(a[0]));
}

static rt_val type_construct_list(rt_val *a, int64_t n)
{
    if (n > 1) construct_too_many("list", 1, n);
    return n == 0 ? rt_val_list(rt_list_new()) : rt_val_to_list(a[0]);
}

static rt_val type_construct_tuple(rt_val *a, int64_t n)
{
    if (n > 1) construct_too_many("tuple", 1, n);
    return n == 0 ? rt_val_tuple(rt_tuple_new(0)) : rt_val_to_tuple(a[0]);
}

static rt_val type_construct_set(rt_val *a, int64_t n)
{
    if (n > 1) construct_too_many("set", 1, n);
    return n == 0 ? rt_set_empty(0) : rt_set_from(a[0], 0);
}

static rt_val type_construct_frozenset(rt_val *a, int64_t n)
{
    if (n > 1) construct_too_many("frozenset", 1, n);
    return n == 0 ? rt_set_empty(1) : rt_set_from(a[0], 1);
}

static rt_val type_construct_dict(rt_val *a, int64_t n)
{
    if (n > 1) construct_too_many("dict", 1, n);
    rt_dict *d = rt_dict_new();
    if (n == 1) dict_update_from(d, a[0]);
    return rt_val_dict(d);
}

static rt_val type_construct_none(rt_val *a, int64_t n)
{
    (void)a;
    if (n != 0) rt_fail("TypeError", "NoneType takes no arguments");
    return rt_val_none();
}

static rt_val type_construct_type(rt_val *a, int64_t n)
{
    if (n == 1) return rt_val_type(a[0]);
    if (n == 3) return cls_type_call(a, n);
    rt_fail("TypeError", "type() takes 1 or 3 arguments");
}

static rt_val type_construct_range(rt_val *a, int64_t n)
{
    if (n < 1) rt_fail("TypeError", "range expected at least 1 argument, got 0");
    if (n > 3) construct_too_many("range", 3, n);
    rt_pint v[3] = { rt_pi(0), rt_pi(0), rt_pi(1) };
    for (int64_t i = 0; i < n; i++) v[i] = rt_range_arg(a[i]);          /* an int of any size, a bool or an int subclass; anything else is the TypeError */
    if (n == 1) return rt_val_rangep(rt_pi(0), v[0], rt_pi(1));
    return rt_val_rangep(v[0], v[1], v[2]);
}

static rt_val type_construct_function(rt_val *a, int64_t n)
{
    if (n == 0) rt_fail("TypeError", "function() missing required argument 'code' (pos 1)");
    if (n == 1) rt_fail("TypeError", "function() missing required argument 'globals' (pos 2)");
    if (n > 6) construct_too_many("function", 6, n);
    rt_fail_fmt("TypeError", "function() argument 'code' must be code, not %s", tag_name(a[0]));     /* canopy has no code objects */
}

static rt_val type_construct_method(rt_val *a, int64_t n)
{
    if (n != 2) rt_fail_fmt("TypeError", "method expected 2 arguments, got %lld", (long long)n);
    bool callable = a[0].tag == RT_T_FUNC || a[0].tag == RT_T_BOUND || a[0].tag == RT_T_CLASS;
    rt_val ignore;
    if (a[0].tag == RT_T_OBJ && mro_method(a[0].v.o->cls, rt_name_c("__call__"), &ignore)) callable = true;
    if (!callable) rt_fail("TypeError", "first argument must be callable");
    if (a[1].tag == RT_T_NONE) rt_fail("TypeError", "instance must not be None");
    return rt_bound_new(a[1], a[0]);
}

static rt_val type_construct_view(rt_val *a, int64_t n)
{
    (void)a;
    (void)n;
    rt_fail("TypeError", "cannot create 'dict_keys' instances");
}

rt_class rt_type_int = { .name = "int", .construct = type_construct_int, .ready = RT_CLS_BUILTIN };
static rt_class *const bool_bases[] = { &rt_type_int };
rt_class rt_type_bool = { .name = "bool", .construct = type_construct_bool, .bases = bool_bases, .nbases = 1, .ready = RT_CLS_BUILTIN };
rt_class rt_type_float = { .name = "float", .construct = type_construct_float, .ready = RT_CLS_BUILTIN };
rt_class rt_type_str = { .name = "str", .construct = type_construct_str, .ready = RT_CLS_BUILTIN };
rt_class rt_type_list = { .name = "list", .construct = type_construct_list, .ready = RT_CLS_BUILTIN };
rt_class rt_type_dict = { .name = "dict", .construct = type_construct_dict, .ready = RT_CLS_BUILTIN };
rt_class rt_type_tuple = { .name = "tuple", .construct = type_construct_tuple, .ready = RT_CLS_BUILTIN };
rt_class rt_type_set = { .name = "set", .construct = type_construct_set, .ready = RT_CLS_BUILTIN };
rt_class rt_type_frozenset = { .name = "frozenset", .construct = type_construct_frozenset, .ready = RT_CLS_BUILTIN };
rt_class rt_type_NoneType = { .name = "NoneType", .construct = type_construct_none, .ready = RT_CLS_BUILTIN };
static rt_slot func_type_slots[] = {
    { "__get__", { RT_T_FUNC, { .fn = &func_fn_get } }, 1, 0, NULL },
};
rt_class rt_type_function = { .name = "function", .slots = func_type_slots, .nslots = 1, .construct = type_construct_function, .ready = RT_CLS_BUILTIN };
rt_class rt_type_method = { .name = "method", .construct = type_construct_method, .ready = RT_CLS_BUILTIN };
rt_class rt_type_type = { .name = "type", .construct = type_construct_type, .ready = RT_CLS_BUILTIN };
rt_class rt_type_range = { .name = "range", .construct = type_construct_range, .ready = RT_CLS_BUILTIN };
rt_class rt_type_view = { .name = "dict_keys", .construct = type_construct_view, .ready = RT_CLS_BUILTIN };
rt_class rt_type_view_values = { .name = "dict_values", .construct = type_construct_view, .ready = RT_CLS_BUILTIN };
rt_class rt_type_view_items = { .name = "dict_items", .construct = type_construct_view, .ready = RT_CLS_BUILTIN };

static rt_val type_construct_frozendict(rt_val *a, int64_t n)
{
    rt_val dv = type_construct_dict(a, n);
    dv.v.d->proxy = true;
    return dv;
}
rt_class rt_type_frozendict = { .name = "frozendict", .construct = type_construct_frozendict, .ready = RT_CLS_BUILTIN };
static rt_val type_construct_complex(rt_val *a, int64_t n) {
    return rt_complex_construct(a, n);
}
rt_class rt_type_complex = { .name = "complex", .construct = type_construct_complex, .ready = RT_CLS_BUILTIN };
static rt_val type_construct_super(rt_val *a, int64_t n) {
    if (n == 2) return rt_super_new_v(a[0], a[1]);
    rt_fail("NotImplementedError", "dynamic super() call through a value is not supported");
}
rt_class rt_type_super = { .name = "super", .construct = type_construct_super, .ready = RT_CLS_BUILTIN };
static rt_val type_construct_slice(rt_val *a, int64_t n) {
    if (n < 1 || n > 3) rt_fail_fmt("TypeError", "slice expected %s, got %lld", n < 1 ? "at least 1 argument" : "at most 3 arguments", (long long)n);
    rt_val start = rt_val_none(), stop = rt_val_none(), step = rt_val_none();
    if (n == 1) { stop = a[0]; }
    else { start = a[0]; stop = a[1]; if (n == 3) step = a[2]; }
    rt_obj *o = rt_obj_new(&rt_type_slice, sizeof(rt_obj));
    rt_val ov = rt_val_obj(o);
    rt_raw_setattr(ov, rt_name_c("start"), start);
    rt_raw_setattr(ov, rt_name_c("stop"), stop);
    rt_raw_setattr(ov, rt_name_c("step"), step);
    return ov;
}
static rt_val slice_repr_fn(rt_val *a, int64_t n) {
    (void)n;
    rt_val s0, s1, s2;
    if (!rt_slice_unpack(a[0], &s0, &s1, &s2)) return cstr_val("slice(None, None, None)");
    rt_str r = { "slice(", 6 };
    rt_str sep = { ", ", 2 };
    rt_str end = { ")", 1 };
    r = rt_str_concat(r, rt_val_repr(s0));
    r = rt_str_concat(r, sep);
    r = rt_str_concat(r, rt_val_repr(s1));
    r = rt_str_concat(r, sep);
    r = rt_str_concat(r, rt_val_repr(s2));
    r = rt_str_concat(r, end);
    return rt_val_str(r);
}
static rt_val slice_eq_fn(rt_val *a, int64_t n) {
    if (n != 2) return rt_not_implemented();
    rt_val a0, a1, a2, b0, b1, b2;
    if (!rt_slice_unpack(a[0], &a0, &a1, &a2) || !rt_slice_unpack(a[1], &b0, &b1, &b2)) return rt_not_implemented();
    return rt_val_bool(rt_val_eq(a0, b0) && rt_val_eq(a1, b1) && rt_val_eq(a2, b2));
}
static rt_val slice_hash_fn(rt_val *a, int64_t n) {
    (void)n;
    rt_val s[3];
    if (!rt_slice_unpack(a[0], &s[0], &s[1], &s[2])) return rt_val_int(0);
    return rt_val_int(rt_val_hash(rt_val_tuple(rt_tuple_from(3, s))));
}
static int64_t slice_idx_int(rt_val v, const char *err_msg, int *clamped) {
    if (clamped) *clamped = 0;
    if (v.tag == RT_T_INT) return v.v.i;
    if (v.tag == RT_T_BOOL) return v.v.b ? 1 : 0;
    if (v.tag == RT_T_BIG) {
        if (clamped) *clamped = v.v.bg->neg ? -1 : 1;
        return v.v.bg->neg ? INT64_MIN : INT64_MAX;
    }
    if (v.tag == RT_T_OBJ) {
        rt_val idx;
        if (obj_dunder_nm(v, rt_wk(RT_WK_INDEX), NULL, 0, &idx)) {
            if (idx.tag == RT_T_INT) return idx.v.i;
            if (idx.tag == RT_T_BOOL) return idx.v.b ? 1 : 0;
            if (idx.tag == RT_T_BIG) {
                if (clamped) *clamped = idx.v.bg->neg ? -1 : 1;
                return idx.v.bg->neg ? INT64_MIN : INT64_MAX;
            }
            rt_fail_fmt("TypeError", "__index__ returned non-int (type %s)", tag_name(idx));
        }
    }
    rt_fail("TypeError", err_msg);
}
static rt_val slice_indices_fn(rt_val *a, int64_t n) {
    if (n != 2) rt_fail_fmt("TypeError", "slice.indices() takes exactly one argument (%lld given)", (long long)(n - 1));
    int lclamp = 0;
    int64_t length = slice_idx_int(a[1], "'slice.indices' argument cannot be interpreted as an integer", &lclamp);
    if (lclamp < 0 || length < 0) rt_fail("ValueError", "length should not be negative");
    rt_val vs0, vs1, vs2;
    if (!rt_slice_unpack(a[0], &vs0, &vs1, &vs2)) rt_fail("TypeError", "descriptor 'indices' requires a 'slice' object");
    int step_clamp = 0;
    int64_t step = 1;
    if (vs2.tag != RT_T_NONE) {
        step = slice_idx_int(vs2, "slice indices must be integers or None or have an __index__ method", &step_clamp);
        if (step_clamp == 0 && step == 0) rt_fail("ValueError", "slice step cannot be zero");
    }
    bool neg = step_clamp < 0 || (step_clamp == 0 && step < 0);
    int64_t defstart = neg ? length - 1 : 0;
    int64_t defstop = neg ? -1 : length;
    int64_t start, stop;
    if (vs0.tag == RT_T_NONE) {
        start = defstart;
    } else {
        int sc = 0;
        start = slice_idx_int(vs0, "slice indices must be integers or None or have an __index__ method", &sc);
        if (sc < 0) start = neg ? -1 : 0;
        else if (sc > 0) start = neg ? length - 1 : length;
        else {
            if (start < 0) { start += length; if (start < 0) start = neg ? -1 : 0; }
            else if (start >= length) start = neg ? length - 1 : length;
        }
    }
    if (vs1.tag == RT_T_NONE) {
        stop = defstop;
    } else {
        int ec = 0;
        stop = slice_idx_int(vs1, "slice indices must be integers or None or have an __index__ method", &ec);
        if (ec < 0) stop = neg ? -1 : 0;
        else if (ec > 0) stop = neg ? length - 1 : length;
        else {
            if (stop < 0) { stop += length; if (stop < 0) stop = neg ? -1 : 0; }
            else if (stop >= length) stop = neg ? length - 1 : length;
        }
    }
    rt_val res[3] = { rt_val_int(start), rt_val_int(stop), step_clamp != 0 ? vs2 : rt_val_int(step) };
    return rt_val_tuple(rt_tuple_from(3, res));
}
static rt_func slice_f_repr = { .fn = slice_repr_fn, .name = "slice.__repr__", .nparams = -1 };
static rt_func slice_f_eq = { .fn = slice_eq_fn, .name = "slice.__eq__", .nparams = -1 };
static rt_func slice_f_hash = { .fn = slice_hash_fn, .name = "slice.__hash__", .nparams = -1 };
static rt_func slice_f_indices = { .fn = slice_indices_fn, .name = "slice.indices", .nparams = -1 };
static rt_slot slice_slots[] = {
    { "__repr__", { RT_T_FUNC, { .fn = &slice_f_repr } }, 1, 0, NULL },
    { "__eq__",   { RT_T_FUNC, { .fn = &slice_f_eq } },   1, 0, NULL },
    { "__hash__", { RT_T_FUNC, { .fn = &slice_f_hash } }, 1, 0, NULL },
    { "indices",  { RT_T_FUNC, { .fn = &slice_f_indices } }, 1, 0, NULL },
};
rt_class rt_type_slice = { .name = "slice", .slots = slice_slots, .nslots = 4, .construct = type_construct_slice, .ready = RT_CLS_BUILTIN };
rt_val rt_slice_new(rt_val start, rt_val stop, rt_val step) {
    rt_val a[3] = { start, stop, step };
    return type_construct_slice(a, 3);
}
bool rt_slice_unpack(rt_val v, rt_val *start, rt_val *stop, rt_val *step) {
    if (v.tag != RT_T_OBJ || v.v.o->cls != &rt_type_slice) return false;
    if (!rt_obj_extra_get(v.v.o, rt_name_c("start"), start)) *start = rt_val_none();
    if (!rt_obj_extra_get(v.v.o, rt_name_c("stop"), stop)) *stop = rt_val_none();
    if (!rt_obj_extra_get(v.v.o, rt_name_c("step"), step)) *step = rt_val_none();
    return true;
}
static rt_val sentinel_repr_fn(rt_val *a, int64_t n) {
    (void)n;
    rt_val r;
    if (a[0].tag == RT_T_OBJ && rt_obj_extra_get(a[0].v.o, rt_name_c("_repr"), &r) && r.tag == RT_T_STR) return r;
    return cstr_val("<sentinel>");
}
static rt_val sentinel_copy_fn(rt_val *a, int64_t n) { (void)n; return a[0]; }
static rt_val sentinel_deepcopy_fn(rt_val *a, int64_t n) { (void)n; return a[0]; }
static rt_val sentinel_reduce_fn(rt_val *a, int64_t n) {
    (void)n;
    rt_val r;
    if (a[0].tag == RT_T_OBJ && rt_obj_extra_get(a[0].v.o, rt_name_c("__name__"), &r) && r.tag == RT_T_STR) return r;
    return cstr_val("<sentinel>");
}
static rt_func sentinel_f_repr = { .fn = sentinel_repr_fn, .name = "sentinel.__repr__", .nparams = -1 };
static rt_func sentinel_f_copy = { .fn = sentinel_copy_fn, .name = "sentinel.__copy__", .nparams = -1 };
static rt_func sentinel_f_deepcopy = { .fn = sentinel_deepcopy_fn, .name = "sentinel.__deepcopy__", .nparams = -1 };
static rt_func sentinel_f_reduce = { .fn = sentinel_reduce_fn, .name = "sentinel.__reduce__", .nparams = -1 };
static rt_slot sentinel_slots[] = {
    { "__repr__", { RT_T_FUNC, { .fn = &sentinel_f_repr } }, 1, 0, NULL },
    { "__copy__", { RT_T_FUNC, { .fn = &sentinel_f_copy } }, 1, 0, NULL },
    { "__deepcopy__", { RT_T_FUNC, { .fn = &sentinel_f_deepcopy } }, 1, 0, NULL },
    { "__reduce__", { RT_T_FUNC, { .fn = &sentinel_f_reduce } }, 1, 0, NULL },
};
static rt_val type_construct_sentinel(rt_val *a, int64_t n) {
    return type_construct_sentinel_kw(a, n, NULL, NULL, 0);
}
static rt_val type_construct_sentinel_kw(rt_val *a, int64_t n, const char *const *kn, rt_val *kv, int64_t nkw) {
    if (n != 1) rt_fail_fmt("TypeError", "sentinel() takes exactly 1 positional argument (%lld given)", (long long)n);
    if (a[0].tag != RT_T_STR) rt_fail_fmt("TypeError", "sentinel() argument 1 must be str, not %s", tag_name(a[0]));
    rt_val repr_v = rt_val_none();
    for (int64_t i = 0; i < nkw; i++) {
        if (strcmp(kn[i], "repr") == 0) repr_v = kv[i];
        else rt_fail_fmt("TypeError", "sentinel() got an unexpected keyword argument '%s'", kn[i]);
    }
    if (repr_v.tag != RT_T_NONE && repr_v.tag != RT_T_STR)
        rt_fail_fmt("TypeError", "sentinel() argument 'repr' must be str or None, not %s", tag_name(repr_v));
    rt_obj *o = rt_obj_new(&rt_type_sentinel, sizeof(rt_obj));
    rt_val ov = rt_val_obj(o);
    rt_raw_setattr(ov, rt_name_c("__name__"), a[0]);
    rt_raw_setattr(ov, rt_name_c("_repr"), repr_v.tag == RT_T_STR ? repr_v : a[0]);
    return ov;
}
rt_class rt_type_sentinel = { .name = "sentinel", .slots = sentinel_slots, .nslots = 4, .construct = type_construct_sentinel, .ready = RT_CLS_BUILTIN };
rt_class rt_type_union = { .name = "UnionType", .qual = "types.UnionType", .ready = RT_CLS_BUILTIN };

static rt_val code_replace(rt_val *a, int64_t n)
{
    /* rt_sig: nposonly=1 (self), varkw=1 -> a[0]=self, a[1]=kwargs dict */
    (void)n;
    if (a[0].tag != RT_T_OBJ || a[0].v.o->cls != &rt_type_code)
        rt_fail("TypeError", "descriptor 'replace' requires a 'code' object");
    rt_obj *src = a[0].v.o;
    rt_obj *dst = rt_obj_new(&rt_type_code, sizeof(rt_obj));
    const ntab *t = (const ntab *)src->extra;
    if (t) {
        if (t->dict) {
            for (int64_t i = 0; i < t->dict->nent; i++) {
                rt_val k = t->dict->ent[i].key;
                if (k.tag == RT_T_STR) ntab_put((ntab **)&dst->extra, rt_name_intern(*k.v.s), t->dict->ent[i].value);
            }
        } else {
            for (int64_t i = 0; i < t->cap; i++) {
                if (t->ent[i].name && t->ent[i].name != &ntab_tomb)
                    ntab_put((ntab **)&dst->extra, t->ent[i].name, t->ent[i].v);
            }
        }
    }
    if (a[1].tag == RT_T_DICT) {
        rt_dict *kw = a[1].v.d;
        for (int64_t i = 0; i < kw->nent; i++) {
            rt_val k = kw->ent[i].key;
            if (k.tag == RT_T_DUMMY) continue;
            if (k.tag != RT_T_STR) rt_fail("TypeError", "keywords must be strings");
            ntab_put((ntab **)&dst->extra, rt_name_intern(*k.v.s), kw->ent[i].value);
        }
    }
    return rt_val_obj(dst);
}

static const char *const code_replace_pnames[] = { "self" };
static const rt_sig code_replace_sig = { .nposonly = 1, .nkwonly = 0, .varargs = 0, .varkw = 1 };
rt_func rt_code_fn_replace = {
    .fn = code_replace, .name = "code.replace", .nparams = 1, .pnames = code_replace_pnames, .sig = &code_replace_sig
};
static rt_slot code_slots[] = {
    { "replace", { RT_T_FUNC, { .fn = &rt_code_fn_replace } }, 1, 0, NULL },
};
rt_class rt_type_code = { .name = "code", .slots = code_slots, .nslots = 1, .ready = RT_CLS_BUILTIN };
rt_class rt_type_getset_descriptor = { .name = "getset_descriptor", .ready = RT_CLS_BUILTIN };
rt_class rt_type_member_descriptor = { .name = "member_descriptor", .ready = RT_CLS_BUILTIN };

rt_val rt_val_type(rt_val v)
{
    switch (v.tag) {
    case RT_T_INT: return rt_val_class(&rt_type_int);
    case RT_T_FLOAT: return rt_val_class(&rt_type_float);
    case RT_T_COMPLEX: return rt_val_class(&rt_type_complex);
    case RT_T_BOOL: return rt_val_class(&rt_type_bool);
    case RT_T_NONE: return rt_val_class(&rt_type_NoneType);
    case RT_T_STR: return rt_val_class(&rt_type_str);
    case RT_T_LIST: return rt_val_class(&rt_type_list);
    case RT_T_DICT: return rt_val_class(&rt_type_dict);
    case RT_T_TUPLE: return rt_val_class(&rt_type_tuple);
    case RT_T_SET: return rt_val_class(v.v.st->frozen ? &rt_type_frozenset : &rt_type_set);
    case RT_T_OBJ: return rt_val_class(v.v.o->cls);
    case RT_T_CLASS: return rt_val_class(cls_meta(v.v.c));
    case RT_T_FUNC: return rt_val_class(&rt_type_function);
    case RT_T_BOUND: return rt_val_class(&rt_type_method);
    case RT_T_RANGE: return rt_val_class(&rt_type_range);
    case RT_T_BYTES: return rt_val_class(&rt_type_bytes);
    case RT_T_BYTEARRAY: return rt_val_class(&rt_type_bytearray);
    case RT_T_MEMVIEW: return rt_val_class(&rt_type_memoryview);
    default: return rt_val_class(v.v.w->kind == RT_VIEW_VALUES ? &rt_type_view_values : v.v.w->kind == RT_VIEW_ITEMS ? &rt_type_view_items : &rt_type_view);
    }
}

rt_bool rt_issubclass(rt_val c, rt_val spec)
{
    if (c.tag != RT_T_CLASS) rt_fail("TypeError", "issubclass() arg 1 must be a class");
    if (spec.tag == RT_T_CLASS) {
        bool hooked;
        if (rt_cls_ops && rt_cls_ops->check_hook(spec.v.c, "__subclasscheck__", c, &hooked)) return hooked;
        return rt_class_is_subclass(c.v.c, spec.v.c);
    }
    if (spec.tag == RT_T_TUPLE) {
        for (int64_t i = 0; i < spec.v.t->len; i++) if (rt_issubclass(c, spec.v.t->items[i])) return true;
        return false;
    }
    if (spec.tag == RT_T_OBJ && spec.v.o->cls == &rt_type_union) {
        rt_val args = rt_val_getattr(spec, rt_name_c("__args__"));
        if (args.tag == RT_T_TUPLE) {
            for (int64_t i = 0; i < args.v.t->len; i++) {
                if (args.v.t->items[i].tag != RT_T_CLASS)
                    rt_fail("TypeError", "issubclass() arg 2 cannot be a parameterized generic");
            }
            for (int64_t i = 0; i < args.v.t->len; i++) if (rt_issubclass(c, args.v.t->items[i])) return true;
            return false;
        }
    }
    rt_fail("TypeError", "issubclass() arg 2 must be a class, a tuple of classes, or a union");
}

/* `a is b` between values that are not None literals. Objects, classes, functions, lists, dicts, sets, ranges, dict views and bound methods
 * are compared by their allocation, and a bool or None is a singleton: those answers are CPython's. An int, float, str or tuple has no
 * allocation of its own here (a Value holds it by value), so the answer is the one CPython gives when the same object is read twice:
 * True when the two are equal (a float compares by bit pattern, so a NaN is itself and 0.0 is not -0.0; a tuple is itself or the empty
 * tuple). CPython answers False for two equal but distinct objects (`int('1000') is int('1000')`); that case cannot be told from the
 * same object here (docs/GAPS.md). The checker refuses `a is b` between two such operands whose types it knows. */
rt_bool rt_val_is(rt_val a, rt_val b)
{
    if (a.tag != b.tag) return false;
    switch (a.tag) {
    case RT_T_NONE: return true;
    case RT_T_BOOL: case RT_T_INT: return a.v.i == b.v.i;
    case RT_T_FLOAT: return memcmp(&a.v.f, &b.v.f, sizeof a.v.f) == 0;
    case RT_T_STR: return a.v.s == b.v.s || (a.v.s->len == b.v.s->len && (a.v.s->len == 0 || memcmp(a.v.s->p, b.v.s->p, (size_t)a.v.s->len) == 0));
    case RT_T_TUPLE: return a.v.t == b.v.t || (a.v.t->len == 0 && b.v.t->len == 0);
    case RT_T_OBJ: return a.v.o == b.v.o;
    case RT_T_CLASS: return a.v.c == b.v.c;
    case RT_T_LIST: return a.v.l == b.v.l;
    case RT_T_DICT: return a.v.d == b.v.d;
    case RT_T_SET: return a.v.st == b.v.st;
    case RT_T_FUNC: return a.v.fn == b.v.fn;
    case RT_T_RANGE: return a.v.r == b.v.r;
    case RT_T_BYTES: case RT_T_BYTEARRAY: case RT_T_MEMVIEW: return a.v.by == b.v.by;
    case RT_T_COMPLEX: return a.v.cx == b.v.cx;
    case RT_T_VIEW: return a.v.w == b.v.w;
    case RT_T_BOUND: return a.v.m == b.v.m;
    default: return false;
    }
}
rt_bool rt_is_not_impl_obj(rt_val v) { return v.tag == RT_T_OBJ && v.v.o == &notimpl_obj; }
rt_bool rt_is_ellipsis(rt_val v) { return v.tag == RT_T_OBJ && v.v.o == &ellipsis_obj; }

rt_bool rt_obj_special(rt_val o, const char *name, rt_val *args, int64_t nargs, rt_val *out) { return obj_dunder(o, name, args, nargs, out); }
rt_bool rt_obj_special_nm(rt_val o, const rt_name *name, rt_val *args, int64_t nargs, rt_val *out) { return obj_dunder_nm(o, name, args, nargs, out); }

static bool binop_try_nm(rt_val self, const rt_name *m, rt_val other, rt_val *out)
{
    rt_val fn;
    rt_class *c = self.tag == RT_T_OBJ ? self.v.o->cls : (self.tag == RT_T_CLASS && cls_live ? cls_meta(self.v.c) : NULL);
    if (!c || (self.tag == RT_T_CLASS && c == &rt_type_type) || !mro_method(c, m, &fn)) return false;
    rt_val r = call_self(fn, self, &other, 1);
    if (is_not_impl(r)) return false;
    *out = r;
    return true;
}

rt_bool rt_obj_binop(const char *m, const char *rm, rt_val a, rt_val b, rt_val *out)
{
    return rt_obj_binop_nm(rt_name_c(m), rt_name_c(rm), a, b, out);
}

rt_bool rt_obj_binop_nm(const rt_name *m, const rt_name *rm, rt_val a, rt_val b, rt_val *out)
{
    rt_class *ca = a.tag == RT_T_OBJ ? a.v.o->cls : (a.tag == RT_T_CLASS && cls_live ? cls_meta(a.v.c) : NULL);
    rt_class *cb = b.tag == RT_T_OBJ ? b.v.o->cls : (b.tag == RT_T_CLASS && cls_live ? cls_meta(b.v.c) : NULL);
    bool same = ca && cb && ca == cb;
    bool b_first = ca && cb && !same && rt_class_is_subclass(cb, ca);
    if (b_first && binop_try_nm(b, rm, a, out)) return true;
    if (binop_try_nm(a, m, b, out)) return true;
    if (!b_first && !same && binop_try_nm(b, rm, a, out)) return true;
    return false;
}

rt_bool rt_obj_cmp(const char *m, const char *rm, rt_val a, rt_val b, rt_val *out)
{
    return rt_obj_cmp_nm(rt_name_c(m), rt_name_c(rm), a, b, out);
}

rt_bool rt_obj_cmp_nm(const rt_name *m, const rt_name *rm, rt_val a, rt_val b, rt_val *out)
{
    bool b_first = a.tag == RT_T_OBJ && b.tag == RT_T_OBJ && a.v.o->cls != b.v.o->cls && rt_class_is_subclass(b.v.o->cls, a.v.o->cls);
    if (b_first && binop_try_nm(b, rm, a, out)) return true;
    if (binop_try_nm(a, m, b, out)) return true;
    if (!b_first && binop_try_nm(b, rm, a, out)) return true;
    return false;
}

rt_bool rt_obj_truthy(rt_val o)
{
    rt_val r;
    if (obj_dunder_nm(o, rt_wk(RT_WK_BOOL), NULL, 0, &r)) {
        if (r.tag != RT_T_BOOL) rt_fail_fmt("TypeError", "__bool__ should return bool, returned %s", tag_name(r));
        return r.v.i != 0;
    }
    if (obj_dunder_nm(o, rt_wk(RT_WK_LEN), NULL, 0, &r)) {
        if (r.tag != RT_T_INT && r.tag != RT_T_BOOL) rt_fail_fmt("TypeError", "'%s' object cannot be interpreted as an integer", tag_name(r));
        if (r.v.i < 0) rt_fail("ValueError", "__len__() should return >= 0");
        return r.v.i != 0;
    }
    return true;
}

rt_int rt_obj_len(rt_val o)
{
    rt_val r;
    if (!obj_dunder_nm(o, rt_wk(RT_WK_LEN), NULL, 0, &r)) rt_fail_fmt("TypeError", "object of type '%s' has no len()", tag_name(o));
    if (r.tag != RT_T_INT && r.tag != RT_T_BOOL) rt_fail_fmt("TypeError", "'%s' object cannot be interpreted as an integer", tag_name(r));
    if (r.v.i < 0) rt_fail("ValueError", "__len__() should return >= 0");
    return r.v.i;
}

rt_val rt_obj_getitem(rt_val o, rt_val i)
{
    rt_val r;
    if (!obj_dunder_nm(o, rt_wk(RT_WK_GETITEM), &i, 1, &r)) rt_fail_fmt("TypeError", "'%s' object is not subscriptable", tag_name(o));
    return r;
}

void rt_obj_setitem(rt_val o, rt_val i, rt_val v)
{
    rt_val args[2] = { i, v }, r;
    if (!obj_dunder_nm(o, rt_wk(RT_WK_SETITEM), args, 2, &r)) rt_fail_fmt("TypeError", "'%s' object does not support item assignment", tag_name(o));
}

void rt_obj_delitem(rt_val o, rt_val i)
{
    rt_val r;
    if (!obj_dunder_nm(o, rt_wk(RT_WK_DELITEM), &i, 1, &r)) rt_fail_fmt("TypeError", "'%s' object doesn't support item deletion", tag_name(o));
}

rt_bool rt_obj_contains(rt_val o, rt_val item)
{
    rt_val r;
    if (obj_dunder_nm(o, rt_wk(RT_WK_CONTAINS), &item, 1, &r)) return rt_val_truthy(r);
    rt_val fn;
    rt_class *c = o.tag == RT_T_CLASS ? cls_meta(o.v.c) : o.v.o->cls;
    if ((o.tag == RT_T_CLASS && c == &rt_type_type) || (!mro_method(c, rt_wk(RT_WK_ITER), &fn) && !(o.tag == RT_T_OBJ && mro_method(c, rt_wk(RT_WK_GETITEM), &fn))))
        rt_fail_fmt("TypeError", "argument of type '%s' is not iterable", tag_name(o));
    rt_iter it = rt_obj_iter(o);
    rt_val x;
    while (rt_iter_next(&it, &x)) if (rt_val_eq(x, item)) return true;
    return false;
}

int64_t rt_obj_hash(rt_val o, const char **bad)
{
    rt_class *c = o.v.o->cls;
    class_ready(c);
    const rt_name *hash_name = rt_wk(RT_WK_HASH), *eq_name = rt_wk(RT_WK_EQ);
    if (rt_cls_ops && rt_cls_ops->pl_base_kind(c)) return rt_cls_ops->pl_obj_hash(o, bad);     /* an instance of a class that derives from a builtin type: the __hash__ of a class of the program, else the builtin's */
    uint32_t slot = mro_cache_slot(c, hash_name, MRO_MODE_HASH);
    mro_cache_ent *ce = &mro_cache[slot];
    uint8_t hres;
    rt_val hfn = rt_val_none();
    if (ce->epoch == mro_epoch && ce->cls == c && ce->name == hash_name && ce->mode == MRO_MODE_HASH) {
        hres = ce->res;
        hfn = ce->val;
    } else {
        hres = MRO_HASH_IDENTITY;
        for (int32_t k = 0; k < c->nmro; k++) {
            rt_class *m = c->mro[k];
            if (m == &rt_type_object) break;
            bool has_hash = false, has_eq = false;
            for (int32_t i = 0; i < m->nslots; i++) {
                if (!m->slots[i].set) continue;
                if (m->slots[i].id == hash_name) { hfn = m->slots[i].fn; has_hash = true; }
                else if (m->slots[i].id == eq_name) has_eq = true;
            }
            if (m->extra) {
                const ntab_ent *he = ntab_find((const ntab *)m->extra, hash_name);
                if (he) { hfn = he->v; has_hash = true; }
                if (!has_hash && ntab_find((const ntab *)m->extra, eq_name)) has_eq = true;
            }
            if (has_hash) {
                hres = (hfn.tag == RT_T_NONE) ? MRO_HASH_UNHASHABLE : MRO_HASH_CUSTOM;
                break;
            }
            if (has_eq) { hres = MRO_HASH_UNHASHABLE; break; }
        }
        ce = &mro_cache[slot];
        ce->epoch = mro_epoch;
        ce->cls = c;
        ce->name = hash_name;
        ce->val = hfn;
        ce->mode = MRO_MODE_HASH;
        ce->res = hres;
    }
    if (hres == MRO_HASH_UNHASHABLE) { *bad = c->name; return 0; }
    if (hres == MRO_HASH_CUSTOM) {
        rt_val r = call_special(o, c, hfn, NULL, 0);
        if (r.tag == RT_T_BIG) { int64_t h = rt_big_hash(r); return h == -1 ? -2 : h; }
        if (r.tag != RT_T_INT && r.tag != RT_T_BOOL) rt_fail("TypeError", "__hash__ method should return an integer");
        return r.v.i == -1 ? -2 : r.v.i;
    }
    int64_t h = mix64((uint64_t)(uintptr_t)o.v.o);
    return h == -1 ? -2 : h;
}

typedef struct { rt_obj base; rt_val seq; int64_t idx; } rt_seq_iter;
static rt_val seq_iter_self(rt_val *a, int64_t n) { (void)n; return a[0]; }
static rt_val seq_iter_next(rt_val *a, int64_t n)
{
    (void)n;
    rt_seq_iter *si = (rt_seq_iter *)a[0].v.o;
    rt_val idx = rt_val_int(si->idx);
    rt_try t;
    rt_try_push(&t);
    if (RT_SETJMP(t.jb) == 0) {
        rt_val r = rt_obj_getitem(si->seq, idx);
        rt_try_pop(&t);
        si->idx++;
        return r;
    }
    rt_val exc = rt_try_caught(&t);
    if (rt_exc_match(exc, &rt_exc_IndexError) || rt_exc_match(exc, &rt_exc_StopIteration))
        rt_fail("StopIteration", "");
    rt_raise_val(exc);
}
static rt_func seq_iter_f_iter = { .fn = seq_iter_self, .name = "iterator.__iter__", .nparams = -1 };
static rt_func seq_iter_f_next = { .fn = seq_iter_next, .name = "iterator.__next__", .nparams = -1 };
static rt_slot seq_iter_slots[] = {
    { "__iter__", { RT_T_FUNC, { .fn = &seq_iter_f_iter } }, 1, 0, NULL },
    { "__next__", { RT_T_FUNC, { .fn = &seq_iter_f_next } }, 1, 0, NULL },
};
static rt_class seq_iter_cls = { .name = "iterator", .slots = seq_iter_slots, .nslots = 2, .size = sizeof(rt_seq_iter), .ready = RT_CLS_BUILTIN };

rt_iter rt_obj_iter(rt_val o)
{
    rt_val r;
    {
        rt_iter pit;
        if (o.tag == RT_T_OBJ && rt_cls_ops && rt_cls_ops->pl_iter(o, &pit)) return pit;   /* the payload of an instance of a class that derives from a builtin type */
    }
    if (!obj_dunder_nm(o, rt_wk(RT_WK_ITER), NULL, 0, &r)) {
        rt_val gfn;
        if (o.tag == RT_T_OBJ && mro_method(o.v.o->cls, rt_wk(RT_WK_GETITEM), &gfn)) {
            rt_seq_iter *si = (rt_seq_iter *)rt_obj_new(&seq_iter_cls, sizeof(rt_seq_iter));
            si->seq = o;
            si->idx = 0;
            rt_iter it;
            memset(&it, 0, sizeof it);
            it.kind = RT_IT_OBJ;
            it.u.o = &si->base;
            return it;
        }
        if (rt_unpack_mode) rt_fail_fmt("TypeError", "cannot unpack non-iterable %s object", tag_name(o));
        rt_fail_fmt("TypeError", "'%s' object is not iterable", tag_name(o));
    }
    if (r.tag != RT_T_OBJ) return rt_val_iter(r);
    rt_val fn;
    if (!mro_method(r.v.o->cls, rt_wk(RT_WK_NEXT), &fn)) rt_fail_fmt("TypeError", "iter() returned non-iterator of type '%s'", tag_name(r));
    rt_iter it;
    memset(&it, 0, sizeof it);
    it.kind = RT_IT_OBJ;
    it.u.o = r.v.o;
    return it;
}

rt_bool rt_obj_iter_next(rt_iter *it, rt_val *out)
{
    rt_val self = rt_val_obj(it->u.o), fn;
    if (!mro_method(it->u.o->cls, rt_wk(RT_WK_NEXT), &fn)) rt_fail_fmt("TypeError", "iter() returned non-iterator of type '%s'", it->u.o->cls->name);
    rt_try t;
    rt_try_push(&t);
    if (RT_SETJMP(t.jb) == 0) {
        rt_val r = call_self(fn, self, NULL, 0);
        rt_try_pop(&t);
        *out = r;
        return true;
    }
    rt_val exc = rt_try_caught(&t);
    if (rt_exc_match(exc, &rt_exc_StopIteration)) {
        it->kind = RT_IT_DONE;
        return false;
    }
    rt_raise_val(exc);
}


rt_val rt_val_getattr_default(rt_val o, const rt_name *name, rt_val dflt)
{
    rt_val out;
    return attr_lookup(o, name, &out) ? out : dflt;
}

rt_bool rt_val_hasattr(rt_val o, const rt_name *name) { return attr_lookup(o, name, NULL); }

/* setattr / delattr of a value that has no __dict__ (v == NULL: a delete), the failures of CPython's generic setattr: the getset attributes
 * (int.real, memoryview.nbytes ...) are "not writable", a name found on the type (a method, a dunder) is "read-only", the member
 * attributes of a range say "readonly attribute", `__class__` is a TypeError, any other name has no attribute and no __dict__. The names
 * come from runtime/rt_attrnames.inc (tools/gen_attr_names.py). A bool says 'int' for the getset ones, as CPython does. */
static int an_index(rt_val v)
{
    switch (v.tag) {
    case RT_T_INT: case RT_T_BOOL: case RT_T_BIG: return AN_INT;
    case RT_T_FLOAT: return AN_FLOAT;
    case RT_T_COMPLEX: return AN_COMPLEX;
    case RT_T_STR: return AN_STR;
    case RT_T_BYTES: return AN_BYTES;
    case RT_T_BYTEARRAY: return AN_BYTEARRAY;
    case RT_T_LIST: return AN_LIST;
    case RT_T_TUPLE: return AN_TUPLE;
    case RT_T_DICT: return AN_DICT;
    case RT_T_SET: return v.v.st->frozen ? AN_FROZENSET : AN_SET;
    case RT_T_NONE: return AN_NONE;
    case RT_T_RANGE: return AN_RANGE;
    case RT_T_MEMVIEW: return AN_MEMVIEW;
    case RT_T_VIEW: return v.v.w->kind == RT_VIEW_KEYS ? AN_KEYS : v.v.w->kind == RT_VIEW_VALUES ? AN_VALUES : AN_ITEMS;
    case RT_T_OBJ: return v.v.o == &ellipsis_obj ? AN_ELLIPSIS : v.v.o == &notimpl_obj ? AN_NOTIMPL : -1;
    default: return -1;
    }
}

static _Noreturn void no_dict_fail(rt_val recv, const rt_name *n, const rt_val *v)
{
    const char *nm = n->s.p;
    int ai = an_index(recv);
    if (ai >= 0) {
        const an_type *t = &an_types[ai];
        if (t->getset && name_in(nm, t->getset)) rt_fail_fmt("AttributeError", "attribute '%s' of '%s' objects is not writable", nm, t->getset_owner);
        if (t->member && name_in(nm, t->member)) rt_fail("AttributeError", "readonly attribute");
        if (strcmp(nm, "__class__") == 0) {
            if (!v) rt_fail("TypeError", "can't delete __class__ attribute");
            if (v->tag != RT_T_CLASS) {
                const char *vt = tag_name(*v);
                rt_fail_fmt("TypeError", "__class__ must be set to a class, not '%s' object", vt);
            }
            rt_fail("TypeError", "__class__ assignment only supported for mutable types or ModuleType subclasses");
        }
        if (name_in(nm, t->names) || name_in(nm, an_object)) rt_fail_fmt("AttributeError", "'%s' object attribute '%s' is read-only", tag_name(recv), nm);
    }
    rt_fail_fmt("AttributeError", "'%s' object has no attribute '%s' and no __dict__ for setting new attributes", tag_name(recv), nm);
}

void rt_val_setattr(rt_val o, const rt_name *name, rt_val v)
{
    if (cls_live) {
        rt_val fn;
        if (o.tag == RT_T_OBJ && (class_ready(o.v.o->cls), cls_has_setattr(o.v.o->cls)) && mro_method(o.v.o->cls, rt_wk(RT_WK_SETATTR), &fn)) {
            rt_val args[2] = { rt_val_str(name->s), v };
            call_self(fn, o, args, 2);
            return;
        }
        if (o.tag == RT_T_CLASS) {
            rt_class *m = cls_meta(o.v.c);
            if (m != &rt_type_type && mro_method(m, rt_wk(RT_WK_SETATTR), &fn)) {
                rt_val args[2] = { rt_val_str(name->s), v };
                call_self(fn, o, args, 2);
                return;
            }
        }
    }
    rt_raw_setattr(o, name, v);
}

void rt_raw_setattr(rt_val o, const rt_name *name, rt_val v)
{
    switch (o.tag) {
    case RT_T_OBJ: {
        rt_obj *ob = o.v.o;
        if (ob == &ellipsis_obj || ob == &notimpl_obj) no_dict_fail(o, name, &v);
        if (descr_live && descr_set(ob, name, v)) return;
        if (cls_live) {
            rt_val d, set_fn;
            if (class_find(ob->cls, name, &d) && d.tag == RT_T_OBJ && mro_method(d.v.o->cls, rt_wk(RT_WK_SET), &set_fn)) {
                rt_val args[2] = { o, v };
                call_self(set_fn, d, args, 2);
                return;
            }
        }
        rt_field *f = rt_class_field(ob->cls, name);
        if (f) {
            *field_ref(ob, f) = v;
            field_set_present(ob, f, 1);
            if (descr_live && descr_kind(o) != 0) rt_mro_cache_invalidate();
            return;
        }
        if (name->wk == RT_WK_CLASS) {
            if (v.tag != RT_T_CLASS) rt_fail_fmt("TypeError", "__class__ must be set to a class, not '%s' object", tag_name(v));
            if (!obj_class_swap(ob, v.v.c)) rt_fail_fmt("TypeError", "__class__ assignment: '%s' object layout differs from '%s'", ob->cls->name, v.v.c->name);
            if (ob->cls->ready & RT_CLS_HAS_DEL) {
                rt_gc_set_finalizer_runner(rt_obj_run_finalizer);
                rt_gc_register_finalizer_unique(ob);
            }
            return;
        }
        if (name->wk == RT_WK_DICT) {
            if (v.tag != RT_T_DICT) rt_fail_fmt("TypeError", "__dict__ must be set to a dictionary, not a '%s'", tag_name(v));
            if (rt_cls_ops && rt_cls_ops->slots_deny(ob->cls, name)) no_dict_fail(o, name, &v);
            obj_dict_assign(ob, v.v.d);
            return;
        }
        if (rt_cls_ops && rt_cls_ops->slots_deny(ob->cls, name)) no_dict_fail(o, name, &v);
        ntab_put((ntab **)&ob->extra, name, v);
        return;
    }
    case RT_T_CLASS: {
        rt_class *c = o.v.c;
        rt_slot *s = rt_class_slot(c, name);
        if (s) {
            s->fn = v; s->set = 1;
            rt_mro_cache_invalidate();
            if (name->wk == RT_WK_DEL) { c->ready |= RT_CLS_HAS_DEL; rt_gc_mark_subclasses_del(c); }
            if (name->wk == RT_WK_GETATTRIBUTE) { c->ready |= RT_CLS_HAS_GETATTRIBUTE; getattribute_mutated = 1; }
            if (name->wk == RT_WK_GETATTR) { c->ready |= RT_CLS_HAS_GETATTR; getattr_mutated = 1; }
            if (name->wk == RT_WK_SETATTR) { c->ready |= RT_CLS_HAS_SETATTR; setattr_mutated = 1; }
            return;
        }
        rt_cattr *a = rt_class_cattr(c, name);
        if (a) { a->value = v; a->present = 1; rt_mro_cache_invalidate(); return; }
        if ((name->wk == RT_WK_NAME || name->wk == RT_WK_QUALNAME) && v.tag != RT_T_STR) {
            const char *vt = tag_name(v);            /* a local, not a nested call in the variadic call: TinyCC 0.9.27 (AArch64) crashes on that shape */
            rt_fail_fmt("TypeError", "can only assign string to %s.%s, not '%s'", c->name, name->s.p, vt);
        }
        if (name->wk == RT_WK_NAME) { c->name = rt_name_intern(*v.v.s)->s.p; rt_mro_cache_invalidate(); return; }
        if (name->wk == RT_WK_QUALNAME) { c->qual = rt_name_intern(*v.v.s)->s.p; rt_mro_cache_invalidate(); return; }
        if (name->wk == RT_WK_DICT) rt_fail("AttributeError", "attribute '__dict__' of 'type' objects is not writable");
        if (name->wk == RT_WK_CLASS) {
            if (v.tag != RT_T_CLASS) rt_fail_fmt("TypeError", "__class__ must be set to a class, not '%s' object", tag_name(v));
            if (!cls_is_meta(v.v.c)) rt_fail("TypeError", "__class__ assignment only supported for mutable types or ModuleType subclasses");
            c->meta = v.v.c == &rt_type_type ? NULL : v.v.c;
            rt_mro_cache_invalidate();
            return;
        }
        if (name->wk == RT_WK_BASES) {
            if (v.tag != RT_T_TUPLE) rt_fail_fmt("TypeError", "can only assign tuple to %s.__bases__, not %s", c->name, tag_name(v));
            int32_t nb = (int32_t)v.v.t->len;
            rt_class **bs = nb > 0 ? rt_alloc((size_t)nb * sizeof *bs) : NULL;
            int32_t out_nb = 0;
            for (int32_t i = 0; i < nb; i++) {
                rt_val b = v.v.t->items[i];
                if (b.tag != RT_T_CLASS) rt_fail("TypeError", "__bases__ items must be classes");
                if (b.v.c == &object_cls) continue;
                bs[out_nb++] = b.v.c;
            }
            c->bases = out_nb > 0 ? bs : NULL;
            c->nbases = out_nb;
            c->mro = NULL;
            c->nmro = 0;
            c->ready &= ~(RT_CLS_READY | RT_CLS_HAS_FIELDS | RT_CLS_PL_READY | RT_CLS_HAS_GETATTRIBUTE | RT_CLS_HAS_GETATTR | RT_CLS_HAS_SETATTR | (0xFF << 8));
            class_ready(c);
            rt_mro_cache_invalidate();
            return;
        }
        ntab_put((ntab **)&c->extra, name, v);
        rt_mro_cache_invalidate();
        if (name->wk == RT_WK_DEL) { c->ready |= RT_CLS_HAS_DEL; rt_gc_mark_subclasses_del(c); }
        if (name->wk == RT_WK_GETATTRIBUTE) { c->ready |= RT_CLS_HAS_GETATTRIBUTE; getattribute_mutated = 1; }
        if (name->wk == RT_WK_GETATTR) { c->ready |= RT_CLS_HAS_GETATTR; getattr_mutated = 1; }
        if (name->wk == RT_WK_SETATTR) { c->ready |= RT_CLS_HAS_SETATTR; setattr_mutated = 1; }
        return;
    }
    case RT_T_FUNC:
        if (name->wk == RT_WK_DICT) {
            if (v.tag != RT_T_DICT) rt_fail_fmt("TypeError", "__dict__ must be set to a dictionary, not a '%s'", tag_name(v));
            ntab **tp = func_attrs(o.v.fn, true);
            if (!*tp) { *tp = rt_alloc_kind(sizeof **tp, RT_GCK_NTAB); rt_gc_wb(tp); }
            (*tp)->dict = v.v.d;
            rt_gc_wb(*tp);
            (*tp)->ent = NULL;
            (*tp)->cap = (*tp)->used = (*tp)->live = 0;
            return;
        }
        ntab_put(func_attrs(o.v.fn, true), name, v);
        if (name->wk == RT_WK_DEFAULTS) {
            if (v.tag == RT_T_NONE) { o.v.fn->ndefaults = 0; o.v.fn->defaults = NULL; }
            else if (v.tag == RT_T_TUPLE) { o.v.fn->ndefaults = v.v.t->len; o.v.fn->defaults = v.v.t->items; rt_gc_wb(o.v.fn); }
        } else if (name->wk == RT_WK_NAME && v.tag == RT_T_STR) {
            o.v.fn->name = v.v.s->p;
            rt_gc_wb(o.v.fn);
        } else if (name->wk == RT_WK_CODE && v.tag == RT_T_OBJ && v.v.o->cls == &rt_type_code) {
            const ntab_ent *fe = ntab_find((const ntab *)v.v.o->extra, rt_name_c("co_flags"));
            if (fe && fe->v.tag == RT_T_INT) o.v.fn->co_flags = (int32_t)fe->v.v.i;
        }
        return;
    default: no_dict_fail(o, name, &v);
    }
}



void rt_val_delattr(rt_val o, const rt_name *name)
{
    if (cls_live) {
        rt_val fn;
        if (o.tag == RT_T_OBJ && mro_method(o.v.o->cls, rt_wk(RT_WK_DELATTR), &fn)) {
            rt_val arg = rt_val_str(name->s);
            call_self(fn, o, &arg, 1);
            return;
        }
        if (o.tag == RT_T_CLASS) {
            rt_class *m = cls_meta(o.v.c);
            if (m != &rt_type_type && mro_method(m, rt_wk(RT_WK_DELATTR), &fn)) {
                rt_val arg = rt_val_str(name->s);
                call_self(fn, o, &arg, 1);
                return;
            }
        }
    }
    rt_raw_delattr(o, name);
}

void rt_raw_delattr(rt_val o, const rt_name *name)
{
    switch (o.tag) {
    case RT_T_OBJ: {
        rt_obj *ob = o.v.o;
        if (ob == &ellipsis_obj || ob == &notimpl_obj) no_dict_fail(o, name, NULL);
        if (descr_live && descr_del(ob, name)) return;
        if (cls_live) {
            rt_val d, del_fn;
            if (class_find(ob->cls, name, &d) && d.tag == RT_T_OBJ && mro_method(d.v.o->cls, rt_wk(RT_WK_DELETE), &del_fn)) {
                call_self(del_fn, d, &o, 1);
                return;
            }
        }
        if (o.v.o->extra && ntab_del((ntab *)ob->extra, name)) return;
        rt_field *f = rt_class_field(ob->cls, name);
        if (f && field_present(ob, f)) {
            if (f->present_offset < 0) rt_fail_fmt("NotImplementedError", "field '%s' of %s has no present flag, so it cannot be deleted", name->s.p, ob->cls->name);
            field_set_present(ob, f, 0);
            return;
        }
        rt_attr_fail_obj(ob->cls, name->s.p);
    }
    case RT_T_CLASS: {
        rt_class *c = o.v.c;
        rt_slot *s = rt_class_slot(c, name);
        if (s && s->set) { s->set = 0; s->fn = rt_val_none(); rt_mro_cache_invalidate(); return; }
        rt_cattr *a = rt_class_cattr(c, name);
        if (a && a->present) { a->present = 0; rt_mro_cache_invalidate(); return; }
        if (c->extra && ntab_del((ntab *)c->extra, name)) { rt_mro_cache_invalidate(); return; }
        rt_attr_fail_class(c, name->s.p);
    }
    case RT_T_FUNC: {
        ntab **t = func_attrs(o.v.fn, false);
        if (t && *t && ntab_del(*t, name)) return;
        attr_fail(o, name);
    }
    default: no_dict_fail(o, name, NULL);
    }
}

/* ---------- method calls on instances (and classes, functions) by name ---------- */

rt_val rt_obj_call_method(rt_val recv, const rt_name *n, rt_val *args, int64_t nargs)
{
    if (recv.tag == RT_T_OBJ && recv.v.o->cls != &rt_super_cls && !(class_ready(recv.v.o->cls), cls_has_getattribute(recv.v.o->cls))) {
        rt_val f;
        bool bind;
        if (obj_find(recv, n, &f, &bind)) {
            if (bind && f.tag == RT_T_FUNC) return (f.v.fn->has_env & RT_FUNC_NOBIND) ? call_func(f.v.fn, args, nargs) : call_self(f, recv, args, nargs);
            if (bind) f = bind_func(recv, f);
            return rt_val_call(f, args, nargs);
        }
    }
    rt_val f;
    if (!attr_lookup(recv, n, &f)) attr_fail(recv, n);
    return rt_val_call(f, args, nargs);
}

/* ---------- per-callsite inline cache slow / polymorphic / fill paths ---------- */
static const rt_field *mro_find_field(const rt_class *c, const rt_name *n)
{
    if (!(c->ready & RT_CLS_HAS_FIELDS)) return NULL;
    for (int32_t k = 0; k < c->nmro; k++) {
        const rt_class *m = c->mro[k];
        for (int32_t i = 0; i < m->nfields; i++) if (m->fields[i].id == n) return &m->fields[i];
    }
    return NULL;
}

static inline rt_val call_ic_dispatch(rt_val recv, const rt_class *c, const rt_call_ic_ent *e, rt_val *args, int64_t nargs)
{
    const rt_func *fn = e->fn;
    switch (e->kind) {
    case RT_CIC_DIRECT:
        if (nargs == 0 && fn->nparams == 1) return fn->fn(&recv, 1);
        if (fn->nparams == nargs + 1) {
            rt_val sbuf[16];
            rt_val *av = nargs < 16 ? sbuf : rt_alloc((size_t)(nargs + 1) * sizeof(rt_val));
            av[0] = recv;
            for (int64_t i = 0; i < nargs; i++) av[i + 1] = args[i];
            return fn->fn(av, nargs + 1);
        }
        /* fall through to call_func for default args / TypeError */
    case RT_CIC_FUNC: {
        if (nargs == 0) return call_func(fn, &recv, 1);
        rt_val sbuf[16];
        rt_val *av = nargs < 16 ? sbuf : rt_alloc((size_t)(nargs + 1) * sizeof(rt_val));
        av[0] = recv;
        for (int64_t i = 0; i < nargs; i++) av[i + 1] = args[i];
        return call_func(fn, av, nargs + 1);
    }
    case RT_CIC_NOBIND:
        return call_func(fn, args, nargs);
    case RT_CIC_CLASSMETHOD: {
        rt_val cv = rt_val_class((rt_class *)c);
        if (nargs == 0) return call_func(fn, &cv, 1);
        rt_val sbuf[16];
        rt_val *av = nargs < 16 ? sbuf : rt_alloc((size_t)(nargs + 1) * sizeof(rt_val));
        av[0] = cv;
        for (int64_t i = 0; i < nargs; i++) av[i + 1] = args[i];
        return call_func(fn, av, nargs + 1);
    }
    default:
        return rt_val_none();
    }
}

rt_val rt_val_getattr_ic(rt_val o, const rt_name *name, rt_attr_ic *ic)
{
    uint64_t ep = rt_mro_epoch;
    if (o.tag == RT_T_CLASS) {
        rt_class *c = o.v.c;
        for (int k = 0; k < 4; k++) {
            const rt_attr_ic_ent *e = &ic->e[k];
            if (e->cls == c && e->epoch == ep && e->kind == RT_AIC_CLS_VAL) return e->val;
        }
        class_ready(c);
        rt_class *meta = cls_live ? cls_meta(c) : &rt_type_type;
        rt_val dummy, out;
        if ((meta == &rt_type_type || !mro_method(meta, rt_wk(RT_WK_GETATTRIBUTE), &dummy)) && class_find(c, name, &out)) {
            bool ok = false;
            if (out.tag != RT_T_OBJ) {
                ok = true;
            } else {
                const rt_func *wf = descr_live ? descr_wrap_func(out, 3) : NULL;
                if (wf) {
                    out = rt_val_func((rt_func *)wf);
                    ok = true;
                } else if (!(descr_live && descr_kind(out) != 0) && !(cls_live && mro_method(out.v.o->cls, rt_wk(RT_WK_GET), &dummy))) {
                    ok = true;
                }
            }
            if (ok) {
                int slot = (int)(ic->next & 3);
                for (int k = 0; k < 4; k++) if (ic->e[k].epoch != ep) { slot = k; break; }
                ic->e[slot].cls = c; ic->e[slot].kind = RT_AIC_CLS_VAL; ic->e[slot].val = out;
                ic->e[slot].offset = 0; ic->e[slot].present_offset = -1; ic->e[slot].epoch = rt_mro_epoch;
                ic->next = (uint8_t)((slot + 1) & 3);
                return out;
            }
        }
        return rt_val_getattr(o, name);
    }
    if (o.tag != RT_T_OBJ) return rt_val_getattr(o, name);
    rt_obj *ob = o.v.o;
    rt_class *c = ob->cls;
    for (int k = 0; k < 4; k++) {
        const rt_attr_ic_ent *e = &ic->e[k];
        if (e->cls != c || e->epoch != ep) continue;
        switch (e->kind) {
        case RT_AIC_FIELD: {
            if (ob->extra) {
                const ntab_ent *ne = ntab_find((const ntab *)ob->extra, name);
                if (ne) return ne->v;
            }
            if (e->present_offset < 0 || *((const uint8_t *)ob + e->present_offset) != 0)
                return *(const rt_val *)((const char *)ob + e->offset);
            return rt_val_getattr(o, name);
        }
        case RT_AIC_EXTRA: {
            if (ob->extra) {
                const ntab_ent *ne = ntab_find((const ntab *)ob->extra, name);
                if (ne) return ne->v;
            }
            return rt_val_getattr(o, name);
        }
        case RT_AIC_CLASS_VAL: {
            if (ob->extra) {
                const ntab_ent *ne = ntab_find((const ntab *)ob->extra, name);
                if (ne) return ne->v;
            }
            return e->val;
        }
        case RT_AIC_PROPERTY:
            return e->val.v.fn->fn(&o, 1);
        case RT_AIC_PROPERTY_ENV: {
            const rt_func *fn = e->val.v.fn;
            rt_val av[2] = { fn->env, o };
            return fn->fn(av, 2);
        }
        case RT_AIC_PROPERTY_CALL:
            return call_func(e->val.v.fn, &o, 1);
        case RT_AIC_BOUND: {
            if (ob->extra) {
                const ntab_ent *ne = ntab_find((const ntab *)ob->extra, name);
                if (ne) return ne->v;
            }
            return rt_bound_new(o, e->val);
        }
        default: break;
        }
    }
    /* IC miss: populate if safe for (c, name) */
    if (c != &rt_super_cls && name->wk != RT_WK_CLASS && name->wk != RT_WK_DICT) {
        class_ready(c);
        rt_val dummy;
        if (!cls_has_getattribute(c)) {
            uint8_t mres;
            rt_val mval;
            obj_mro_lookup(c, name, &mres, &mval);
            int slot = (int)(ic->next & 3);
            for (int k = 0; k < 4; k++) if (ic->e[k].epoch != ep) { slot = k; break; }
            rt_attr_ic_ent *ne = &ic->e[slot];
            if (mres == MRO_RES_DATA_DESCR) {
                uint8_t pkind = RT_AIC_EMPTY;
                const rt_func *fget = descr_live ? descr_prop_fget_info(mval, &pkind) : NULL;
                if (fget && !cls_has_getattr(c)) {
                    ne->cls = c; ne->kind = pkind; ne->val = rt_val_func((rt_func *)fget);
                    ne->offset = 0; ne->present_offset = -1; ne->epoch = rt_mro_epoch;
                    ic->next = (uint8_t)((slot + 1) & 3);
                    if (pkind == RT_AIC_PROPERTY) return fget->fn(&o, 1);
                    if (pkind == RT_AIC_PROPERTY_ENV) {
                        rt_val av[2] = { fget->env, o };
                        return fget->fn(av, 2);
                    }
                    return call_func(fget, &o, 1);
                }
            } else {
                const rt_field *f = mro_find_field(c, name);
                if (f) {
                    ne->cls = c; ne->kind = RT_AIC_FIELD; ne->offset = f->offset; ne->present_offset = f->present_offset;
                    ne->val = rt_val_none(); ne->epoch = rt_mro_epoch;
                    ic->next = (uint8_t)((slot + 1) & 3);
                    if (ob->extra) {
                        const ntab_ent *ee = ntab_find((const ntab *)ob->extra, name);
                        if (ee) return ee->v;
                    }
                    if (f->present_offset < 0 || *((const uint8_t *)ob + f->present_offset) != 0)
                        return *(const rt_val *)((const char *)ob + f->offset);
                } else if (mres == MRO_RES_MISS) {
                    ne->cls = c; ne->kind = RT_AIC_EXTRA; ne->offset = 0; ne->present_offset = -1;
                    ne->val = rt_val_none(); ne->epoch = rt_mro_epoch;
                    ic->next = (uint8_t)((slot + 1) & 3);
                    if (ob->extra) {
                        const ntab_ent *ee = ntab_find((const ntab *)ob->extra, name);
                        if (ee) return ee->v;
                    }
                } else if (mval.tag == RT_T_FUNC) {
                    ne->cls = c; ne->val = mval; ne->offset = 0; ne->present_offset = -1;
                    ne->kind = (mval.v.fn->has_env & RT_FUNC_NOBIND) ? RT_AIC_CLASS_VAL : RT_AIC_BOUND;
                    ne->epoch = rt_mro_epoch;
                    ic->next = (uint8_t)((slot + 1) & 3);
                    if (ob->extra) {
                        const ntab_ent *ee = ntab_find((const ntab *)ob->extra, name);
                        if (ee) return ee->v;
                    }
                    return (ne->kind == RT_AIC_CLASS_VAL) ? mval : rt_bound_new(o, mval);
                } else if (mval.tag != RT_T_OBJ || (!(descr_live && descr_kind(mval) != 0) && !(cls_live && mro_method(mval.v.o->cls, rt_wk(RT_WK_GET), &dummy)))) {
                    ne->cls = c; ne->kind = RT_AIC_CLASS_VAL; ne->val = mval; ne->offset = 0; ne->present_offset = -1;
                    ne->epoch = rt_mro_epoch;
                    ic->next = (uint8_t)((slot + 1) & 3);
                    if (ob->extra) {
                        const ntab_ent *ee = ntab_find((const ntab *)ob->extra, name);
                        if (ee) return ee->v;
                    }
                    return mval;
                }
            }
        }
    }
    return rt_val_getattr(o, name);
}

void rt_val_setattr_ic(rt_val o, const rt_name *name, rt_val v, rt_setattr_ic *ic)
{
    if (o.tag != RT_T_OBJ) { rt_val_setattr(o, name, v); return; }
    rt_obj *ob = o.v.o;
    rt_class *c = ob->cls;
    uint64_t ep = rt_mro_epoch;
    for (int k = 0; k < 4; k++) {
        const rt_setattr_ic_ent *e = &ic->e[k];
        if (e->cls != c || e->epoch != ep) continue;
        if (e->kind == RT_SIC_FIELD) {
            *(rt_val *)((char *)ob + e->offset) = v;
            if (e->present_offset >= 0) *((uint8_t *)ob + e->present_offset) = 1;
            rt_gc_wb_val(ob, v);
            return;
        }
        if (e->kind == RT_SIC_EXTRA) {
            ntab_put((ntab **)&ob->extra, name, v);
            return;
        }
    }
    /* IC miss: check if cache-safe */
    if (ob != &ellipsis_obj && ob != &notimpl_obj && c != &rt_super_cls &&
        name->wk != RT_WK_CLASS && name->wk != RT_WK_DICT &&
        !(descr_live && descr_kind(o) != 0)) {
        class_ready(c);
        rt_val dummy;
        bool has_custom_sa = cls_live && cls_has_setattr(c);
        if (!has_custom_sa) {
            bool has_data_desc = false;
            rt_val d;
            if ((descr_live || cls_live) && class_find(c, name, &d)) {
                if (d.tag == RT_T_OBJ && ((descr_live && descr_kind(d) == 1) ||
                    (rt_cls_ops && rt_cls_ops->is_desc(d)) ||
                    (cls_live && mro_method(d.v.o->cls, rt_wk(RT_WK_SET), &dummy)))) {
                    has_data_desc = true;
                }
            }
            if (!has_data_desc) {
                rt_field *f = rt_class_field(c, name);
                int slot = (int)(ic->next & 3);
                for (int k = 0; k < 4; k++) if (ic->e[k].epoch != ep) { slot = k; break; }
                if (f) {
                    ic->e[slot].cls = c; ic->e[slot].kind = RT_SIC_FIELD;
                    ic->e[slot].offset = f->offset; ic->e[slot].present_offset = f->present_offset;
                    ic->e[slot].epoch = rt_mro_epoch;
                    ic->next = (uint8_t)((slot + 1) & 3);
                    *field_ref(ob, f) = v;
                    field_set_present(ob, f, 1);
                    rt_gc_wb_val(ob, v);
                    return;
                } else if (!(rt_cls_ops && rt_cls_ops->slots_deny(c, name))) {
                    ic->e[slot].cls = c; ic->e[slot].kind = RT_SIC_EXTRA;
                    ic->e[slot].offset = 0; ic->e[slot].present_offset = -1;
                    ic->e[slot].epoch = rt_mro_epoch;
                    ic->next = (uint8_t)((slot + 1) & 3);
                    ntab_put((ntab **)&ob->extra, name, v);
                    return;
                }
            }
        }
    }
    rt_val_setattr(o, name, v);
}

rt_val rt_val_call_method_ic(rt_val recv, const rt_name *nm, rt_val *args, int64_t nargs, rt_call_ic *ic)
{
    uint64_t ep = rt_mro_epoch;
    if (recv.tag == RT_T_CLASS) {
        rt_class *c = recv.v.c;
        for (int k = 0; k < 4; k++) {
            const rt_call_ic_ent *e = &ic->e[k];
            if (e->cls != c || e->epoch != ep) continue;
            if (e->kind == RT_CIC_CLS_NOBIND) return call_func(e->fn, args, nargs);
            if (e->kind == RT_CIC_CLS_CLASSMETHOD) {
                if (nargs == 0) return call_func(e->fn, &recv, 1);
                rt_val sbuf[16];
                rt_val *av = nargs < 16 ? sbuf : rt_alloc((size_t)(nargs + 1) * sizeof(rt_val));
                av[0] = recv;
                for (int64_t i = 0; i < nargs; i++) av[i + 1] = args[i];
                return call_func(e->fn, av, nargs + 1);
            }
        }
        class_ready(c);
        rt_class *meta = cls_live ? cls_meta(c) : &rt_type_type;
        rt_val dummy, mval;
        if ((meta == &rt_type_type || !mro_method(meta, rt_wk(RT_WK_GETATTRIBUTE), &dummy)) && class_find(c, nm, &mval)) {
            uint8_t kind = RT_CIC_EMPTY;
            const rt_func *fn = NULL;
            if (mval.tag == RT_T_FUNC) { kind = RT_CIC_CLS_NOBIND; fn = mval.v.fn; }
            else if (descr_live && mval.tag == RT_T_OBJ) {
                const rt_func *wf = descr_wrap_func(mval, 2);
                if (wf) { kind = RT_CIC_CLS_CLASSMETHOD; fn = wf; }
                else if ((wf = descr_wrap_func(mval, 3)) != NULL) { kind = RT_CIC_CLS_NOBIND; fn = wf; }
            }
            if (kind != RT_CIC_EMPTY) {
                int slot = (int)(ic->next & 3);
                for (int k = 0; k < 4; k++) if (ic->e[k].epoch != ep) { slot = k; break; }
                ic->e[slot].cls = c; ic->e[slot].fn = fn; ic->e[slot].kind = kind; ic->e[slot].epoch = rt_mro_epoch;
                ic->next = (uint8_t)((slot + 1) & 3);
                if (kind == RT_CIC_CLS_NOBIND) return call_func(fn, args, nargs);
                if (nargs == 0) return call_func(fn, &recv, 1);
                rt_val sbuf[16];
                rt_val *av = nargs < 16 ? sbuf : rt_alloc((size_t)(nargs + 1) * sizeof(rt_val));
                av[0] = recv;
                for (int64_t i = 0; i < nargs; i++) av[i + 1] = args[i];
                return call_func(fn, av, nargs + 1);
            }
        }
        return rt_obj_call_method(recv, nm, args, nargs);
    }
    if (recv.tag != RT_T_OBJ) return rt_val_call_method_nm(recv, nm, args, nargs);
    rt_obj *ob = recv.v.o;
    rt_class *c = ob->cls;
    for (int k = 0; k < 4; k++) {
        const rt_call_ic_ent *e = &ic->e[k];
        if (e->cls != c || e->epoch != ep || e->kind >= RT_CIC_CLS_NOBIND) continue;
        if (ob->extra) {
            const ntab_ent *ne = ntab_find((const ntab *)ob->extra, nm);
            if (ne) return rt_val_call(ne->v, args, nargs);
        }
        return call_ic_dispatch(recv, c, e, args, nargs);
    }
    /* IC miss: populate if safe for (c, nm) */
    if (c != &rt_super_cls) {
        class_ready(c);
        if (!cls_has_getattribute(c) && !mro_find_field(c, nm)) {
            uint8_t mres;
            rt_val mval;
            obj_mro_lookup(c, nm, &mres, &mval);
            if (mres == MRO_RES_NONDATA) {
                uint8_t kind = RT_CIC_EMPTY;
                const rt_func *fn = NULL;
                if (mval.tag == RT_T_FUNC) {
                    fn = mval.v.fn;
                    if (fn->has_env & RT_FUNC_NOBIND) kind = RT_CIC_NOBIND;
                    else if (!fn->sig && !(fn->has_env & 1) && !(fn->co_flags & 0x100) && fn->nparams >= 1) kind = RT_CIC_DIRECT;
                    else kind = RT_CIC_FUNC;
                } else if (descr_live && mval.tag == RT_T_OBJ) {
                    const rt_func *wf = descr_wrap_func(mval, 2);
                    if (wf) { kind = RT_CIC_CLASSMETHOD; fn = wf; }
                    else if ((wf = descr_wrap_func(mval, 3)) != NULL) { kind = RT_CIC_NOBIND; fn = wf; }
                }
                if (kind != RT_CIC_EMPTY) {
                    int slot = (int)(ic->next & 3);
                    for (int k = 0; k < 4; k++) if (ic->e[k].epoch != ep) { slot = k; break; }
                    ic->e[slot].cls = c;
                    ic->e[slot].fn = fn;
                    ic->e[slot].kind = kind;
                    ic->e[slot].epoch = rt_mro_epoch;
                    ic->next = (uint8_t)((slot + 1) & 3);
                    if (ob->extra) {
                        const ntab_ent *ne = ntab_find((const ntab *)ob->extra, nm);
                        if (ne) return rt_val_call(ne->v, args, nargs);
                    }
                    return call_ic_dispatch(recv, c, &ic->e[slot], args, nargs);
                }
            }
        }
    }
    return rt_obj_call_method(recv, nm, args, nargs);
}

rt_val rt_obj_call_slot(rt_obj *o, rt_slot *s, rt_val *args, int64_t nargs)
{
    class_ready(o->cls);
    if (s->set && !o->extra && !s->shadow && o->cls->nmro <= 1) return call_self(s->fn, rt_val_obj(o), args, nargs);
    return rt_obj_call_method(rt_val_obj(o), s->id, args, nargs);
}

rt_val obj_call_method(rt_val recv, const char *name, rt_val *args, int64_t nargs)
{
    return rt_obj_call_method(recv, rt_name_c(name), args, nargs);
}

/* ---------- globals() ---------- */

typedef struct { const rt_name *name; rt_val *slot; uint8_t *bound; uint8_t is_class; } gent;
static gent *g_tab;
static int64_t g_cap, g_used;

static gent *g_find(const rt_name *n)
{
    if (!g_cap) return NULL;
    uint64_t mask = (uint64_t)g_cap - 1, i = ntab_hash(n) & mask;
    for (;;) {
        gent *e = &g_tab[i];
        if (!e->name) return NULL;
        if (e->name == n) return e;
        i = (i + 1) & mask;
    }
}

static gent *g_add(const rt_name *n, rt_val *slot, uint8_t *bound)
{
    gent *e = g_find(n);
    if (!e) {
        if ((g_used + 1) * 3 > g_cap * 2) {
            int64_t ncap = g_cap ? g_cap * 2 : 64;
            gent *nt = rt_alloc((size_t)ncap * sizeof *nt);
            memset(nt, 0, (size_t)ncap * sizeof *nt);
            for (int64_t k = 0; k < g_cap; k++) {
                if (!g_tab[k].name) continue;
                uint64_t mask = (uint64_t)ncap - 1, j = ntab_hash(g_tab[k].name) & mask;
                while (nt[j].name) j = (j + 1) & mask;
                nt[j] = g_tab[k];
            }
            g_tab = nt;
            g_cap = ncap;
        }
        uint64_t mask = (uint64_t)g_cap - 1, j = ntab_hash(n) & mask;
        while (g_tab[j].name) j = (j + 1) & mask;
        e = &g_tab[j];
        e->name = n;
        g_used++;
    }
    e->slot = slot;
    e->bound = bound;
    return e;
}

static bool g_is_bound(const gent *g) { return g && (!g->bound || *g->bound); }

void rt_globals_register(const char *name, rt_val *slot, uint8_t *bound) { g_add(rt_name_c(name), slot, bound); }

/* A class is a global from its class statement on. globals()['C'] reads it; replacing it is not supported (the program's own uses of C are static). */
void rt_globals_register_class(const char *name, rt_class *c)
{
    rt_val *slot = rt_alloc(sizeof *slot);
    *slot = rt_val_class(c);
    g_add(rt_name_c(name), slot, NULL)->is_class = 1;
}

/* The module attributes of a script that globals() also holds. 1: *out is set, 2: CPython has it but canopy cannot (an abort), 0: no. */
static int g_module_attr(rt_str name, rt_val *out)
{
    static const char *const unsupported[] = { "__doc__", "__file__", "__loader__", "__builtins__", NULL };   /* __cached__ is no key of a script's globals(): KeyError */
    if (name.len == 8 && memcmp(name.p, "__name__", 8) == 0) { *out = cstr_val("__main__"); return 1; }
    if (name.len == 11 && memcmp(name.p, "__package__", 11) == 0) { *out = rt_val_none(); return 1; }
    if (name.len == 8 && memcmp(name.p, "__spec__", 8) == 0) { *out = rt_val_none(); return 1; }
    for (int i = 0; unsupported[i]; i++) {
        size_t n = strlen(unsupported[i]);
        if ((size_t)name.len == n && memcmp(name.p, unsupported[i], n) == 0) return 2;
    }
    return 0;
}

static _Noreturn void g_module_attr_fail(rt_str name)
{
    rt_fail_fmt("NotImplementedError", "globals()['%.*s'] (a module attribute of the script) is not supported", (int)name.len, name.p);
}

/* Keys that are not str live in a plain dict: CPython's globals() accepts any hashable key (globals()[1] = 5 works). */
static rt_dict *g_extra;

static void obj_roots_init(void)
{
    if (obj_roots_done) return;
    obj_roots_done = true;
    rt_gc_add_root(&name_tab, sizeof name_tab);
    rt_gc_add_root(&ntab_dscratch, sizeof ntab_dscratch);
    rt_gc_add_root(&cls_created, sizeof cls_created);
    rt_gc_add_root(&sg_hint_cls, sizeof sg_hint_cls);
    rt_gc_add_root(&sg_hint_recv, sizeof sg_hint_recv);
    rt_gc_add_root(&fattrs, sizeof fattrs);
    rt_gc_add_root(&g_tab, sizeof g_tab);
    rt_gc_add_root(&g_extra, sizeof g_extra);
    rt_gc_add_sweep_hook(mro_cache_gc_clear);
    rt_attr_err_suffix_hook = sg_fallback_suffix;
    rt_wk_init();
}

static void rt_obj_run_finalizer(rt_obj *o)
{
    rt_val saved_cur_exc = rt_cur_exc;
    rt_val saved_handled = rt_handled;
    const char *saved_stack_what = rt_stack_what;
    bool saved_aug_on = rt_aug_on;
    rt_val saved_aug_a = rt_aug_a;
    rt_val saved_aug_b = rt_aug_b;
    rt_val *saved_sort_keys = sort_keys;
    rt_val *saved_sort_keys_next = sort_keys_next;
    rt_aug_on = false;
    sort_keys = NULL;
    sort_keys_next = NULL;
    rt_try t;
    rt_try_push(&t);
    if (RT_SETJMP(t.jb) == 0) {
        rt_val ignored;
        obj_dunder_nm(rt_val_obj(o), rt_wk(RT_WK_DEL), NULL, 0, &ignored);
        rt_try_pop(&t);
    } else {
        (void)rt_try_caught(&t);
    }
    rt_cur_exc = saved_cur_exc;
    rt_handled = saved_handled;
    rt_stack_what = saved_stack_what;
    rt_aug_on = saved_aug_on;
    rt_aug_a = saved_aug_a;
    rt_aug_b = saved_aug_b;
    sort_keys = saved_sort_keys;
    sort_keys_next = saved_sort_keys_next;
}

static rt_dict *g_live_dict;

rt_val rt_globals_get(rt_str name)
{
    gent *g = g_find(rt_name_intern(name));
    if (g_is_bound(g)) return *g->slot;
    if (g_live_dict) {
        rt_val out;
        if (rt_dict_lookup(g_live_dict, rt_val_str(name), &out)) return out;
    }
    rt_fail_fmt("NameError", "name '%.*s' is not defined", (int)name.len, name.p);
}

void rt_globals_set(rt_str name, rt_val v)
{
    rt_val attr;
    if (g_module_attr(name, &attr)) g_module_attr_fail(name);
    const rt_name *n = rt_name_intern(name);
    gent *g = g_find(n);
    if (g && g->is_class) rt_fail("NotImplementedError", "replacing a class through globals() is not supported");
    if (!g) {
        rt_val *slot = rt_alloc(sizeof *slot);
        g = g_add(n, slot, NULL);
    }
    *g->slot = v;
    if (g->bound) *g->bound = 1;
}

rt_bool rt_globals_has(rt_str name) { return g_is_bound(g_find(rt_name_intern(name))); }

static _Noreturn void globals_key_error(rt_val key)
{
    if (!g_extra) g_extra = rt_dict_new();
    (void)rt_dict_has(g_extra, key);                          /* an unhashable key is a TypeError first, with the text of a dict lookup */
    rt_fail_key(key);
}

void rt_globals_del(rt_str name)
{
    gent *g = g_find(rt_name_intern(name));
    if (!g_is_bound(g)) globals_key_error(rt_val_str(name));
    if (!g->bound) {
        g->bound = rt_alloc(1);
    }
    *g->bound = 0;
}

rt_val rt_globals_getitem(rt_val key)
{
    if (key.tag != RT_T_STR) {
        rt_val out;
        if (g_extra && rt_dict_lookup(g_extra, key, &out)) return out;
        globals_key_error(key);
    }
    gent *g = g_find(rt_name_intern(*key.v.s));
    if (g_is_bound(g)) return *g->slot;
    rt_val attr;
    int m = g_module_attr(*key.v.s, &attr);
    if (m == 1) return attr;
    if (m == 2) g_module_attr_fail(*key.v.s);
    globals_key_error(key);
}

void rt_globals_setitem(rt_val key, rt_val v)
{
    if (key.tag != RT_T_STR) {
        if (!g_extra) g_extra = rt_dict_new();
        rt_dict_set(g_extra, key, v);
        return;
    }
    rt_globals_set(*key.v.s, v);
}

rt_bool rt_globals_contains(rt_val key)
{
    if (key.tag != RT_T_STR) {
        if (!g_extra) g_extra = rt_dict_new();
        return rt_dict_has(g_extra, key);                     /* an unhashable key raises the text of a dict lookup */
    }
    if (rt_globals_has(*key.v.s)) return true;
    rt_val attr;
    int m = g_module_attr(*key.v.s, &attr);
    if (m == 2) g_module_attr_fail(*key.v.s);
    return m == 1;
}

void rt_globals_delitem(rt_val key)
{
    if (key.tag != RT_T_STR) {
        rt_val out;
        if (g_extra && rt_dict_lookup(g_extra, key, &out)) { rt_dict_delete(g_extra, key); return; }
        globals_key_error(key);
    }
    rt_globals_del(*key.v.s);
}

rt_dict *rt_globals_dict(void)
{
    if (!g_live_dict) {
        g_live_dict = rt_dict_new();
        rt_gc_add_root(&g_live_dict, sizeof g_live_dict);
        rt_dict_set(g_live_dict, cstr_val("__name__"), cstr_val("__main__"));
        rt_dict_set(g_live_dict, cstr_val("__package__"), rt_val_none());
        rt_dict_set(g_live_dict, cstr_val("__spec__"), rt_val_none());
    }
    rt_dict *d = g_live_dict;
    for (int64_t i = 0; i < g_cap; i++) {
        if (!g_tab[i].name || !g_is_bound(&g_tab[i])) continue;
        rt_dict_set(d, rt_val_str(g_tab[i].name->s), *g_tab[i].slot);
    }
    if (g_extra) {
        for (int64_t i = 0; i < g_extra->nent; i++) {
            const rt_dict_entry *e = &g_extra->ent[i];
            if (e->key.tag == RT_T_DUMMY) continue;
            rt_dict_set(d, e->key, e->value);
        }
    }
    return d;
}

rt_val rt_match_args(rt_val cls, rt_val npos_v)
{
    int64_t npos = rt_val_as_int(npos_v);
    if (cls.tag != RT_T_CLASS) rt_fail("TypeError", "called match pattern must be a type");
    rt_class *c = cls.v.c;
    if (c == &rt_type_bool || c == &rt_type_bytearray || c == &rt_type_bytes || c == &rt_type_complex ||
        c == &rt_type_dict || c == &rt_type_float || c == &rt_type_frozenset || c == &rt_type_int ||
        c == &rt_type_list || c == &rt_type_set || c == &rt_type_str || c == &rt_type_tuple) {
        if (npos > 1) {
            rt_fail_fmt("TypeError", "%s() accepts 1 positional sub-pattern (%lld given)", c->name, (long long)npos);
        }
        return rt_val_none();
    }
    rt_val empty = rt_val_tuple(rt_tuple_new(0));
    rt_val ma = rt_val_getattr_default(cls, rt_name_c("__match_args__"), empty);
    if (ma.tag != RT_T_TUPLE) {
        rt_fail_fmt("TypeError", "%s.__match_args__ must be a tuple (got %s)", c->name, tag_name(ma));
    }
    if (ma.v.t->len < npos) {
        rt_fail_fmt("TypeError", "%s() accepts %lld positional sub-pattern%s (%lld given)",
                    c->name, (long long)ma.v.t->len, ma.v.t->len == 1 ? "" : "s", (long long)npos);
    }
    for (int64_t i = 0; i < npos; i++) {
        if (ma.v.t->items[i].tag != RT_T_STR) {
            rt_fail_fmt("TypeError", "%s.__match_args__[%lld] must be a str (got %s)",
                        c->name, (long long)i, tag_name(ma.v.t->items[i]));
        }
    }
    return ma;
}
