/* canopy runtime: the registry of native cores, the modules that are C in CPython (docs/DESIGN.md, "Native cores").  Included by rt.c
 * after rt_math.inc; the rt_core_*.inc files that follow define the nm_build_* functions listed in native_mods.
 *
 * A native module is an instance of the class `module` whose attributes live in the instance table (the same table `m.x = v` writes), so
 * getattr / setattr / hasattr work on it like on any object.  The compiler turns `import m` of a native core into rt_native_module("m")
 * and `m.name` into rt_native_attr("m", "name"); `from m import a` is `a = m.a`. */

void nm_set(rt_obj *m, const char *attr, rt_val v) { ntab_put((ntab **)&m->extra, rt_name_c(attr), v); }

static rt_val nm_repr(rt_val *a, int64_t n)
{
    (void)n;
    rt_val nm;
    if (a[0].tag == RT_T_OBJ && rt_obj_extra_get(a[0].v.o, rt_name_c("__name__"), &nm) && nm.tag == RT_T_STR) {
        rt_str s = rt_str_concat(RT_STR("<module '"), *nm.v.s);
        return rt_val_str(rt_str_concat(s, RT_STR("'>")));
    }
    return rt_val_str(RT_STR("<module '?'>"));
}
static rt_func nm_f_repr = { .fn = nm_repr, .name = "module.__repr__", .nparams = -1 };
static rt_slot nm_slots[] = { { "__repr__", { RT_T_FUNC, { .fn = &nm_f_repr } }, 1, 0, NULL } };

static rt_val nm_construct(rt_val *a, int64_t n)
{
    if (n < 1 || n > 2) rt_fail_fmt("TypeError", "module() takes 1 or 2 arguments (%lld given)", (long long)n);
    if (a[0].tag != RT_T_STR) rt_fail_fmt("TypeError", "module() argument 'name' must be str, not %s", tag_name(a[0]));
    rt_val m = rt_mod_new(*a[0].v.s);
    if (n == 2) nm_set(m.v.o, "__doc__", a[1]);
    return m;
}

rt_class rt_native_module_class = { .name = "module", .slots = nm_slots, .nslots = 1, .construct = nm_construct, .ready = RT_CLS_BUILTIN };

static rt_dict *sys_modules_dict;

rt_dict *rt_sys_modules(void)
{
    if (!sys_modules_dict) {
        sys_modules_dict = rt_dict_new();
        rt_gc_add_root(&sys_modules_dict, sizeof sys_modules_dict);
    }
    return sys_modules_dict;
}

rt_val rt_mod_new(rt_str name)
{
    rt_obj *m = rt_obj_new(&rt_native_module_class, sizeof(rt_obj));
    nm_set(m, "__name__", rt_val_str(name));
    nm_set(m, "__doc__", rt_val_none());
    return rt_val_obj(m);
}

rt_val rt_mod_register(rt_str name)
{
    rt_dict *mods = rt_sys_modules();
    rt_val key = rt_val_str(name), existing;
    if (rt_dict_lookup(mods, key, &existing)) return existing;
    rt_val m = rt_mod_new(name);
    rt_dict_set(mods, key, m);
    return m;
}

typedef struct { const char *name; void (*build)(rt_obj *m); rt_val mod; int built; } native_mod;
#define RT_NATIVE_MOD_MAX 32
static native_mod native_mods[RT_NATIVE_MOD_MAX];
static size_t native_mod_count;
static bool native_mods_rooted;

void rt_native_register(const char *name, void (*build)(rt_obj *m))
{
    if (!native_mods_rooted) {
        native_mods_rooted = true;
        rt_gc_add_root(native_mods, sizeof native_mods);
    }
    for (size_t i = 0; i < native_mod_count; i++) {
        if (strcmp(native_mods[i].name, name) == 0) return;
    }
    if (native_mod_count < RT_NATIVE_MOD_MAX) {
        native_mods[native_mod_count].name = name;
        native_mods[native_mod_count].build = build;
        native_mods[native_mod_count].mod = rt_val_none();
        native_mods[native_mod_count].built = 0;
        native_mod_count++;
    }
}

rt_bool rt_native_module_exists(const char *name)
{
    for (size_t i = 0; i < native_mod_count; i++) if (strcmp(native_mods[i].name, name) == 0) return true;
    return false;
}

rt_val rt_native_module(const char *name)
{
    for (size_t i = 0; i < native_mod_count; i++) {
        native_mod *nm = &native_mods[i];
        if (strcmp(nm->name, name) != 0) continue;
        if (!nm->built) {
            rt_obj *m = rt_obj_new(&rt_native_module_class, sizeof(rt_obj));
            nm->mod = rt_val_obj(m);
            nm->built = 1;
            rt_val nms = rt_val_str((rt_str){ name, (int64_t)strlen(name) });
            nm_set(m, "__name__", nms);
            rt_dict_set(rt_sys_modules(), nms, nm->mod);
            nm->build(m);
        }
        return nm->mod;
    }
    rt_fail_fmt("ModuleNotFoundError", "No module named '%s'", name);
}

rt_val rt_native_import_name(const char *module, const char *attr)
{
    rt_val mod = rt_native_module(module);
    rt_val out;
    if (!rt_obj_extra_get(mod.v.o, rt_name_c(attr), &out)) rt_fail_fmt("ImportError", "cannot import name '%s' from '%s' (unknown location)", attr, module);
    return out;
}

rt_val rt_native_attr(const char *module, const char *attr)
{
    rt_val mod = rt_native_module(module);
    rt_val out;
    if (!rt_obj_extra_get(mod.v.o, rt_name_c(attr), &out)) rt_fail_fmt("AttributeError", "module '%s' has no attribute '%s'", module, attr);
    return out;
}
