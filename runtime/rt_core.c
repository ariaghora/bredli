/* canopy runtime: native module registry and shared native-core helpers. */
#include "rt_internal.h"

rt_class itl_ns_class = { .name = "SimpleNamespace", .size = sizeof(rt_obj) };

rt_val sys_cstr(const char *s) { return rt_val_str(make_str(s, (int64_t)strlen(s))); }

rt_val sys_func_val(rt_func *f)
{
    rt_val v;
    v.tag = RT_T_FUNC;
    v.v.fn = f;
    return v;
}

void io_set_prop(rt_class *cls, const char *name, rt_func *getter)
{
    rt_val p = rt_property_new(sys_func_val(getter), rt_val_none(), rt_val_none(), rt_val_none());
    ntab_put((ntab **)&cls->extra, rt_name_c(name), p);
    rt_mro_cache_invalidate();
}

int64_t tm_int_arg(rt_val v)
{
    if (v.tag == RT_T_OBJ && rt_cls_ops) rt_cls_ops->pl_unwrap_tag(&v, RT_T_INT);
    if (v.tag == RT_T_INT || v.tag == RT_T_BOOL) return v.v.i;
    if (v.tag == RT_T_BIG) rt_fail("OverflowError", "Python int too large to convert to C long");
    rt_fail_fmt("TypeError", "'%s' object cannot be interpreted as an integer", tag_name(v));
}

_Noreturn void pfs_error(int e, rt_val filename, rt_val filename2)
{
    rt_val args[5];
    int64_t n = 2;
    args[0] = rt_val_int(e);
    args[1] = rt_val_str(make_str(strerror(e), strlen(strerror(e))));
    if (filename.tag != RT_T_NONE) {
        args[2] = filename;
        n = 3;
        if (filename2.tag != RT_T_NONE) {
            args[3] = rt_val_none();
            args[4] = filename2;
            n = 5;
        }
    }
    rt_raise_val(oserror_new(&rt_exc_OSError, args, n));
}

#include "rt_core.inc"
