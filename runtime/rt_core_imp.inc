/* canopy runtime: single-threaded native core `_imp` (C in CPython: Python/import.c).
 * Included by rt_core_imp.c (and rt.c amalgamation). Decoupled via rt_reg_mod__imp() so
 * programs that never import _imp / importlib link zero bytes of this unit.
 * Plain ISO C11 only. */

static int64_t imp_lock_depth;

static rt_val imp_acquire_lock(rt_val *a, int64_t n)
{
    (void)a;
    if (n != 0) rt_fail_fmt("TypeError", "acquire_lock() takes no arguments (%lld given)", (long long)n);
    imp_lock_depth++;
    return rt_val_none();
}

static rt_val imp_release_lock(rt_val *a, int64_t n)
{
    (void)a;
    if (n != 0) rt_fail_fmt("TypeError", "release_lock() takes no arguments (%lld given)", (long long)n);
    if (imp_lock_depth <= 0) rt_fail("RuntimeError", "not holding the import lock");
    imp_lock_depth--;
    return rt_val_none();
}

static rt_val imp_lock_held(rt_val *a, int64_t n)
{
    (void)a;
    if (n != 0) rt_fail_fmt("TypeError", "lock_held() takes no arguments (%lld given)", (long long)n);
    return rt_val_bool(imp_lock_depth > 0);
}

static int imp_is_builtin_name(const char *s, int64_t len)
{
    static const char *const builtin_names[] = {
        "_abc", "_ast", "_asyncio", "_codecs", "_collections", "_contextvars", "_datetime", "_functools", "_imp", "_io", "_locale", "_opcode",
        "_operator", "_signal", "_sre", "_stat", "_string", "_suggestions", "_symtable", "_sysconfig", "_thread", "_tokenize", "_tracemalloc",
        "_types", "_typing", "_warnings", "_weakref", "atexit", "builtins", "errno", "faulthandler", "gc", "itertools", "marshal", "posix", "pwd",
        "sys", "time",
    };
    if (len == 3 && memcmp(s, "sys", 3) == 0) return -1;
    if (len == 8 && memcmp(s, "builtins", 8) == 0) return -1;
    size_t count = sizeof builtin_names / sizeof builtin_names[0];
    for (size_t i = 0; i < count; i++) {
        if ((int64_t)strlen(builtin_names[i]) == len && memcmp(s, builtin_names[i], (size_t)len) == 0) {
            return 1;
        }
    }
    return 0;
}

static rt_val imp_is_builtin(rt_val *a, int64_t n)
{
    if (n != 1) rt_fail_fmt("TypeError", "is_builtin() takes exactly one argument (%lld given)", (long long)n);
    if (!rt_val_is_str(a[0])) rt_fail_fmt("TypeError", "is_builtin() argument must be str, not %s", tag_name(a[0]));
    return rt_val_int(imp_is_builtin_name(rt_val_str_ptr(a[0])->p ? rt_val_str_ptr(a[0])->p : "", rt_val_str_ptr(a[0])->len));
}

static rt_val imp_is_frozen(rt_val *a, int64_t n)
{
    if (n != 1) rt_fail_fmt("TypeError", "is_frozen() takes exactly one argument (%lld given)", (long long)n);
    if (!rt_val_is_str(a[0])) rt_fail_fmt("TypeError", "is_frozen() argument must be str, not %s", tag_name(a[0]));
    return rt_val_bool(false);
}

static rt_val imp_is_frozen_package(rt_val *a, int64_t n)
{
    if (n != 1) rt_fail_fmt("TypeError", "is_frozen_package() takes exactly one argument (%lld given)", (long long)n);
    if (!rt_val_is_str(a[0])) rt_fail_fmt("TypeError", "is_frozen_package() argument must be str, not %s", tag_name(a[0]));
    rt_fail_fmt("ImportError", "No such frozen object named '%.*s'", (int)rt_val_str_ptr(a[0])->len, rt_val_str_ptr(a[0])->p ? rt_val_str_ptr(a[0])->p : "");
}

static rt_val imp_get_frozen_object(rt_val *a, int64_t n)
{
    if (n < 1 || n > 2) rt_fail_fmt("TypeError", "get_frozen_object() takes 1 or 2 arguments (%lld given)", (long long)n);
    if (!rt_val_is_str(a[0])) rt_fail_fmt("TypeError", "get_frozen_object() argument 1 must be str, not %s", tag_name(a[0]));
    rt_fail_fmt("ImportError", "No such frozen object named '%.*s'", (int)rt_val_str_ptr(a[0])->len, rt_val_str_ptr(a[0])->p ? rt_val_str_ptr(a[0])->p : "");
}

static rt_val imp_find_frozen(rt_val *a, int64_t n)
{
    if (n < 1 || n > 2) rt_fail_fmt("TypeError", "find_frozen() takes 1 or 2 arguments (%lld given)", (long long)n);
    if (!rt_val_is_str(a[0])) rt_fail_fmt("TypeError", "find_frozen() argument 1 must be str, not %s", tag_name(a[0]));
    return rt_val_none();
}

static rt_val imp_init_frozen(rt_val *a, int64_t n)
{
    if (n != 1) rt_fail_fmt("TypeError", "init_frozen() takes exactly one argument (%lld given)", (long long)n);
    if (!rt_val_is_str(a[0])) rt_fail_fmt("TypeError", "init_frozen() argument must be str, not %s", tag_name(a[0]));
    return rt_val_none();
}

static rt_val imp_frozen_module_names(rt_val *a, int64_t n)
{
    (void)a;
    if (n != 0) rt_fail_fmt("TypeError", "_frozen_module_names() takes no arguments (%lld given)", (long long)n);
    return rt_val_list(rt_list_new());
}

static rt_val imp_extension_suffixes(rt_val *a, int64_t n)
{
    (void)a;
    if (n != 0) rt_fail_fmt("TypeError", "extension_suffixes() takes no arguments (%lld given)", (long long)n);
    static const char *const suffixes[] = {
#if defined(__APPLE__)
        ".cpython-315-darwin.so", ".abi3-darwin.so", ".abi3.so", ".abi3t-darwin.so", ".abi3t.so", ".so",
#else
        ".cpython-315-x86_64-linux-gnu.so", ".abi3.so", ".so",
#endif
    };
    rt_list *lst = rt_list_new();
    for (size_t i = 0; i < sizeof suffixes / sizeof suffixes[0]; i++) {
        rt_list_append(lst, sys_cstr(suffixes[i]));
    }
    return rt_val_list(lst);
}

static uint64_t imp_rotl64(uint64_t x, unsigned b) { return (x << b) | (x >> (64U - b)); }

static void imp_sipround(uint64_t *v0, uint64_t *v1, uint64_t *v2, uint64_t *v3)
{
    *v0 += *v1; *v1 = imp_rotl64(*v1, 13); *v1 ^= *v0; *v0 = imp_rotl64(*v0, 32);
    *v2 += *v3; *v3 = imp_rotl64(*v3, 16); *v3 ^= *v2;
    *v0 += *v3; *v3 = imp_rotl64(*v3, 21); *v3 ^= *v0;
    *v2 += *v1; *v1 = imp_rotl64(*v1, 17); *v1 ^= *v2; *v2 = imp_rotl64(*v2, 32);
}

static uint64_t imp_siphash13(uint64_t k0, uint64_t k1, const uint8_t *in, size_t len)
{
    uint64_t v0 = UINT64_C(0x736f6d6570736575) ^ k0;
    uint64_t v1 = UINT64_C(0x646f72616e646f6d) ^ k1;
    uint64_t v2 = UINT64_C(0x6c7967656e657261) ^ k0;
    uint64_t v3 = UINT64_C(0x7465646279746573) ^ k1;
    uint64_t b = ((uint64_t)(len & 0xffU)) << 56;
    size_t full = len / 8;
    for (size_t i = 0; i < full; i++) {
        const uint8_t *p = in + i * 8;
        uint64_t m = ((uint64_t)p[0]) | ((uint64_t)p[1] << 8) | ((uint64_t)p[2] << 16) | ((uint64_t)p[3] << 24)
                   | ((uint64_t)p[4] << 32) | ((uint64_t)p[5] << 40) | ((uint64_t)p[6] << 48) | ((uint64_t)p[7] << 56);
        v3 ^= m;
        imp_sipround(&v0, &v1, &v2, &v3);
        v0 ^= m;
    }
    const uint8_t *rem = in + full * 8;
    size_t left = len & 7U;
    for (size_t i = 0; i < left; i++) b |= ((uint64_t)rem[i]) << (8U * i);
    v3 ^= b;
    imp_sipround(&v0, &v1, &v2, &v3);
    v0 ^= b;
    v2 ^= 0xffU;
    imp_sipround(&v0, &v1, &v2, &v3);
    imp_sipround(&v0, &v1, &v2, &v3);
    imp_sipround(&v0, &v1, &v2, &v3);
    return v0 ^ v1 ^ v2 ^ v3;
}

static rt_val imp_source_hash(rt_val *a, int64_t n)
{
    if (n != 2) rt_fail_fmt("TypeError", "source_hash() takes exactly 2 arguments (%lld given)", (long long)n);
    int64_t key = 0;
    if (rt_big_to_i64(a[0], &key)) {
    } else if (rt_val_is_big(a[0])) {
        rt_fail("OverflowError", "Python int too large to convert to C long");
    } else {
        rt_fail_fmt("TypeError", "'%s' object cannot be interpreted as an integer", tag_name(a[0]));
    }
    if (!RT_BYTESLIKE_P(a[1])) rt_fail_fmt("TypeError", "a bytes-like object is required, not '%s'", tag_name(a[1]));
    rt_bytes *b = rt_val_bytes_ptr(a[1]);
    const uint8_t *data = b->p;
    size_t len = (size_t)b->len;
    if (rt_val_is_memview(a[1]) && b->stride != 1 && len > 0) {
        uint8_t *flat = rt_alloc(len);
        for (size_t i = 0; i < len; i++) flat[i] = b->p[i * (size_t)b->stride];
        data = flat;
    }
    uint64_t h = imp_siphash13((uint64_t)key, 0, data, len);
    uint8_t out[8];
    for (int i = 0; i < 8; i++) out[i] = (uint8_t)(h >> (8 * i));
    return rt_bytes_from(out, 8);
}

static rt_val imp_create_builtin(rt_val *a, int64_t n)
{
    if (n != 1) rt_fail_fmt("TypeError", "create_builtin() takes exactly one argument (%lld given)", (long long)n);
    rt_val nm = rt_val_getattr_default(a[0], rt_name_c("name"), rt_val_none());
    if (!rt_val_is_str(nm)) rt_fail("AttributeError", "spec object has no string attribute 'name'");
    size_t len = (size_t)rt_val_str_ptr(nm)->len;
    char *cstr = rt_alloc(len + 1);
    if (len) memcpy(cstr, rt_val_str_ptr(nm)->p, len);
    cstr[len] = '\0';
    if (rt_native_module_exists(cstr)) return rt_native_module(cstr);
    return rt_val_none();
}

static rt_val imp_init_builtin(rt_val *a, int64_t n)
{
    if (n != 1) rt_fail_fmt("TypeError", "init_builtin() takes exactly one argument (%lld given)", (long long)n);
    if (!rt_val_is_str(a[0])) rt_fail_fmt("TypeError", "init_builtin() argument must be str, not %s", tag_name(a[0]));
    size_t len = (size_t)rt_val_str_ptr(a[0])->len;
    char *cstr = rt_alloc(len + 1);
    if (len) memcpy(cstr, rt_val_str_ptr(a[0])->p, len);
    cstr[len] = '\0';
    if (rt_native_module_exists(cstr)) return rt_native_module(cstr);
    return rt_val_none();
}

static rt_val imp_exec_builtin(rt_val *a, int64_t n)
{
    (void)a;
    if (n != 1) rt_fail_fmt("TypeError", "exec_builtin() takes exactly one argument (%lld given)", (long long)n);
    return rt_val_int(0);
}

static rt_val imp_create_dynamic(rt_val *a, int64_t n)
{
    (void)a;
    if (n < 1 || n > 2) rt_fail_fmt("TypeError", "create_dynamic() takes 1 or 2 arguments (%lld given)", (long long)n);
    rt_fail("ImportError", "dynamic extension loading is not supported in ahead-of-time compiled canopy");
}

static rt_val imp_exec_dynamic(rt_val *a, int64_t n)
{
    (void)a;
    if (n != 1) rt_fail_fmt("TypeError", "exec_dynamic() takes exactly one argument (%lld given)", (long long)n);
    return rt_val_int(0);
}

static rt_val imp_noop(rt_val *a, int64_t n)
{
    (void)a;
    (void)n;
    return rt_val_none();
}

SYS_FUNC(impf_acquire_lock, imp_acquire_lock, "acquire_lock");
SYS_FUNC(impf_release_lock, imp_release_lock, "release_lock");
SYS_FUNC(impf_lock_held, imp_lock_held, "lock_held");
SYS_FUNC(impf_is_builtin, imp_is_builtin, "is_builtin");
SYS_FUNC(impf_is_frozen, imp_is_frozen, "is_frozen");
SYS_FUNC(impf_is_frozen_package, imp_is_frozen_package, "is_frozen_package");
SYS_FUNC(impf_get_frozen_object, imp_get_frozen_object, "get_frozen_object");
SYS_FUNC(impf_find_frozen, imp_find_frozen, "find_frozen");
SYS_FUNC(impf_init_frozen, imp_init_frozen, "init_frozen");
SYS_FUNC(impf_frozen_module_names, imp_frozen_module_names, "_frozen_module_names");
SYS_FUNC(impf_extension_suffixes, imp_extension_suffixes, "extension_suffixes");
SYS_FUNC(impf_source_hash, imp_source_hash, "source_hash");
SYS_FUNC(impf_create_builtin, imp_create_builtin, "create_builtin");
SYS_FUNC(impf_init_builtin, imp_init_builtin, "init_builtin");
SYS_FUNC(impf_exec_builtin, imp_exec_builtin, "exec_builtin");
SYS_FUNC(impf_create_dynamic, imp_create_dynamic, "create_dynamic");
SYS_FUNC(impf_exec_dynamic, imp_exec_dynamic, "exec_dynamic");
SYS_FUNC(impf_fix_co_filename, imp_noop, "_fix_co_filename");
SYS_FUNC(impf_set_lazy_attributes, imp_noop, "_set_lazy_attributes");
SYS_FUNC(impf_override_frozen, imp_noop, "_override_frozen_modules_for_tests");
SYS_FUNC(impf_override_multi_interp, imp_noop, "_override_multi_interp_extensions_check");

static void nm_build_imp(rt_obj *m)
{
    nm_set(m, "acquire_lock", sys_func_val(&impf_acquire_lock));
    nm_set(m, "release_lock", sys_func_val(&impf_release_lock));
    nm_set(m, "lock_held", sys_func_val(&impf_lock_held));
    nm_set(m, "is_builtin", sys_func_val(&impf_is_builtin));
    nm_set(m, "is_frozen", sys_func_val(&impf_is_frozen));
    nm_set(m, "is_frozen_package", sys_func_val(&impf_is_frozen_package));
    nm_set(m, "get_frozen_object", sys_func_val(&impf_get_frozen_object));
    nm_set(m, "find_frozen", sys_func_val(&impf_find_frozen));
    nm_set(m, "init_frozen", sys_func_val(&impf_init_frozen));
    nm_set(m, "_frozen_module_names", sys_func_val(&impf_frozen_module_names));
    nm_set(m, "extension_suffixes", sys_func_val(&impf_extension_suffixes));
    nm_set(m, "source_hash", sys_func_val(&impf_source_hash));
    nm_set(m, "create_builtin", sys_func_val(&impf_create_builtin));
    nm_set(m, "init_builtin", sys_func_val(&impf_init_builtin));
    nm_set(m, "exec_builtin", sys_func_val(&impf_exec_builtin));
    nm_set(m, "create_dynamic", sys_func_val(&impf_create_dynamic));
    nm_set(m, "exec_dynamic", sys_func_val(&impf_exec_dynamic));
    nm_set(m, "check_hash_based_pycs", sys_cstr("default"));
    nm_set(m, "pyc_magic_number_token", rt_val_int(168627794));
    nm_set(m, "_fix_co_filename", sys_func_val(&impf_fix_co_filename));
    nm_set(m, "_set_lazy_attributes", sys_func_val(&impf_set_lazy_attributes));
    nm_set(m, "_override_frozen_modules_for_tests", sys_func_val(&impf_override_frozen));
    nm_set(m, "_override_multi_interp_extensions_check", sys_func_val(&impf_override_multi_interp));
}

void rt_reg_mod__imp(void) { rt_native_register("_imp", nm_build_imp); }
