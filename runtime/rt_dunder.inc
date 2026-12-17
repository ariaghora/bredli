/* canopy runtime, part 4b: the dunder attribute names that CPython 3.15 has on a builtin value (dir(x) of int, bool, float, str, list,
 * tuple, dict, None and dict views). Only their presence is known here (hasattr is exact); reading one through getattr is the defensive
 * abort of builtin_attr, and the checker rejects every constant dunder name. Included by rt.c before rt_meth.inc. */

static const char *const dunder_object[] = {
    "__class__", "__delattr__", "__dir__", "__doc__", "__eq__", "__format__", "__ge__", "__getattribute__", "__getstate__", "__gt__",
    "__hash__", "__init__", "__init_subclass__", "__le__", "__lt__", "__ne__", "__new__", "__reduce__", "__reduce_ex__", "__repr__",
    "__setattr__", "__sizeof__", "__str__", "__subclasshook__", NULL };
static const char *const dunder_int[] = {
    "__abs__", "__add__", "__and__", "__bool__", "__ceil__", "__divmod__", "__float__", "__floor__", "__floordiv__", "__getnewargs__",
    "__index__", "__int__", "__invert__", "__lshift__", "__mod__", "__mul__", "__neg__", "__or__", "__pos__", "__pow__", "__radd__",
    "__rand__", "__rdivmod__", "__rfloordiv__", "__rlshift__", "__rmod__", "__rmul__", "__ror__", "__round__", "__rpow__", "__rrshift__",
    "__rshift__", "__rsub__", "__rtruediv__", "__rxor__", "__sub__", "__truediv__", "__trunc__", "__xor__", NULL };
static const char *const dunder_float[] = {
    "__abs__", "__add__", "__bool__", "__ceil__", "__divmod__", "__float__", "__floor__", "__floordiv__", "__getformat__", "__getnewargs__",
    "__int__", "__mod__", "__mul__", "__neg__", "__pos__", "__pow__", "__radd__", "__rdivmod__", "__rfloordiv__", "__rmod__", "__rmul__",
    "__round__", "__rpow__", "__rsub__", "__rtruediv__", "__sub__", "__truediv__", "__trunc__", NULL };
static const char *const dunder_str[] = {
    "__add__", "__contains__", "__getitem__", "__getnewargs__", "__iter__", "__len__", "__mod__", "__mul__", "__rmod__", "__rmul__", NULL };
static const char *const dunder_list[] = {
    "__add__", "__class_getitem__", "__contains__", "__delitem__", "__getitem__", "__iadd__", "__imul__", "__iter__", "__len__", "__mul__",
    "__reversed__", "__rmul__", "__setitem__", NULL };
static const char *const dunder_tuple[] = {
    "__add__", "__class_getitem__", "__contains__", "__getitem__", "__getnewargs__", "__iter__", "__len__", "__mul__", "__rmul__", NULL };
static const char *const dunder_dict[] = {
    "__class_getitem__", "__contains__", "__delitem__", "__getitem__", "__ior__", "__iter__", "__len__", "__or__", "__reversed__", "__ror__",
    "__setitem__", NULL };
static const char *const dunder_none[] = { "__bool__", NULL };
static const char *const dunder_set_view[] = {                                /* dict_keys, dict_items */
    "__and__", "__contains__", "__iter__", "__len__", "__or__", "__rand__", "__reversed__", "__ror__", "__rsub__", "__rxor__", "__sub__", "__xor__", NULL };
static const char *const dunder_values_view[] = { "__iter__", "__len__", "__reversed__", NULL };

static bool builtin_dunder(rt_val v, const char *name)
{
    if (name_in(name, dunder_object)) return true;
    switch (v.tag) {
    case RT_T_INT: case RT_T_BOOL: return name_in(name, dunder_int);
    case RT_T_FLOAT: return name_in(name, dunder_float);
    case RT_T_STR: return name_in(name, dunder_str);
    case RT_T_LIST: return name_in(name, dunder_list);
    case RT_T_TUPLE: return name_in(name, dunder_tuple);
    case RT_T_DICT: return name_in(name, dunder_dict);
    case RT_T_NONE: return name_in(name, dunder_none);
    case RT_T_VIEW: return name_in(name, v.v.w->kind == RT_VIEW_VALUES ? dunder_values_view : dunder_set_view);
    default: return false;
    }
}
