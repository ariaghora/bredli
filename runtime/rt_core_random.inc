/* canopy runtime: the native core `_random` (docs/DESIGN.md, "Native cores").  Included by rt.c after rt_core.inc.
 *
 * A port of CPython 3.15's Modules/_randommodule.c: the Mersenne Twister MT19937, seeding with init_by_array from the absolute value of an
 * int split into 32-bit words (little endian), `random()` from two 32-bit words, `getrandbits(k)`, `getstate()` / `setstate()` as a tuple of
 * 625 ints.  Behaviour (including every error text) was compared with python3 3.15.3 (tests/dynamic/native_random_*.py).
 *
 * What 3.15.3 does and this file copies: `_random.Random` has a plain `__new__` that allocates an all-zero state (index 0), and an
 * `__init__(self, x=None)` that seeds.  So a subclass with its own `__init__` that never seeds has the zero state and `random()` gives 0.0.
 *
 * A user class may derive from it (`class Random(_random.Random)`): the generated instance struct starts with rt_obj and then room for
 * rt_mt_state at the same offset as in rt_random_obj, so these functions work on the instances of the subclass.
 *
 * Big ints (F13, runtime/rt_big.inc).  The int representation enters this file in exactly three places, each marked "INT HOOK": rand_int_key
 * (an int's absolute value as little-endian 32-bit words, for seed), rand_k_of (the argument of getrandbits) and rand_words_int (the words of
 * getrandbits(k) as an int).  They use the limbs of rt_big (32 bits, least significant first), which are the words CPython's code works on, so
 * seed(n), getrandbits(k) and setstate work for ints of any size.  Everything else works on 32-bit words. */

#include <stdio.h>
#include <time.h>

#define MT_N 624
#define MT_M 397
#define MT_MATRIX_A 0x9908b0dfU
#define MT_UPPER 0x80000000U
#define MT_LOWER 0x7fffffffU

static uint32_t mt_next(rt_mt_state *s)
{
    uint32_t y;
    static const uint32_t mag01[2] = { 0x0U, MT_MATRIX_A };
    uint32_t *mt = s->state;
    if (s->index >= MT_N) {
        int kk;
        for (kk = 0; kk < MT_N - MT_M; kk++) {
            y = (mt[kk] & MT_UPPER) | (mt[kk + 1] & MT_LOWER);
            mt[kk] = mt[kk + MT_M] ^ (y >> 1) ^ mag01[y & 0x1U];
        }
        for (; kk < MT_N - 1; kk++) {
            y = (mt[kk] & MT_UPPER) | (mt[kk + 1] & MT_LOWER);
            mt[kk] = mt[kk + (MT_M - MT_N)] ^ (y >> 1) ^ mag01[y & 0x1U];
        }
        y = (mt[MT_N - 1] & MT_UPPER) | (mt[0] & MT_LOWER);
        mt[MT_N - 1] = mt[MT_M - 1] ^ (y >> 1) ^ mag01[y & 0x1U];
        s->index = 0;
    }
    y = mt[s->index++];
    y ^= (y >> 11);
    y ^= (y << 7) & 0x9d2c5680U;
    y ^= (y << 15) & 0xefc60000U;
    y ^= (y >> 18);
    return y;
}

static double mt_random(rt_mt_state *s)
{
    uint32_t a = mt_next(s) >> 5, b = mt_next(s) >> 6;          /* two separate declarators: a is drawn first, as in CPython */
    return (a * 67108864.0 + b) * (1.0 / 9007199254740992.0);
}

static void mt_init_genrand(rt_mt_state *s, uint32_t seed)
{
    s->state[0] = seed;
    for (int i = 1; i < MT_N; i++)
        s->state[i] = (uint32_t)(1812433253U * (s->state[i - 1] ^ (s->state[i - 1] >> 30)) + (uint32_t)i);
    s->index = MT_N;
}

static void mt_init_by_array(rt_mt_state *s, const uint32_t *key, int key_length)
{
    int i, j, k;
    uint32_t *mt = s->state;
    mt_init_genrand(s, 19650218U);
    i = 1;
    j = 0;
    k = MT_N > key_length ? MT_N : key_length;
    for (; k; k--) {
        mt[i] = (uint32_t)((mt[i] ^ ((mt[i - 1] ^ (mt[i - 1] >> 30)) * 1664525U)) + key[j] + (uint32_t)j);
        i++;
        j++;
        if (i >= MT_N) { mt[0] = mt[MT_N - 1]; i = 1; }
        if (j >= key_length) j = 0;
    }
    for (k = MT_N - 1; k; k--) {
        mt[i] = (uint32_t)((mt[i] ^ ((mt[i - 1] ^ (mt[i - 1] >> 30)) * 1566083941U)) - (uint32_t)i);
        i++;
        if (i >= MT_N) { mt[0] = mt[MT_N - 1]; i = 1; }
    }
    mt[0] = 0x80000000U;
}

/* seed(None): 624 words from the operating system (CPython: PyOS_URandomNonblock), else the time and the clock as the worst fallback */
static void mt_seed_entropy(rt_mt_state *s)
{
    uint32_t key[MT_N];
    bool ok = false;
    FILE *f = fopen("/dev/urandom", "rb");
    if (f) {
        ok = fread(key, sizeof(uint32_t), MT_N, f) == MT_N;
        fclose(f);
    }
    if (!ok) {
        static uint32_t counter;
        uint64_t t = (uint64_t)time(NULL), c = (uint64_t)clock(), x = t * 0x9E3779B97F4A7C15ULL + c + (uint64_t)(++counter) + (uint64_t)(uintptr_t)s;
        for (int i = 0; i < MT_N; i++) {
            x = x * 6364136223846793005ULL + 1442695040888963407ULL;
            key[i] = (uint32_t)(x >> 32);
        }
    }
    mt_init_by_array(s, key, MT_N);
}

/* CPython's hash(float) (Python/pyhash.c, _Py_HashDouble): the seed of Random(2.5) is the unsigned value of this hash */
static int64_t py_hash_double(double v)
{
    const uint64_t modulus = (((uint64_t)1) << 61) - 1;
    if (isinf(v)) return v > 0 ? 314159 : -314159;
    if (isnan(v)) return 0;
    int e;
    double m = frexp(v, &e);
    int sign = 1;
    if (m < 0) { sign = -1; m = -m; }
    uint64_t x = 0;
    while (m != 0.0) {
        x = ((x << 28) & modulus) | (x >> (61 - 28));
        m *= 268435456.0;
        e -= 28;
        uint64_t y = (uint64_t)m;
        m -= (double)y;
        x += y;
        if (x >= modulus) x -= modulus;
    }
    e = e >= 0 ? e % 61 : 61 - 1 - ((-1 - e) % 61);
    x = ((x << e) & modulus) | (x >> (61 - e));
    int64_t r = sign < 0 ? (int64_t)((uint64_t)0 - x) : (int64_t)x;
    if (r == -1) r = -2;
    return r;
}

/* INT HOOK 1 of 3: seed(n) for an int (RT_T_INT, RT_T_BOOL or RT_T_BIG): init_by_array over the words of |n|, at least one word (0 is [0]). */
static void rand_seed_int(rt_mt_state *s, rt_val a)
{
    bview v;
    bv_set(&v, a);
    if (v.n == 0) {
        static const uint32_t zero[1] = { 0 };
        mt_init_by_array(s, zero, 1);
        return;
    }
    if (v.n > (int64_t)1 << 30) rt_fail("MemoryError", "");
    mt_init_by_array(s, v.d, (int)v.n);
}

/* INT HOOK 2 of 3: the argument k of getrandbits as a non-negative count of bits.  Errors are CPython's: a k of 2**63 to 2**64 - 1 is a valid
 * C uint64_t that nothing can allocate (MemoryError), a larger one is an OverflowError. */
static uint64_t rand_k_of(rt_val k)
{
    if (!rt_val_is_int(k) && !rt_val_is_bool(k) && !rt_val_is_big(k)) rt_fail_fmt("TypeError", "'%s' object cannot be interpreted as an integer", tag_name(k));
    if (rt_val_is_big(k)) {
        if (rt_val_big_ptr(k)->neg) rt_fail("ValueError", "Cannot convert negative int");
        if (rt_val_big_ptr(k)->n > 2) rt_fail("OverflowError", "Python int too large for C uint64_t");
        rt_fail("MemoryError", "");
    }
    if (rt_val_i48(k) < 0) rt_fail("ValueError", "Cannot convert negative int");
    return (uint64_t)rt_val_i48(k);
}

/* INT HOOK 3 of 3: the value of the number held in `words` (little endian) as an int: a plain int when it fits int64, else a big int. */
static rt_val rand_words_int(const uint32_t *w, uint64_t nwords)
{
    return big_from_mag(w, (int64_t)nwords, 0);
}

static void rand_seed_val(rt_mt_state *s, rt_val arg)
{
    uint32_t key[2];
    if (rt_val_is_none(arg)) { mt_seed_entropy(s); return; }
    if (rt_val_is_int(arg) || rt_val_is_bool(arg) || rt_val_is_big(arg)) {
        rand_seed_int(s, arg);
        return;
    }
    /* not an int: CPython seeds with PyObject_Hash(arg) as an unsigned 64-bit number, which is what hash() gives (py_hash: str and bytes as under
     * PYTHONHASHSEED=0, the policy of rt_f3_hash); an unhashable argument is a TypeError */
    const char *bad = NULL;
    int64_t hv = rt_val_is_float(arg) ? py_hash_double(rt_val_flt(arg)) : py_hash(arg, &bad);
    if (bad) rt_fail_fmt("TypeError", "unhashable type: '%s'", bad);
    uint64_t h = (uint64_t)(hv == -1 ? -2 : hv);
    key[0] = (uint32_t)h;
    key[1] = (uint32_t)(h >> 32);
    mt_init_by_array(s, key, (h >> 32) ? 2 : 1);
}

static rt_mt_state *rand_self(rt_val *a, int64_t n, const char *meth)
{
    if (n < 1 || !rt_val_is_obj(a[0]) || !rt_class_is_subclass(rt_val_obj_ptr(a[0])->cls, &rt_nc__random_Random))
        rt_fail_fmt("TypeError", "descriptor '%s' for '_random.Random' objects doesn't apply to a '%s' object", meth, n < 1 ? "NoneType" : tag_name(a[0]));
    return &((rt_random_obj *)rt_val_obj_ptr(a[0]))->mt;
}

static rt_val nr_random(rt_val *a, int64_t n)
{
    rt_mt_state *s = rand_self(a, n, "random");
    if (n != 1) rt_fail_fmt("TypeError", "Random.random() takes no arguments (%lld given)", (long long)(n - 1));
    return rt_val_float(mt_random(s));
}

static rt_val nr_seed(rt_val *a, int64_t n)
{
    rt_mt_state *s = rand_self(a, n, "seed");
    if (n > 2) rt_fail_fmt("TypeError", "seed expected at most 1 argument, got %lld", (long long)(n - 1));
    rand_seed_val(s, n == 2 ? a[1] : rt_val_none());
    return rt_val_none();
}

static rt_val nr_init(rt_val *a, int64_t n)
{
    rt_mt_state *s = rand_self(a, n, "__init__");
    if (n > 2) rt_fail_fmt("TypeError", "Random expected at most 1 argument, got %lld", (long long)(n - 1));
    rand_seed_val(s, n == 2 ? a[1] : rt_val_none());
    return rt_val_none();
}

static rt_val nr_getrandbits(rt_val *a, int64_t n)
{
    rt_mt_state *s = rand_self(a, n, "getrandbits");
    if (n != 2) rt_fail_fmt("TypeError", "Random.getrandbits() takes exactly one argument (%lld given)", (long long)(n - 1));
    uint64_t k = rand_k_of(a[1]);
    if (k == 0) return rt_val_int(0);
    if (k <= 32) return rt_val_int((rt_int)(mt_next(s) >> (32 - (int)k)));
    if (k > ((uint64_t)1 << 31)) rt_fail("MemoryError", "");
    uint64_t words = (k - 1) / 32 + 1;
    uint32_t *w = rt_alloc((size_t)words * sizeof *w);
    for (uint64_t i = 0; i < words; i++, k -= 32) {         /* least significant word first, as CPython fills its word array */
        uint32_t r = mt_next(s);
        if (k < 32) r >>= (32 - (int)k);                    /* drop the least significant bits of the last word */
        w[i] = r;
    }
    return rand_words_int(w, words);
}

static rt_val nr_getstate(rt_val *a, int64_t n)
{
    rt_mt_state *s = rand_self(a, n, "getstate");
    if (n != 1) rt_fail_fmt("TypeError", "Random.getstate() takes no arguments (%lld given)", (long long)(n - 1));
    rt_tuple *t = rt_tuple_new(MT_N + 1);
    for (int i = 0; i < MT_N; i++) t->items[i] = rt_val_int((rt_int)s->state[i]);
    t->items[MT_N] = rt_val_int((rt_int)s->index);
    return rt_val_tuple(t);
}

static rt_val nr_setstate(rt_val *a, int64_t n)
{
    rt_mt_state *s = rand_self(a, n, "setstate");
    if (n != 2) rt_fail_fmt("TypeError", "Random.setstate() takes exactly one argument (%lld given)", (long long)(n - 1));
    if (!rt_val_is_tuple(a[1])) rt_fail("TypeError", "state vector must be a tuple");
    rt_tuple *t = rt_val_tuple_ptr(a[1]);
    if (t->len != MT_N + 1) rt_fail("ValueError", "state vector is the wrong size");
    for (int i = 0; i < MT_N; i++) {                        /* element by element, like CPython: an error leaves the earlier words stored */
        rt_val e = t->items[i];
        if (!rt_val_is_int(e) && !rt_val_is_bool(e) && !rt_val_is_big(e)) rt_fail("TypeError", "an integer is required");
        bview ev;
        bv_set(&ev, e);
        if (ev.neg) rt_fail("OverflowError", "can't convert negative value to unsigned int");
        if (ev.n > 2) rt_fail("OverflowError", "Python int too large to convert to C unsigned long");
        s->state[i] = ev.n > 0 ? ev.d[0] : 0;                /* (uint32_t) of the unsigned long: the low word */
    }
    rt_val ix = t->items[MT_N];
    if (!rt_val_is_int(ix) && !rt_val_is_bool(ix)) rt_fail_fmt("TypeError", "'%s' object cannot be interpreted as an integer", tag_name(ix));
    if (rt_val_i48(ix) < 0 || rt_val_i48(ix) > MT_N) rt_fail("ValueError", "invalid state");
    s->index = (int)rt_val_i48(ix);
    return rt_val_none();
}

/* function objects and slots are written with designated initialisers, so a member added to rt_func or rt_slot later stays zero */
#define NR_FUNC(var, cfn, qual) static rt_func var = { .fn = cfn, .name = qual, .nparams = -1 }
NR_FUNC(nf_random_init, nr_init, "Random.__init__");
NR_FUNC(nf_random_random, nr_random, "Random.random");
NR_FUNC(nf_random_seed, nr_seed, "Random.seed");
NR_FUNC(nf_random_getstate, nr_getstate, "Random.getstate");
NR_FUNC(nf_random_setstate, nr_setstate, "Random.setstate");
NR_FUNC(nf_random_getrandbits, nr_getrandbits, "Random.getrandbits");

#define NR_SLOT(label, fobj) RT_SLOT_FN(label, fobj)
static rt_slot random_slots[] = {
    NR_SLOT("__init__", nf_random_init),
    NR_SLOT("random", nf_random_random),
    NR_SLOT("seed", nf_random_seed),
    NR_SLOT("getstate", nf_random_getstate),
    NR_SLOT("setstate", nf_random_setstate),
    NR_SLOT("getrandbits", nf_random_getrandbits),
};

rt_class rt_nc__random_Random = { .name = "Random", .slots = random_slots, .nslots = 6, .size = sizeof(rt_random_obj) };

static void nm_build__random(rt_obj *m)
{
    nm_set(m, "Random", rt_val_class(&rt_nc__random_Random));
}

void rt_reg_mod__random(void) { rt_native_register("_random", nm_build__random); }
