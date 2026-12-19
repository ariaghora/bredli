/* canopy runtime: native core `_opcode` (C in CPython: Modules/_opcode.c).
 * Included by rt_core_opcode.c (and rt.c amalgamation). Decoupled via rt_reg_mod__opcode() so
 * programs that never import _opcode / opcode link zero bytes of this unit.
 * Plain ISO C11 only. */

static int64_t op_as_int(rt_val v)
{
    if (rt_val_is_int(v) || rt_val_is_bool(v)) return rt_val_i48(v);
    if (rt_val_is_obj(v)) {
        rt_val out;
        if (obj_dunder(v, "__index__", NULL, 0, &out) && (rt_val_is_int(out) || rt_val_is_bool(out))) {
            return rt_val_i48(out);
        }
    }
    rt_fail_fmt("TypeError", "'%s' object cannot be interpreted as an integer", tag_name(v));
}

static rt_val op_check_flag(rt_val *a, int64_t n, const char *fname, uint8_t mask)
{
    if (n != 1) rt_fail_fmt("TypeError", "%s() takes exactly one argument (%lld given)", fname, (long long)n);
    int64_t op = op_as_int(a[0]);
    if (op < 0 || op >= RT_OP_TABLE_LEN) return rt_val_bool(false);
    return rt_val_bool((op_flags[op] & mask) != 0);
}

static rt_val op_is_valid(rt_val *a, int64_t n) { return op_check_flag(a, n, "is_valid", 1U); }
static rt_val op_has_arg(rt_val *a, int64_t n) { return op_check_flag(a, n, "has_arg", 2U); }
static rt_val op_has_const(rt_val *a, int64_t n) { return op_check_flag(a, n, "has_const", 4U); }
static rt_val op_has_name(rt_val *a, int64_t n) { return op_check_flag(a, n, "has_name", 8U); }
static rt_val op_has_jump(rt_val *a, int64_t n) { return op_check_flag(a, n, "has_jump", 16U); }
static rt_val op_has_free(rt_val *a, int64_t n) { return op_check_flag(a, n, "has_free", 32U); }
static rt_val op_has_local(rt_val *a, int64_t n) { return op_check_flag(a, n, "has_local", 64U); }
static rt_val op_has_exc(rt_val *a, int64_t n) { return op_check_flag(a, n, "has_exc", 128U); }

static rt_val op_stack_effect(rt_val *a, int64_t n)
{
    /* rt_sig: opcode, oparg=None, *, jump=None */
    (void)n;
    int64_t op = op_as_int(a[0]);
    int64_t arg = 0;
    if (!rt_val_is_none(a[1])) {
        arg = op_as_int(a[1]);
        if (arg < 0 || arg > INT32_MAX) rt_fail("ValueError", "invalid opcode or oparg");
    }
    if (!rt_val_is_dummy(a[2]) && !rt_val_is_none(a[2]) && !rt_val_is_bool(a[2])) {
        rt_fail("ValueError", "stack_effect: jump must be False, True or None");
    }
    if (op < 0 || op >= RT_OP_TABLE_LEN) rt_fail("ValueError", "invalid opcode or oparg");
    uint8_t k = op_se_kind[op];
    int64_t b = (int64_t)op_se_base[op];
    switch (k) {
        case 1: return rt_val_int(b);
        case 2: return rt_val_int(b - arg);
        case 3: return rt_val_int(b - 2 * arg);
        case 4: return rt_val_int(b + arg);
        case 5: return rt_val_int(b + (arg & 1));
        case 6: return rt_val_int(b - (arg & 1));
        case 7: return rt_val_int((arg & 0xFF) + (arg >> 8));
        default: rt_fail("ValueError", "invalid opcode or oparg");
    }
}

static rt_val op_get_specialization_stats(rt_val *a, int64_t n)
{
    (void)a;
    if (n != 0) rt_fail_fmt("TypeError", "get_specialization_stats() takes no arguments (%lld given)", (long long)n);
    return rt_val_none();
}

static rt_val op_get_executor(rt_val *a, int64_t n)
{
    (void)a;
    if (n != 2) rt_fail_fmt("TypeError", "get_executor() takes exactly 2 arguments (%lld given)", (long long)n);
    rt_fail("RuntimeError", "Executors are not available in this build");
}

static rt_val op_get_nb_ops(rt_val *a, int64_t n)
{
    (void)a;
    if (n != 0) rt_fail_fmt("TypeError", "get_nb_ops() takes no arguments (%lld given)", (long long)n);
    static const struct { const char *name; const char *sym; } nb_ops[] = {
        {"NB_ADD", "+"}, {"NB_AND", "&"}, {"NB_FLOOR_DIVIDE", "//"}, {"NB_LSHIFT", "<<"},
        {"NB_MATRIX_MULTIPLY", "@"}, {"NB_MULTIPLY", "*"}, {"NB_REMAINDER", "%"}, {"NB_OR", "|"},
        {"NB_POWER", "**"}, {"NB_RSHIFT", ">>"}, {"NB_SUBTRACT", "-"}, {"NB_TRUE_DIVIDE", "/"},
        {"NB_XOR", "^"}, {"NB_INPLACE_ADD", "+="}, {"NB_INPLACE_AND", "&="}, {"NB_INPLACE_FLOOR_DIVIDE", "//="},
        {"NB_INPLACE_LSHIFT", "<<="}, {"NB_INPLACE_MATRIX_MULTIPLY", "@="}, {"NB_INPLACE_MULTIPLY", "*="},
        {"NB_INPLACE_REMAINDER", "%="}, {"NB_INPLACE_OR", "|="}, {"NB_INPLACE_POWER", "**="},
        {"NB_INPLACE_RSHIFT", ">>="}, {"NB_INPLACE_SUBTRACT", "-="}, {"NB_INPLACE_TRUE_DIVIDE", "/="},
        {"NB_INPLACE_XOR", "^="}, {"NB_SUBSCR", "[]"},
    };
    rt_list *lst = rt_list_new();
    for (size_t i = 0; i < sizeof nb_ops / sizeof nb_ops[0]; i++) {
        rt_tuple *t = rt_tuple_new(2);
        t->items[0] = sys_cstr(nb_ops[i].name);
        t->items[1] = sys_cstr(nb_ops[i].sym);
        rt_list_append(lst, rt_val_tuple(t));
    }
    return rt_val_list(lst);
}

static rt_val op_str_list(const char *const *items, size_t count)
{
    rt_list *lst = rt_list_new();
    for (size_t i = 0; i < count; i++) rt_list_append(lst, sys_cstr(items[i]));
    return rt_val_list(lst);
}

static rt_val op_get_intrinsic1_descs(rt_val *a, int64_t n)
{
    (void)a;
    if (n != 0) rt_fail_fmt("TypeError", "get_intrinsic1_descs() takes no arguments (%lld given)", (long long)n);
    static const char *const descs[] = {
        "INTRINSIC_1_INVALID", "INTRINSIC_PRINT", "INTRINSIC_IMPORT_STAR", "INTRINSIC_STOPITERATION_ERROR",
        "INTRINSIC_ASYNC_GEN_WRAP", "INTRINSIC_UNARY_POSITIVE", "INTRINSIC_LIST_TO_TUPLE", "INTRINSIC_TYPEVAR",
        "INTRINSIC_PARAMSPEC", "INTRINSIC_TYPEVARTUPLE", "INTRINSIC_SUBSCRIPT_GENERIC", "INTRINSIC_TYPEALIAS",
    };
    return op_str_list(descs, sizeof descs / sizeof descs[0]);
}

static rt_val op_get_intrinsic2_descs(rt_val *a, int64_t n)
{
    (void)a;
    if (n != 0) rt_fail_fmt("TypeError", "get_intrinsic2_descs() takes no arguments (%lld given)", (long long)n);
    static const char *const descs[] = {
        "INTRINSIC_2_INVALID", "INTRINSIC_PREP_RERAISE_STAR", "INTRINSIC_TYPEVAR_WITH_BOUND",
        "INTRINSIC_TYPEVAR_WITH_CONSTRAINTS", "INTRINSIC_SET_FUNCTION_TYPE_PARAMS", "INTRINSIC_SET_TYPEPARAM_DEFAULT",
    };
    return op_str_list(descs, sizeof descs / sizeof descs[0]);
}

static rt_val op_get_special_method_names(rt_val *a, int64_t n)
{
    (void)a;
    if (n != 0) rt_fail_fmt("TypeError", "get_special_method_names() takes no arguments (%lld given)", (long long)n);
    static const char *const names[] = { "__enter__", "__exit__", "__aenter__", "__aexit__" };
    return op_str_list(names, sizeof names / sizeof names[0]);
}

static const char *const op_se_pnames[] = { "opcode", "oparg", "jump" };
static rt_val op_se_defaults[] = { RT_VAL_NONE_INIT };
static const uint8_t op_se_kwhasdef[] = { 1 };
static const rt_sig op_se_sig = { .nposonly = 2, .nkwonly = 1, .kwhasdef = op_se_kwhasdef };
static rt_func opf_stack_effect = {
    .fn = op_stack_effect, .name = "stack_effect", .nparams = 2, .ndefaults = 1,
    .defaults = op_se_defaults, .pnames = op_se_pnames, .sig = &op_se_sig,
};

SYS_FUNC(opf_is_valid, op_is_valid, "is_valid");
SYS_FUNC(opf_has_arg, op_has_arg, "has_arg");
SYS_FUNC(opf_has_const, op_has_const, "has_const");
SYS_FUNC(opf_has_name, op_has_name, "has_name");
SYS_FUNC(opf_has_jump, op_has_jump, "has_jump");
SYS_FUNC(opf_has_free, op_has_free, "has_free");
SYS_FUNC(opf_has_local, op_has_local, "has_local");
SYS_FUNC(opf_has_exc, op_has_exc, "has_exc");
SYS_FUNC(opf_get_specialization_stats, op_get_specialization_stats, "get_specialization_stats");
SYS_FUNC(opf_get_executor, op_get_executor, "get_executor");
SYS_FUNC(opf_get_nb_ops, op_get_nb_ops, "get_nb_ops");
SYS_FUNC(opf_get_intrinsic1_descs, op_get_intrinsic1_descs, "get_intrinsic1_descs");
SYS_FUNC(opf_get_intrinsic2_descs, op_get_intrinsic2_descs, "get_intrinsic2_descs");
SYS_FUNC(opf_get_special_method_names, op_get_special_method_names, "get_special_method_names");

static void nm_build_opcode(rt_obj *m)
{
    nm_set(m, "ENABLE_SPECIALIZATION", rt_val_int(1));
    nm_set(m, "stack_effect", sys_func_val(&opf_stack_effect));
    nm_set(m, "is_valid", sys_func_val(&opf_is_valid));
    nm_set(m, "has_arg", sys_func_val(&opf_has_arg));
    nm_set(m, "has_const", sys_func_val(&opf_has_const));
    nm_set(m, "has_name", sys_func_val(&opf_has_name));
    nm_set(m, "has_jump", sys_func_val(&opf_has_jump));
    nm_set(m, "has_free", sys_func_val(&opf_has_free));
    nm_set(m, "has_local", sys_func_val(&opf_has_local));
    nm_set(m, "has_exc", sys_func_val(&opf_has_exc));
    nm_set(m, "get_specialization_stats", sys_func_val(&opf_get_specialization_stats));
    nm_set(m, "get_executor", sys_func_val(&opf_get_executor));
    nm_set(m, "get_nb_ops", sys_func_val(&opf_get_nb_ops));
    nm_set(m, "get_intrinsic1_descs", sys_func_val(&opf_get_intrinsic1_descs));
    nm_set(m, "get_intrinsic2_descs", sys_func_val(&opf_get_intrinsic2_descs));
    nm_set(m, "get_special_method_names", sys_func_val(&opf_get_special_method_names));
}

void rt_reg_mod__opcode(void) { rt_native_register("_opcode", nm_build_opcode); }
