/* canopy runtime: dynamic classes, metaclasses, and builtin-subclass payloads (decoupled via rt_cls_ops). */
#include "rt_internal.h"

static rt_val cls_type_call_kw(rt_val *a, int64_t n, const char *const *kn, rt_val *kv, int64_t nkw);

#include "rt_payload.inc"
#include "rt_cls.inc"

static const rt_cls_ops_t cls_ops_table = {
    .pl_base_kind = pl_base_kind,
    .pl_obj_hash = pl_obj_hash,
    .pl_iter = pl_iter,
    .pl_obj_py_hash = pl_obj_py_hash,
    .pl_obj_kind = pl_obj_kind,
    .pl_self = pl_self,
    .pl_unwrap_tag = pl_unwrap_tag,
    .pl_obj_is_kind = pl_obj_is_kind,
    .pl_slice_payload = pl_slice_payload,
    .pl_member = pl_member,
    .pl_takes_args = pl_takes_args,
    .check_hook = cls_check_hook,
    .construct_hook = cls_construct_hook,
    .native_kw = cls_native_kw,
    .builtin_attr = cls_builtin_attr,
    .meta_attr = cls_meta_attr,
    .super_fallback = cls_super_fallback,
    .super_attr_fallback = cls_super_attr_fallback,
    .slots_deny = cls_slots_deny,
    .is_desc = cls_is_desc,
    .dict_view = cls_dict_view,
    .alloc = cls_alloc,
};

void rt_cls_enable(void)
{
    cls_live = 1;
    rt_cls_ops = &cls_ops_table;
    rt_mro_cache_invalidate();
}
