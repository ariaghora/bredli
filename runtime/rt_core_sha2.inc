/* canopy runtime: the native core `_sha2` (docs/DESIGN.md, "Native cores").  Included by rt.c after rt_core_bisect.inc.
 *
 * SHA-224, SHA-256, SHA-384 and SHA-512 as in FIPS 180-4, the four constructors of CPython 3.15's Modules/_sha2/sha2module.c, which
 * Lib/random.py reaches for `seed(str)`: `from _sha2 import sha512 as _sha512`.  Each constructor is a class (CPython: a builtin function that
 * returns an instance of `_sha2.SHA512Type`); an instance has update(data), digest(), hexdigest(), copy() and the class-level name,
 * digest_size and block_size.  Not done (docs/GAPS.md): the keyword arguments `usedforsecurity=` and `string=` of the constructors, and the
 * attribute `_sha2.SHA512Type` itself.  The constants K and the initial values H are the fractional parts of the cube and square roots of the
 * first primes (generated with integer arithmetic and checked against the published digests: tests/dynamic/native_sha2.py). */

static const uint32_t sha2_k256[64] = {
    0x428a2f98U, 0x71374491U, 0xb5c0fbcfU, 0xe9b5dba5U, 0x3956c25bU, 0x59f111f1U, 0x923f82a4U, 0xab1c5ed5U,
    0xd807aa98U, 0x12835b01U, 0x243185beU, 0x550c7dc3U, 0x72be5d74U, 0x80deb1feU, 0x9bdc06a7U, 0xc19bf174U,
    0xe49b69c1U, 0xefbe4786U, 0x0fc19dc6U, 0x240ca1ccU, 0x2de92c6fU, 0x4a7484aaU, 0x5cb0a9dcU, 0x76f988daU,
    0x983e5152U, 0xa831c66dU, 0xb00327c8U, 0xbf597fc7U, 0xc6e00bf3U, 0xd5a79147U, 0x06ca6351U, 0x14292967U,
    0x27b70a85U, 0x2e1b2138U, 0x4d2c6dfcU, 0x53380d13U, 0x650a7354U, 0x766a0abbU, 0x81c2c92eU, 0x92722c85U,
    0xa2bfe8a1U, 0xa81a664bU, 0xc24b8b70U, 0xc76c51a3U, 0xd192e819U, 0xd6990624U, 0xf40e3585U, 0x106aa070U,
    0x19a4c116U, 0x1e376c08U, 0x2748774cU, 0x34b0bcb5U, 0x391c0cb3U, 0x4ed8aa4aU, 0x5b9cca4fU, 0x682e6ff3U,
    0x748f82eeU, 0x78a5636fU, 0x84c87814U, 0x8cc70208U, 0x90befffaU, 0xa4506cebU, 0xbef9a3f7U, 0xc67178f2U,
};
static const uint64_t sha2_k512[80] = {
    0x428a2f98d728ae22ULL, 0x7137449123ef65cdULL, 0xb5c0fbcfec4d3b2fULL, 0xe9b5dba58189dbbcULL,
    0x3956c25bf348b538ULL, 0x59f111f1b605d019ULL, 0x923f82a4af194f9bULL, 0xab1c5ed5da6d8118ULL,
    0xd807aa98a3030242ULL, 0x12835b0145706fbeULL, 0x243185be4ee4b28cULL, 0x550c7dc3d5ffb4e2ULL,
    0x72be5d74f27b896fULL, 0x80deb1fe3b1696b1ULL, 0x9bdc06a725c71235ULL, 0xc19bf174cf692694ULL,
    0xe49b69c19ef14ad2ULL, 0xefbe4786384f25e3ULL, 0x0fc19dc68b8cd5b5ULL, 0x240ca1cc77ac9c65ULL,
    0x2de92c6f592b0275ULL, 0x4a7484aa6ea6e483ULL, 0x5cb0a9dcbd41fbd4ULL, 0x76f988da831153b5ULL,
    0x983e5152ee66dfabULL, 0xa831c66d2db43210ULL, 0xb00327c898fb213fULL, 0xbf597fc7beef0ee4ULL,
    0xc6e00bf33da88fc2ULL, 0xd5a79147930aa725ULL, 0x06ca6351e003826fULL, 0x142929670a0e6e70ULL,
    0x27b70a8546d22ffcULL, 0x2e1b21385c26c926ULL, 0x4d2c6dfc5ac42aedULL, 0x53380d139d95b3dfULL,
    0x650a73548baf63deULL, 0x766a0abb3c77b2a8ULL, 0x81c2c92e47edaee6ULL, 0x92722c851482353bULL,
    0xa2bfe8a14cf10364ULL, 0xa81a664bbc423001ULL, 0xc24b8b70d0f89791ULL, 0xc76c51a30654be30ULL,
    0xd192e819d6ef5218ULL, 0xd69906245565a910ULL, 0xf40e35855771202aULL, 0x106aa07032bbd1b8ULL,
    0x19a4c116b8d2d0c8ULL, 0x1e376c085141ab53ULL, 0x2748774cdf8eeb99ULL, 0x34b0bcb5e19b48a8ULL,
    0x391c0cb3c5c95a63ULL, 0x4ed8aa4ae3418acbULL, 0x5b9cca4f7763e373ULL, 0x682e6ff3d6b2b8a3ULL,
    0x748f82ee5defb2fcULL, 0x78a5636f43172f60ULL, 0x84c87814a1f0ab72ULL, 0x8cc702081a6439ecULL,
    0x90befffa23631e28ULL, 0xa4506cebde82bde9ULL, 0xbef9a3f7b2c67915ULL, 0xc67178f2e372532bULL,
    0xca273eceea26619cULL, 0xd186b8c721c0c207ULL, 0xeada7dd6cde0eb1eULL, 0xf57d4f7fee6ed178ULL,
    0x06f067aa72176fbaULL, 0x0a637dc5a2c898a6ULL, 0x113f9804bef90daeULL, 0x1b710b35131c471bULL,
    0x28db77f523047d84ULL, 0x32caab7b40c72493ULL, 0x3c9ebe0a15c9bebcULL, 0x431d67c49c100d4cULL,
    0x4cc5d4becb3e42b6ULL, 0x597f299cfc657e2aULL, 0x5fcb6fab3ad6faecULL, 0x6c44198c4a475817ULL,
};
static const uint32_t sha2_h224[8] = {
    0xc1059ed8U, 0x367cd507U, 0x3070dd17U, 0xf70e5939U, 0xffc00b31U, 0x68581511U, 0x64f98fa7U, 0xbefa4fa4U,
};
static const uint32_t sha2_h256[8] = {
    0x6a09e667U, 0xbb67ae85U, 0x3c6ef372U, 0xa54ff53aU, 0x510e527fU, 0x9b05688cU, 0x1f83d9abU, 0x5be0cd19U,
};
static const uint64_t sha2_h384[8] = {
    0xcbbb9d5dc1059ed8ULL, 0x629a292a367cd507ULL, 0x9159015a3070dd17ULL, 0x152fecd8f70e5939ULL,
    0x67332667ffc00b31ULL, 0x8eb44a8768581511ULL, 0xdb0c2e0d64f98fa7ULL, 0x47b5481dbefa4fa4ULL,
};
static const uint64_t sha2_h512[8] = {
    0x6a09e667f3bcc908ULL, 0xbb67ae8584caa73bULL, 0x3c6ef372fe94f82bULL, 0xa54ff53a5f1d36f1ULL,
    0x510e527fade682d1ULL, 0x9b05688c2b3e6c1fULL, 0x1f83d9abfb41bd6bULL, 0x5be0cd19137e2179ULL,
};

/* kind: 0 SHA-224, 1 SHA-256, 2 SHA-384, 3 SHA-512.  h holds the 32-bit words of the first two kinds in its low halves. */
typedef struct {
    rt_obj hdr;
    int kind;
    uint64_t h[8];
    uint64_t len_lo, len_hi;                 /* the number of bytes hashed, 128 bits */
    uint8_t buf[128];
    size_t buflen;
} sha2_obj;

static const char *const sha2_names[4] = { "sha224", "sha256", "sha384", "sha512" };
static const char *const sha2_ctor_names[4] = { "SHA224Type", "SHA256Type", "SHA384Type", "SHA512Type" };
static const int64_t sha2_digest_sizes[4] = { 28, 32, 48, 64 };

static size_t sha2_block_size(int kind) { return kind < 2 ? 64 : 128; }

#define SHA2_ROR32(x, n) (((x) >> (n)) | ((x) << (32 - (n))))
#define SHA2_ROR64(x, n) (((x) >> (n)) | ((x) << (64 - (n))))

static void sha2_block256(uint64_t *hs, const uint8_t *p)
{
    uint32_t w[64];
    for (int i = 0; i < 16; i++)
        w[i] = ((uint32_t)p[4 * i] << 24) | ((uint32_t)p[4 * i + 1] << 16) | ((uint32_t)p[4 * i + 2] << 8) | (uint32_t)p[4 * i + 3];
    for (int i = 16; i < 64; i++) {
        uint32_t s0 = SHA2_ROR32(w[i - 15], 7) ^ SHA2_ROR32(w[i - 15], 18) ^ (w[i - 15] >> 3);
        uint32_t s1 = SHA2_ROR32(w[i - 2], 17) ^ SHA2_ROR32(w[i - 2], 19) ^ (w[i - 2] >> 10);
        w[i] = w[i - 16] + s0 + w[i - 7] + s1;
    }
    uint32_t a = (uint32_t)hs[0], b = (uint32_t)hs[1], c = (uint32_t)hs[2], d = (uint32_t)hs[3];
    uint32_t e = (uint32_t)hs[4], f = (uint32_t)hs[5], g = (uint32_t)hs[6], h = (uint32_t)hs[7];
    for (int i = 0; i < 64; i++) {
        uint32_t t1 = h + (SHA2_ROR32(e, 6) ^ SHA2_ROR32(e, 11) ^ SHA2_ROR32(e, 25)) + ((e & f) ^ (~e & g)) + sha2_k256[i] + w[i];
        uint32_t t2 = (SHA2_ROR32(a, 2) ^ SHA2_ROR32(a, 13) ^ SHA2_ROR32(a, 22)) + ((a & b) ^ (a & c) ^ (b & c));
        h = g; g = f; f = e; e = d + t1; d = c; c = b; b = a; a = t1 + t2;
    }
    hs[0] = (uint32_t)(hs[0] + a); hs[1] = (uint32_t)(hs[1] + b); hs[2] = (uint32_t)(hs[2] + c); hs[3] = (uint32_t)(hs[3] + d);
    hs[4] = (uint32_t)(hs[4] + e); hs[5] = (uint32_t)(hs[5] + f); hs[6] = (uint32_t)(hs[6] + g); hs[7] = (uint32_t)(hs[7] + h);
}

static void sha2_block512(uint64_t *hs, const uint8_t *p)
{
    uint64_t w[80];
    for (int i = 0; i < 16; i++) {
        uint64_t x = 0;
        for (int j = 0; j < 8; j++) x = (x << 8) | p[8 * i + j];
        w[i] = x;
    }
    for (int i = 16; i < 80; i++) {
        uint64_t s0 = SHA2_ROR64(w[i - 15], 1) ^ SHA2_ROR64(w[i - 15], 8) ^ (w[i - 15] >> 7);
        uint64_t s1 = SHA2_ROR64(w[i - 2], 19) ^ SHA2_ROR64(w[i - 2], 61) ^ (w[i - 2] >> 6);
        w[i] = w[i - 16] + s0 + w[i - 7] + s1;
    }
    uint64_t a = hs[0], b = hs[1], c = hs[2], d = hs[3], e = hs[4], f = hs[5], g = hs[6], h = hs[7];
    for (int i = 0; i < 80; i++) {
        uint64_t t1 = h + (SHA2_ROR64(e, 14) ^ SHA2_ROR64(e, 18) ^ SHA2_ROR64(e, 41)) + ((e & f) ^ (~e & g)) + sha2_k512[i] + w[i];
        uint64_t t2 = (SHA2_ROR64(a, 28) ^ SHA2_ROR64(a, 34) ^ SHA2_ROR64(a, 39)) + ((a & b) ^ (a & c) ^ (b & c));
        h = g; g = f; f = e; e = d + t1; d = c; c = b; b = a; a = t1 + t2;
    }
    hs[0] += a; hs[1] += b; hs[2] += c; hs[3] += d; hs[4] += e; hs[5] += f; hs[6] += g; hs[7] += h;
}

static void sha2_reset(sha2_obj *o, int kind)
{
    o->kind = kind;
    for (int i = 0; i < 8; i++) {
        switch (kind) {
        case 0: o->h[i] = sha2_h224[i]; break;
        case 1: o->h[i] = sha2_h256[i]; break;
        case 2: o->h[i] = sha2_h384[i]; break;
        default: o->h[i] = sha2_h512[i]; break;
        }
    }
    o->len_lo = 0;
    o->len_hi = 0;
    o->buflen = 0;
}

static void sha2_update(sha2_obj *o, const uint8_t *p, size_t n)
{
    size_t bs = sha2_block_size(o->kind);
    uint64_t lo = o->len_lo + (uint64_t)n;
    if (lo < o->len_lo) o->len_hi++;
    o->len_lo = lo;
    while (n > 0) {
        size_t take = bs - o->buflen;
        if (take > n) take = n;
        memcpy(o->buf + o->buflen, p, take);
        o->buflen += take;
        p += take;
        n -= take;
        if (o->buflen == bs) {
            if (o->kind < 2) sha2_block256(o->h, o->buf);
            else sha2_block512(o->h, o->buf);
            o->buflen = 0;
        }
    }
}

/* the digest of what was hashed so far; the object itself is left as it was (the padding goes into a copy) */
static void sha2_final(const sha2_obj *o, uint8_t *out)
{
    sha2_obj t = *o;
    size_t bs = sha2_block_size(t.kind), lenbytes = t.kind < 2 ? 8 : 16;
    uint64_t bits_lo = t.len_lo << 3, bits_hi = (t.len_hi << 3) | (t.len_lo >> 61);
    uint8_t one = 0x80, zero = 0, lenbuf[16];
    sha2_update(&t, &one, 1);
    while (t.buflen != bs - lenbytes) sha2_update(&t, &zero, 1);
    for (size_t i = 0; i < 8; i++) {
        lenbuf[lenbytes - 1 - i] = (uint8_t)(bits_lo >> (8 * i));
        if (lenbytes == 16) lenbuf[7 - i] = (uint8_t)(bits_hi >> (8 * i));
    }
    sha2_update(&t, lenbuf, lenbytes);
    size_t wsize = t.kind < 2 ? 4 : 8, total = (size_t)sha2_digest_sizes[t.kind];
    for (size_t i = 0; i < total; i++) out[i] = (uint8_t)(t.h[i / wsize] >> (8 * (wsize - 1 - i % wsize)));
}

static sha2_obj *sha2_self(rt_val *a, int64_t n, const char *meth)
{
    if (n >= 1 && rt_val_is_obj(a[0]) && rt_val_obj_ptr(a[0])->cls->size == sizeof(sha2_obj) && rt_val_obj_ptr(a[0])->cls->name != NULL && strncmp(rt_val_obj_ptr(a[0])->cls->name, "SHA", 3) == 0)
        return (sha2_obj *)rt_val_obj_ptr(a[0]);
    rt_fail_fmt("TypeError", "descriptor '%s' for '_sha2.SHA512Type' objects doesn't apply to a '%s' object", meth, n < 1 ? "NoneType" : tag_name(a[0]));
}

/* the bytes of a bytes-like argument (CPython: GET_BUFFER_VIEW_OR_ERROUT, a str is refused) */
static const uint8_t *sha2_data(rt_val v, size_t *n)
{
    if (rt_val_is_str(v)) rt_fail("TypeError", "Strings must be encoded before hashing");
    if (!RT_BYTESLIKE_P(v)) rt_fail("TypeError", "object supporting the buffer API required");
    rt_bytes *b = rt_val_bytes_ptr(v);
    *n = (size_t)b->len;
    if (!rt_val_is_memview(v) || b->stride == 1 || b->len == 0) return b->p;
    uint8_t *flat = rt_alloc((size_t)b->len);
    for (int64_t i = 0; i < b->len; i++) flat[i] = b->p[i * b->stride];
    return flat;
}

static rt_val sha2_init(rt_val *a, int64_t n)
{
    sha2_obj *o = sha2_self(a, n, "__init__");
    if (n > 2) rt_fail_fmt("TypeError", "%s() takes at most 1 argument (%lld given)", sha2_ctor_names[0], (long long)(n - 1));
    int kind = 3;
    for (int k = 0; k < 4; k++) if (strcmp(o->hdr.cls->name, sha2_ctor_names[k]) == 0) kind = k;
    sha2_reset(o, kind);
    if (n == 2) {
        size_t len;
        const uint8_t *p = sha2_data(a[1], &len);
        sha2_update(o, p, len);
    }
    return rt_val_none();
}

static rt_val sha2_m_update(rt_val *a, int64_t n)
{
    sha2_obj *o = sha2_self(a, n, "update");
    if (n != 2) rt_fail_fmt("TypeError", "update() takes exactly one argument (%lld given)", (long long)(n - 1));
    size_t len;
    const uint8_t *p = sha2_data(a[1], &len);
    sha2_update(o, p, len);
    return rt_val_none();
}

static rt_val sha2_m_digest(rt_val *a, int64_t n)
{
    sha2_obj *o = sha2_self(a, n, "digest");
    if (n != 1) rt_fail_fmt("TypeError", "digest() takes no arguments (%lld given)", (long long)(n - 1));
    uint8_t out[64];
    sha2_final(o, out);
    return rt_bytes_from(out, sha2_digest_sizes[o->kind]);
}

static rt_val sha2_m_hexdigest(rt_val *a, int64_t n)
{
    sha2_obj *o = sha2_self(a, n, "hexdigest");
    if (n != 1) rt_fail_fmt("TypeError", "hexdigest() takes no arguments (%lld given)", (long long)(n - 1));
    uint8_t out[64];
    static const char hex[] = "0123456789abcdef";
    sha2_final(o, out);
    int64_t size = sha2_digest_sizes[o->kind];
    char *s = rt_alloc((size_t)(2 * size + 1));
    for (int64_t i = 0; i < size; i++) {
        s[2 * i] = hex[out[i] >> 4];
        s[2 * i + 1] = hex[out[i] & 15];
    }
    s[2 * size] = 0;
    return rt_val_str((rt_str){ s, 2 * size });
}

static rt_val sha2_m_copy(rt_val *a, int64_t n)
{
    sha2_obj *o = sha2_self(a, n, "copy");
    if (n != 1) rt_fail_fmt("TypeError", "copy() takes no arguments (%lld given)", (long long)(n - 1));
    rt_obj *c = rt_obj_new(o->hdr.cls, sizeof(sha2_obj));
    memcpy((char *)c + sizeof(rt_obj), (const char *)o + sizeof(rt_obj), sizeof(sha2_obj) - sizeof(rt_obj));
    return rt_val_obj(c);
}

#define SHA2_FUNC(var, cfn, qual) static rt_func var = { .fn = cfn, .name = qual, .nparams = -1 }
SHA2_FUNC(sha2_f_init, sha2_init, "SHA512Type.__init__");
SHA2_FUNC(sha2_f_update, sha2_m_update, "SHA512Type.update");
SHA2_FUNC(sha2_f_digest, sha2_m_digest, "SHA512Type.digest");
SHA2_FUNC(sha2_f_hexdigest, sha2_m_hexdigest, "SHA512Type.hexdigest");
SHA2_FUNC(sha2_f_copy, sha2_m_copy, "SHA512Type.copy");

#define SHA2_SLOT(label, fobj) RT_SLOT_FN(label, fobj)
static rt_slot sha2_slots[] = {
    SHA2_SLOT("__init__", sha2_f_init),
    SHA2_SLOT("update", sha2_f_update),
    SHA2_SLOT("digest", sha2_f_digest),
    SHA2_SLOT("hexdigest", sha2_f_hexdigest),
    SHA2_SLOT("copy", sha2_f_copy),
};

/* name, digest_size and block_size are class attributes here (properties of the type in CPython); the values are set when the module is built */
static rt_cattr sha2_cattrs[4][3] = {
    { RT_CATTR("name"), RT_CATTR("digest_size"), RT_CATTR("block_size") },
    { RT_CATTR("name"), RT_CATTR("digest_size"), RT_CATTR("block_size") },
    { RT_CATTR("name"), RT_CATTR("digest_size"), RT_CATTR("block_size") },
    { RT_CATTR("name"), RT_CATTR("digest_size"), RT_CATTR("block_size") },
};
#define SHA2_CLASS(nm, k) { .name = nm, .slots = sha2_slots, .nslots = 5, .cattrs = sha2_cattrs[k], .ncattrs = 3, .size = sizeof(sha2_obj) }
static rt_class sha2_classes[4] = {
    SHA2_CLASS("SHA224Type", 0), SHA2_CLASS("SHA256Type", 1), SHA2_CLASS("SHA384Type", 2), SHA2_CLASS("SHA512Type", 3),
};

static void nm_build__sha2(rt_obj *m)
{
    for (int k = 0; k < 4; k++) {
        sha2_cattrs[k][0].value = rt_val_str((rt_str){ sha2_names[k], (int64_t)strlen(sha2_names[k]) });
        sha2_cattrs[k][0].present = 1;
        sha2_cattrs[k][1].value = rt_val_int(sha2_digest_sizes[k]);
        sha2_cattrs[k][1].present = 1;
        sha2_cattrs[k][2].value = rt_val_int((rt_int)sha2_block_size(k));
        sha2_cattrs[k][2].present = 1;
        nm_set(m, sha2_names[k], rt_val_class(&sha2_classes[k]));
    }
}

void rt_reg_mod__sha2(void) { rt_native_register("_sha2", nm_build__sha2); }
