/* canopy runtime: native core `_warnings` (CPython 3.15.3 Python/_warnings.c).
 * Included by rt_core_warnings.c (and rt.c amalgamation). Decoupled via rt_reg_mod__warnings() so
 * programs that never import _warnings or warnings link zero bytes of this translation unit.
 * Plain ISO C11 only: zero compiler extensions, warning-free under -std=c11 -pedantic-errors -Wall -Wextra -Werror. */

/* ---------- lightweight ContextVar for _warnings._warnings_context ---------- */

typedef struct rt_wrn_ctxvar {
    rt_obj hdr;
    rt_val name;
    rt_val value;
    int has_value;
} rt_wrn_ctxvar;

typedef struct rt_wrn_ctxtoken {
    rt_obj hdr;
    rt_wrn_ctxvar *var;
    rt_val old_value;
    int had_value;
    int used;
} rt_wrn_ctxtoken;

static rt_class wrn_ctxvar_class;
static rt_class wrn_ctxtoken_class;
static int wrn_classes_ready;

static rt_val wrn_mod_val;
static rt_val wrn_ctxvar_val;
static rt_dict *wrn_default_registry;
static int wrn_roots_ready;
static int64_t wrn_lock_depth;
static int64_t wrn_filters_version;

static void wrn_ensure_roots(void)
{
    if (wrn_roots_ready) return;
    wrn_roots_ready = 1;
    wrn_mod_val = rt_val_none();
    wrn_ctxvar_val = rt_val_none();
    wrn_default_registry = rt_dict_new();
    rt_gc_add_root(&wrn_mod_val, sizeof wrn_mod_val);
    rt_gc_add_root(&wrn_ctxvar_val, sizeof wrn_ctxvar_val);
    rt_gc_add_root(&wrn_default_registry, sizeof wrn_default_registry);
}

static void wrn_dict_clear(rt_dict *d)
{
    rt_dict *fresh = rt_dict_new();
    *d = *fresh;
}

static rt_val wrn_cv_get(rt_val *a, int64_t n)
{
    if (n < 1 || n > 2 || !rt_val_is_obj(a[0]) || rt_val_obj_ptr(a[0])->cls != &wrn_ctxvar_class) {
        rt_fail("TypeError", "ContextVar.get() invalid arguments");
    }
    rt_wrn_ctxvar *cv = (rt_wrn_ctxvar *)rt_val_obj_ptr(a[0]);
    if (cv->has_value) return cv->value;
    if (n == 2) return a[1];
    rt_fail("LookupError", "_warnings_context");
}

static rt_val wrn_cv_set(rt_val *a, int64_t n)
{
    if (n != 2 || !rt_val_is_obj(a[0]) || rt_val_obj_ptr(a[0])->cls != &wrn_ctxvar_class) {
        rt_fail("TypeError", "ContextVar.set() takes exactly one argument");
    }
    rt_wrn_ctxvar *cv = (rt_wrn_ctxvar *)rt_val_obj_ptr(a[0]);
    rt_wrn_ctxtoken *tok = (rt_wrn_ctxtoken *)rt_obj_new(&wrn_ctxtoken_class, sizeof(rt_wrn_ctxtoken));
    tok->var = cv;
    tok->old_value = cv->value;
    tok->had_value = cv->has_value;
    tok->used = 0;
    cv->value = a[1];
    cv->has_value = 1;
    return rt_val_obj(&tok->hdr);
}

static rt_val wrn_cv_reset(rt_val *a, int64_t n)
{
    if (n != 2 || !rt_val_is_obj(a[0]) || rt_val_obj_ptr(a[0])->cls != &wrn_ctxvar_class) {
        rt_fail("TypeError", "ContextVar.reset() takes exactly one argument");
    }
    if (!rt_val_is_obj(a[1]) || rt_val_obj_ptr(a[1])->cls != &wrn_ctxtoken_class) {
        rt_fail("TypeError", "expected a Token");
    }
    rt_wrn_ctxvar *cv = (rt_wrn_ctxvar *)rt_val_obj_ptr(a[0]);
    rt_wrn_ctxtoken *tok = (rt_wrn_ctxtoken *)rt_val_obj_ptr(a[1]);
    if (tok->var != cv) rt_fail("ValueError", "Token was created by a different ContextVar");
    if (tok->used) rt_fail("RuntimeError", "Token has already been used once");
    tok->used = 1;
    cv->value = tok->old_value;
    cv->has_value = tok->had_value;
    return rt_val_none();
}

static rt_val wrn_cv_name_get(rt_val *a, int64_t n)
{
    if (n != 1 || !rt_val_is_obj(a[0]) || rt_val_obj_ptr(a[0])->cls != &wrn_ctxvar_class) {
        rt_fail("TypeError", "expected ContextVar");
    }
    return ((rt_wrn_ctxvar *)rt_val_obj_ptr(a[0]))->name;
}

static rt_val wrn_cv_repr(rt_val *a, int64_t n)
{
    (void)a; (void)n;
    return sys_cstr("<ContextVar name='_warnings_context'>");
}

SYS_FUNC(wrnf_cv_get, wrn_cv_get, "ContextVar.get");
SYS_FUNC(wrnf_cv_set, wrn_cv_set, "ContextVar.set");
SYS_FUNC(wrnf_cv_reset, wrn_cv_reset, "ContextVar.reset");
SYS_FUNC(wrnf_cv_name, wrn_cv_name_get, "ContextVar.name");
SYS_FUNC(wrnf_cv_repr, wrn_cv_repr, "ContextVar.__repr__");

static rt_slot wrn_cv_slots[] = {
    IOS("get", wrnf_cv_get),
    IOS("set", wrnf_cv_set),
    IOS("reset", wrnf_cv_reset),
    IOS("__repr__", wrnf_cv_repr),
};

static rt_class wrn_ctxvar_class = {
    .name = "ContextVar",
    .slots = wrn_cv_slots,
    .nslots = (int32_t)(sizeof wrn_cv_slots / sizeof wrn_cv_slots[0]),
    .size = sizeof(rt_wrn_ctxvar),
};

static rt_class wrn_ctxtoken_class = {
    .name = "Token",
    .slots = NULL,
    .nslots = 0,
    .size = sizeof(rt_wrn_ctxtoken),
};

static void wrn_init_classes(void)
{
    if (wrn_classes_ready) return;
    wrn_classes_ready = 1;
    rt_cls_enable();
    rt_class_init(&wrn_ctxvar_class);
    rt_class_init(&wrn_ctxtoken_class);
    io_set_prop(&wrn_ctxvar_class, "name", &wrnf_cv_name);
}

/* ---------- lock and filter-mutation hooks ---------- */

static rt_val wrn_acquire_lock(rt_val *a, int64_t n)
{
    (void)a;
    if (n != 0) rt_fail_fmt("TypeError", "_acquire_lock() takes no arguments (%lld given)", (long long)n);
    wrn_lock_depth++;
    return rt_val_none();
}

static rt_val wrn_release_lock(rt_val *a, int64_t n)
{
    (void)a;
    if (n != 0) rt_fail_fmt("TypeError", "_release_lock() takes no arguments (%lld given)", (long long)n);
    if (wrn_lock_depth <= 0) rt_fail("RuntimeError", "cannot release un-acquired lock");
    wrn_lock_depth--;
    return rt_val_none();
}

static rt_val wrn_filters_mutated(rt_val *a, int64_t n)
{
    (void)a;
    if (n != 0) rt_fail_fmt("TypeError", "_filters_mutated() takes no arguments (%lld given)", (long long)n);
    wrn_filters_version++;
    return rt_val_none();
}

/* ---------- helpers to read warnings module state ---------- */

static bool wrn_get_warnings_mod(rt_val *out)
{
    rt_dict *mods = rt_sys_modules();
    rt_val key = sys_cstr("warnings");
    if (rt_dict_lookup(mods, key, out) && rt_val_is_obj(*out)) {
        return true;
    }
    return false;
}

static rt_val wrn_get_attr_from_mod(rt_val mod, const char *attr, rt_val fallback)
{
    rt_val v;
    if (rt_val_is_obj(mod) && rt_obj_extra_get(rt_val_obj_ptr(mod), rt_name_c(attr), &v)) {
        return v;
    }
    return fallback;
}

static rt_val wrn_active_filters(void)
{
    if (rt_val_is_obj(wrn_ctxvar_val)) {
        rt_wrn_ctxvar *cv = (rt_wrn_ctxvar *)rt_val_obj_ptr(wrn_ctxvar_val);
        if (cv->has_value && rt_val_is_obj(cv->value)) {
            rt_val flt = rt_val_getattr_default(cv->value, rt_name_c("_filters"), rt_val_none());
            if (rt_val_is_list(flt)) return flt;
        }
    }
    rt_val wmod;
    if (wrn_get_warnings_mod(&wmod)) {
        rt_val flt = wrn_get_attr_from_mod(wmod, "filters", rt_val_none());
        if (rt_val_is_list(flt)) return flt;
    }
    return wrn_get_attr_from_mod(wrn_mod_val, "filters", rt_val_none());
}

static rt_val wrn_active_defaultaction(void)
{
    rt_val wmod;
    if (wrn_get_warnings_mod(&wmod)) {
        rt_val da = wrn_get_attr_from_mod(wmod, "defaultaction", rt_val_none());
        if (rt_val_is_str(da)) return da;
    }
    return wrn_get_attr_from_mod(wrn_mod_val, "_defaultaction", sys_cstr("default"));
}

static rt_val wrn_active_onceregistry(void)
{
    rt_val wmod;
    if (wrn_get_warnings_mod(&wmod)) {
        rt_val reg = wrn_get_attr_from_mod(wmod, "onceregistry", rt_val_none());
        if (rt_val_is_dict(reg)) return reg;
    }
    return wrn_get_attr_from_mod(wrn_mod_val, "_onceregistry", rt_val_none());
}

static bool wrn_match_pattern(rt_val pat, rt_val text_val, int exact_if_str)
{
    if (rt_val_is_none(pat)) return true;
    if (rt_val_is_str(pat)) {
        if (!rt_val_is_str(text_val)) return false;
        if (exact_if_str) {
            return rt_str_eq(*rt_val_str_ptr(pat), *rt_val_str_ptr(text_val));
        }
        int64_t plen = rt_val_str_ptr(pat)->len;
        if (rt_val_str_ptr(text_val)->len < plen) return false;
        for (int64_t i = 0; i < plen; i++) {
            unsigned char a = (unsigned char)rt_val_str_ptr(pat)->p[i];
            unsigned char b = (unsigned char)rt_val_str_ptr(text_val)->p[i];
            if (a >= 'A' && a <= 'Z') a = (unsigned char)(a + 32);
            if (b >= 'A' && b <= 'Z') b = (unsigned char)(b + 32);
            if (a != b) return false;
        }
        return true;
    }
    rt_val match_fn = rt_val_getattr_default(pat, rt_name_c("match"), rt_val_none());
    if (!rt_val_is_none(match_fn)) {
        rt_val m = rt_val_call(match_fn, &text_val, 1);
        return !rt_val_is_none(m) && rt_val_truthy(m);
    }
    return false;
}

static bool wrn_is_warning_subclass(rt_val v)
{
    return rt_val_is_class(v) && rt_class_is_subclass(rt_val_class_ptr(v), &rt_exc_Warning);
}

static bool wrn_is_warning_instance(rt_val v)
{
    return rt_val_is_obj(v) && rt_class_is_subclass(rt_val_obj_ptr(v)->cls, &rt_exc_Warning);
}

static void wrn_emit_fallback(rt_val text_v, rt_val cat_v, rt_val filename_v, int64_t lineno)
{
    const char *fname = (rt_val_is_str(filename_v) && rt_val_str_ptr(filename_v)->p) ? rt_val_str_ptr(filename_v)->p : "sys";
    int64_t flen = (rt_val_is_str(filename_v)) ? rt_val_str_ptr(filename_v)->len : 3;
    const char *cname = (rt_val_is_class(cat_v) && rt_val_class_ptr(cat_v)->name) ? rt_val_class_ptr(cat_v)->name : "Warning";
    const char *tptr = (rt_val_is_str(text_v) && rt_val_str_ptr(text_v)->p) ? rt_val_str_ptr(text_v)->p : "";
    int64_t tlen = (rt_val_is_str(text_v)) ? rt_val_str_ptr(text_v)->len : 0;

    size_t mark = g_sb.len;
    sb_put(fname, (size_t)flen);
    char lbuf[32];
    int ll = snprintf(lbuf, sizeof lbuf, ":%lld: ", (long long)lineno);
    sb_put(lbuf, (size_t)ll);
    sb_puts(cname);
    sb_puts(": ");
    sb_put(tptr, (size_t)tlen);
    sb_putc('\n');
    rt_str line = sb_take(mark);

    rt_dict *mods = rt_sys_modules();
    rt_val sys_mod;
    if (rt_dict_lookup(mods, sys_cstr("sys"), &sys_mod) && rt_val_is_obj(sys_mod)) {
        rt_val err_stream = rt_val_getattr_default(sys_mod, rt_name_c("stderr"), rt_val_none());
        if (!rt_val_is_none(err_stream)) {
            rt_val write_fn = rt_val_getattr_default(err_stream, rt_name_c("write"), rt_val_none());
            if (!rt_val_is_none(write_fn)) {
                rt_val arg = rt_val_str(line);
                rt_try t;
                rt_try_push(&t);
                if (RT_SETJMP(t.jb) == 0) {
                    (void)rt_val_call(write_fn, &arg, 1);
                    rt_try_pop(&t);
                    return;
                } else {
                    (void)rt_try_caught(&t);
                    return;
                }
            }
        }
    }
    if (line.p && line.len > 0) {
        (void)fwrite(line.p, 1, (size_t)line.len, stderr);
    }
}

static rt_val wrn_do_warn_explicit(rt_val message, rt_val category, rt_val filename, int64_t lineno,
                                   rt_val module, rt_val registry, rt_val module_globals, rt_val source)
{
    wrn_ensure_roots();

    if (!rt_val_is_str(filename)) {
        filename = rt_val_str(rt_val_to_str(filename));
    }

    if (rt_val_is_none(module)) {
        if (rt_val_is_dict(module_globals)) {
            rt_val gname;
            if (rt_dict_lookup(rt_val_dict_ptr(module_globals), sys_cstr("__name__"), &gname) && rt_val_is_str(gname)) {
                module = gname;
            }
        }
        if (rt_val_is_none(module)) {
            const char *fp = rt_val_str_ptr(filename)->p ? rt_val_str_ptr(filename)->p : "";
            int64_t flen = rt_val_str_ptr(filename)->len;
            if (flen == 0) {
                module = sys_cstr("<unknown>");
            } else if (flen >= 3 && memcmp(fp + flen - 3, ".py", 3) == 0) {
                module = rt_val_str(make_str(fp, flen - 3));
            } else {
                module = filename;
            }
        }
    } else if (!rt_val_is_str(module)) {
        module = rt_val_str(rt_val_to_str(module));
    }

    if (rt_val_is_none(registry) && rt_val_is_dict(module_globals)) {
        rt_val reg_key = sys_cstr("__warningregistry__");
        rt_val existing;
        if (rt_dict_lookup(rt_val_dict_ptr(module_globals), reg_key, &existing) && rt_val_is_dict(existing)) {
            registry = existing;
        } else {
            rt_dict *nd = rt_dict_new();
            registry = rt_val_dict(nd);
            rt_dict_set(rt_val_dict_ptr(module_globals), reg_key, registry);
        }
    }
    if (!rt_val_is_dict(registry)) {
        registry = rt_val_dict(wrn_default_registry);
    }

    rt_val msg_obj;
    rt_val text_v;
    if (wrn_is_warning_instance(message)) {
        msg_obj = message;
        category = rt_val_class(rt_val_obj_ptr(message)->cls);
        text_v = rt_val_str(rt_val_to_str(message));
    } else {
        if (rt_val_is_none(category)) {
            category = rt_val_class(&rt_exc_UserWarning);
        }
        if (!wrn_is_warning_subclass(category)) {
            rt_fail_fmt("TypeError", "category must be a Warning subclass, not '%s'", tag_name(category));
        }
        text_v = rt_val_str(rt_val_to_str(message));
        msg_obj = rt_val_call(category, &message, 1);
    }

    rt_val ver_key = sys_cstr("version");
    rt_val cur_ver;
    if (!rt_dict_lookup(rt_val_dict_ptr(registry), ver_key, &cur_ver) ||
        !rt_val_is_int(cur_ver) || rt_val_i48(cur_ver) != wrn_filters_version) {
        wrn_dict_clear(rt_val_dict_ptr(registry));
        rt_dict_set(rt_val_dict_ptr(registry), ver_key, rt_val_int(wrn_filters_version));
    }

    rt_val key_items[3] = { text_v, category, rt_val_int(lineno) };
    rt_val key = rt_val_tuple(rt_tuple_from(3, key_items));
    rt_val dummy_out;
    if (rt_dict_lookup(rt_val_dict_ptr(registry), key, &dummy_out)) {
        return rt_val_none();
    }

    rt_val action = rt_val_none();
    rt_val flt_list = wrn_active_filters();
    if (rt_val_is_list(flt_list)) {
        rt_list *fl = rt_val_list_ptr(flt_list);
        for (int64_t i = 0; i < fl->len; i++) {
            rt_val item = rt_list_get(fl, i);
            if (!rt_val_is_tuple(item) || rt_val_tuple_ptr(item)->len != 5) continue;
            rt_val f_act = rt_val_tuple_ptr(item)->items[0];
            rt_val f_msg = rt_val_tuple_ptr(item)->items[1];
            rt_val f_cat = rt_val_tuple_ptr(item)->items[2];
            rt_val f_mod = rt_val_tuple_ptr(item)->items[3];
            rt_val f_ln  = rt_val_tuple_ptr(item)->items[4];

            if (rt_val_is_class(f_cat)) {
                if (!rt_class_is_subclass(rt_val_class_ptr(category), rt_val_class_ptr(f_cat))) continue;
            }
            if (rt_val_is_int(f_ln) && rt_val_i48(f_ln) != 0 && rt_val_i48(f_ln) != lineno) continue;
            if (!wrn_match_pattern(f_msg, text_v, 0)) continue;
            if (!wrn_match_pattern(f_mod, module, 1)) continue;
            action = f_act;
            break;
        }
    }
    if (!rt_val_is_str(action)) {
        action = wrn_active_defaultaction();
    }

    const char *act = (rt_val_is_str(action) && rt_val_str_ptr(action)->p) ? rt_val_str_ptr(action)->p : "default";
    int64_t alen = (rt_val_is_str(action)) ? rt_val_str_ptr(action)->len : 7;

    if (alen == 6 && memcmp(act, "ignore", 6) == 0) {
        return rt_val_none();
    }
    if (alen == 5 && memcmp(act, "error", 5) == 0) {
        rt_raise_val(msg_obj);
    }
    if ((alen == 6 && memcmp(act, "always", 6) == 0) || (alen == 3 && memcmp(act, "all", 3) == 0)) {
        /* always show */
    } else if (alen == 4 && memcmp(act, "once", 4) == 0) {
        rt_dict_set(rt_val_dict_ptr(registry), key, rt_val_int(1));
        rt_val oreg = wrn_active_onceregistry();
        if (rt_val_is_dict(oreg)) {
            rt_val oitems[2] = { text_v, category };
            rt_val okey = rt_val_tuple(rt_tuple_from(2, oitems));
            if (rt_dict_lookup(rt_val_dict_ptr(oreg), okey, &dummy_out)) return rt_val_none();
            rt_dict_set(rt_val_dict_ptr(oreg), okey, rt_val_int(1));
        }
    } else if (alen == 6 && memcmp(act, "module", 6) == 0) {
        rt_dict_set(rt_val_dict_ptr(registry), key, rt_val_int(1));
        rt_val aitems[3] = { text_v, category, rt_val_int(0) };
        rt_val akey = rt_val_tuple(rt_tuple_from(3, aitems));
        if (rt_dict_lookup(rt_val_dict_ptr(registry), akey, &dummy_out)) return rt_val_none();
        rt_dict_set(rt_val_dict_ptr(registry), akey, rt_val_int(1));
    } else if (alen == 7 && memcmp(act, "default", 7) == 0) {
        rt_dict_set(rt_val_dict_ptr(registry), key, rt_val_int(1));
    } else {
        rt_fail_fmt("RuntimeError", "Unrecognized action (%.*s) in warnings.filters", (int)alen, act);
    }

    rt_val wmod;
    if (wrn_get_warnings_mod(&wmod)) {
        rt_val wm_cls = wrn_get_attr_from_mod(wmod, "WarningMessage", rt_val_none());
        rt_val show_fn = wrn_get_attr_from_mod(wmod, "_showwarnmsg", rt_val_none());
        if (!rt_val_is_none(wm_cls) && !rt_val_is_none(show_fn)) {
            rt_val wm_args[7] = { msg_obj, category, filename, rt_val_int(lineno), rt_val_none(), rt_val_none(), source };
            rt_val wm = rt_val_call(wm_cls, wm_args, 7);
            (void)rt_val_call(show_fn, &wm, 1);
            return rt_val_none();
        }
    }

    wrn_emit_fallback(text_v, category, filename, lineno);
    return rt_val_none();
}

/* ---------- public warn / warn_explicit ---------- */

static rt_val wrn_warn(rt_val *a, int64_t n)
{
    if (n < 1 || n > 5) rt_fail_fmt("TypeError", "warn() takes 1 to 5 arguments (%lld given)", (long long)n);
    rt_val message = a[0];
    rt_val category = n >= 2 ? a[1] : rt_val_none();
    rt_val stacklevel = n >= 3 ? a[2] : rt_val_int(1);
    rt_val source = n >= 4 ? a[3] : rt_val_none();
    (void)stacklevel;
    if (n >= 5 && !rt_val_is_dummy(a[4])) {
        if (!rt_val_is_tuple(a[4])) {
            rt_fail_fmt("TypeError", "skip_file_prefixes must be a tuple of strs, not %s", tag_name(a[4]));
        }
    }
    if (wrn_is_warning_instance(message)) {
        category = rt_val_class(rt_val_obj_ptr(message)->cls);
    } else if (rt_val_is_none(category)) {
        category = rt_val_class(&rt_exc_UserWarning);
    } else if (!wrn_is_warning_subclass(category)) {
        rt_fail_fmt("TypeError", "category must be a Warning subclass, not '%s'", tag_name(category));
    }
    return wrn_do_warn_explicit(message, category, sys_cstr("<string>"), 1,
                                sys_cstr("__main__"), rt_val_none(), rt_val_none(), source);
}

static rt_val wrn_warn_explicit(rt_val *a, int64_t n)
{
    if (n < 4 || n > 8) {
        rt_fail_fmt("TypeError", "warn_explicit() takes 4 to 8 arguments (%lld given)", (long long)n);
    }
    rt_val message = a[0];
    rt_val category = a[1];
    rt_val filename = a[2];
    int64_t lineno = tm_int_arg(a[3]);
    rt_val module = n >= 5 ? a[4] : rt_val_none();
    rt_val registry = n >= 6 ? a[5] : rt_val_none();
    rt_val module_globals = n >= 7 ? a[6] : rt_val_none();
    rt_val source = n >= 8 ? a[7] : rt_val_none();
    return wrn_do_warn_explicit(message, category, filename, lineno, module, registry, module_globals, source);
}

static const char *const wrn_warn_pnames[] = { "message", "category", "stacklevel", "source", "skip_file_prefixes" };
static rt_val wrn_warn_defaults[] = {
    RT_VAL_NONE_INIT,
    RT_VAL_INT_INIT(1),
    RT_VAL_NONE_INIT,
};
static const uint8_t wrn_warn_kwdef[] = { 1 };
static const rt_sig wrn_warn_sig = { .nposonly = 0, .nkwonly = 1, .kwhasdef = wrn_warn_kwdef };
static rt_func wrnf_warn = {
    .fn = wrn_warn, .name = "warn", .nparams = 4, .ndefaults = 3,
    .defaults = wrn_warn_defaults, .pnames = wrn_warn_pnames, .sig = &wrn_warn_sig,
};

static const char *const wrn_we_pnames[] = { "message", "category", "filename", "lineno", "module", "registry", "module_globals", "source" };
static rt_val wrn_we_defaults[] = {
    RT_VAL_NONE_INIT,
    RT_VAL_NONE_INIT,
    RT_VAL_NONE_INIT,
    RT_VAL_NONE_INIT,
};
static const rt_sig wrn_we_sig = { .nposonly = 0, .nkwonly = 0 };
static rt_func wrnf_warn_explicit = {
    .fn = wrn_warn_explicit, .name = "warn_explicit", .nparams = 8, .ndefaults = 4,
    .defaults = wrn_we_defaults, .pnames = wrn_we_pnames, .sig = &wrn_we_sig,
};

SYS_FUNC(wrnf_acquire_lock, wrn_acquire_lock, "_acquire_lock");
SYS_FUNC(wrnf_release_lock, wrn_release_lock, "_release_lock");
SYS_FUNC(wrnf_filters_mutated, wrn_filters_mutated, "_filters_mutated");
SYS_FUNC(wrnf_filters_mutated_lh, wrn_filters_mutated, "_filters_mutated_lock_held");

static rt_val wrn_make_filter(const char *action, rt_class *cat, const char *mod)
{
    rt_val items[5];
    items[0] = sys_cstr(action);
    items[1] = rt_val_none();
    items[2] = rt_val_class(cat);
    items[3] = mod ? sys_cstr(mod) : rt_val_none();
    items[4] = rt_val_int(0);
    return rt_val_tuple(rt_tuple_from(5, items));
}

static void nm_build__warnings(rt_obj *m)
{
    wrn_ensure_roots();
    wrn_init_classes();
    wrn_mod_val = rt_val_obj(m);

    rt_list *filters = rt_list_new();
    rt_list_append(filters, wrn_make_filter("default", &rt_exc_DeprecationWarning, "__main__"));
    rt_list_append(filters, wrn_make_filter("ignore",  &rt_exc_DeprecationWarning, NULL));
    rt_list_append(filters, wrn_make_filter("ignore",  &rt_exc_PendingDeprecationWarning, NULL));
    rt_list_append(filters, wrn_make_filter("ignore",  &rt_exc_ImportWarning, NULL));
    rt_list_append(filters, wrn_make_filter("ignore",  &rt_exc_ResourceWarning, NULL));

    rt_wrn_ctxvar *cv = (rt_wrn_ctxvar *)rt_obj_new(&wrn_ctxvar_class, sizeof(rt_wrn_ctxvar));
    cv->name = sys_cstr("_warnings_context");
    cv->value = rt_val_none();
    cv->has_value = 0;
    wrn_ctxvar_val = rt_val_obj(&cv->hdr);

    nm_set(m, "warn", sys_func_val(&wrnf_warn));
    nm_set(m, "warn_explicit", sys_func_val(&wrnf_warn_explicit));
    nm_set(m, "filters", rt_val_list(filters));
    nm_set(m, "_defaultaction", sys_cstr("default"));
    nm_set(m, "_onceregistry", rt_val_dict(rt_dict_new()));
    nm_set(m, "_acquire_lock", sys_func_val(&wrnf_acquire_lock));
    nm_set(m, "_release_lock", sys_func_val(&wrnf_release_lock));
    nm_set(m, "_filters_mutated", sys_func_val(&wrnf_filters_mutated));
    nm_set(m, "_filters_mutated_lock_held", sys_func_val(&wrnf_filters_mutated_lh));
    nm_set(m, "_warnings_context", wrn_ctxvar_val);
}

void rt_reg_mod__warnings(void) { rt_native_register("_warnings", nm_build__warnings); }
