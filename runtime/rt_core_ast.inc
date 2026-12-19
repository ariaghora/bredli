/* canopy runtime: native core _ast (CPython 3.15.3 Python/Python-ast.c).
 * Plain ISO C11 only: zero compiler extensions, zero warnings under
 * -std=c11 -pedantic-errors -Wall -Wextra -Werror -O2.
 * Decoupled in its own translation unit so programs that never import _ast
 * or call compile() pay zero binary-size cost. */

#define AST_F_ABSTRACT     1u
#define AST_F_LOC_ATTRS    2u
#define AST_F_END_DEFAULTS 4u

typedef struct {
    int id;
    const char *name;
    int parent_id;
    unsigned int flags;
    const char *fields_spec; /* NULL for abstract classes; "" for 0-field concrete classes */
} AstClassSpec;

/* Complete CPython 3.15.3 _ast class hierarchy (126 classes: AST + 12 abstract + 113 concrete).
 * Parents always precede children. Field spec grammar: comma-separated `name:K:type` where
 * K is 'T' (required, or expr_context defaulting to Load()), 'O' (optional T | None), 'L' (list[T]). */
static const AstClassSpec ast_specs[RT_AST_COUNT] = {
    { RT_AST_AST, "AST", -1, AST_F_ABSTRACT, NULL },
    /* Abstract bases (1..12) */
    { RT_AST_MOD, "mod", RT_AST_AST, AST_F_ABSTRACT, NULL },
    { RT_AST_STMT, "stmt", RT_AST_AST, AST_F_ABSTRACT | AST_F_LOC_ATTRS | AST_F_END_DEFAULTS, NULL },
    { RT_AST_EXPR, "expr", RT_AST_AST, AST_F_ABSTRACT | AST_F_LOC_ATTRS | AST_F_END_DEFAULTS, NULL },
    { RT_AST_EXPR_CONTEXT, "expr_context", RT_AST_AST, AST_F_ABSTRACT, NULL },
    { RT_AST_BOOLOP, "boolop", RT_AST_AST, AST_F_ABSTRACT, NULL },
    { RT_AST_OPERATOR, "operator", RT_AST_AST, AST_F_ABSTRACT, NULL },
    { RT_AST_UNARYOP, "unaryop", RT_AST_AST, AST_F_ABSTRACT, NULL },
    { RT_AST_CMPOP, "cmpop", RT_AST_AST, AST_F_ABSTRACT, NULL },
    { RT_AST_EXCEPTHANDLER, "excepthandler", RT_AST_AST, AST_F_ABSTRACT | AST_F_LOC_ATTRS | AST_F_END_DEFAULTS, NULL },
    { RT_AST_TYPE_IGNORE, "type_ignore", RT_AST_AST, AST_F_ABSTRACT, NULL },
    { RT_AST_PATTERN, "pattern", RT_AST_AST, AST_F_ABSTRACT | AST_F_LOC_ATTRS, NULL },
    { RT_AST_TYPE_PARAM, "type_param", RT_AST_AST, AST_F_ABSTRACT | AST_F_LOC_ATTRS, NULL },
    /* mod subclasses */
    { RT_AST_MODULE, "Module", RT_AST_MOD, 0, "body:L:stmt,type_ignores:L:type_ignore" },
    { RT_AST_INTERACTIVE, "Interactive", RT_AST_MOD, 0, "body:L:stmt" },
    { RT_AST_EXPRESSION, "Expression", RT_AST_MOD, 0, "body:T:expr" },
    { RT_AST_FUNCTION_TYPE, "FunctionType", RT_AST_MOD, 0, "argtypes:L:expr,returns:T:expr" },
    /* stmt subclasses */
    { RT_AST_FUNCTION_DEF, "FunctionDef", RT_AST_STMT, 0,
      "name:T:str,args:T:arguments,body:L:stmt,decorator_list:L:expr,returns:O:expr,type_comment:O:str,type_params:L:type_param" },
    { RT_AST_ASYNC_FUNCTION_DEF, "AsyncFunctionDef", RT_AST_STMT, 0,
      "name:T:str,args:T:arguments,body:L:stmt,decorator_list:L:expr,returns:O:expr,type_comment:O:str,type_params:L:type_param" },
    { RT_AST_CLASS_DEF, "ClassDef", RT_AST_STMT, 0,
      "name:T:str,bases:L:expr,keywords:L:keyword,body:L:stmt,decorator_list:L:expr,type_params:L:type_param" },
    { RT_AST_RETURN, "Return", RT_AST_STMT, 0, "value:O:expr" },
    { RT_AST_DELETE, "Delete", RT_AST_STMT, 0, "targets:L:expr" },
    { RT_AST_ASSIGN, "Assign", RT_AST_STMT, 0, "targets:L:expr,value:T:expr,type_comment:O:str" },
    { RT_AST_TYPE_ALIAS, "TypeAlias", RT_AST_STMT, 0, "name:T:expr,type_params:L:type_param,value:T:expr" },
    { RT_AST_AUG_ASSIGN, "AugAssign", RT_AST_STMT, 0, "target:T:expr,op:T:operator,value:T:expr" },
    { RT_AST_ANN_ASSIGN, "AnnAssign", RT_AST_STMT, 0, "target:T:expr,annotation:T:expr,value:O:expr,simple:T:int" },
    { RT_AST_FOR, "For", RT_AST_STMT, 0, "target:T:expr,iter:T:expr,body:L:stmt,orelse:L:stmt,type_comment:O:str" },
    { RT_AST_ASYNC_FOR, "AsyncFor", RT_AST_STMT, 0, "target:T:expr,iter:T:expr,body:L:stmt,orelse:L:stmt,type_comment:O:str" },
    { RT_AST_WHILE, "While", RT_AST_STMT, 0, "test:T:expr,body:L:stmt,orelse:L:stmt" },
    { RT_AST_IF, "If", RT_AST_STMT, 0, "test:T:expr,body:L:stmt,orelse:L:stmt" },
    { RT_AST_WITH, "With", RT_AST_STMT, 0, "items:L:withitem,body:L:stmt,type_comment:O:str" },
    { RT_AST_ASYNC_WITH, "AsyncWith", RT_AST_STMT, 0, "items:L:withitem,body:L:stmt,type_comment:O:str" },
    { RT_AST_MATCH, "Match", RT_AST_STMT, 0, "subject:T:expr,cases:L:match_case" },
    { RT_AST_RAISE, "Raise", RT_AST_STMT, 0, "exc:O:expr,cause:O:expr" },
    { RT_AST_TRY, "Try", RT_AST_STMT, 0, "body:L:stmt,handlers:L:excepthandler,orelse:L:stmt,finalbody:L:stmt" },
    { RT_AST_TRY_STAR, "TryStar", RT_AST_STMT, 0, "body:L:stmt,handlers:L:excepthandler,orelse:L:stmt,finalbody:L:stmt" },
    { RT_AST_ASSERT, "Assert", RT_AST_STMT, 0, "test:T:expr,msg:O:expr" },
    { RT_AST_IMPORT, "Import", RT_AST_STMT, 0, "names:L:alias,is_lazy:O:int" },
    { RT_AST_IMPORT_FROM, "ImportFrom", RT_AST_STMT, 0, "module:O:str,names:L:alias,level:O:int,is_lazy:O:int" },
    { RT_AST_GLOBAL, "Global", RT_AST_STMT, 0, "names:L:str" },
    { RT_AST_NONLOCAL, "Nonlocal", RT_AST_STMT, 0, "names:L:str" },
    { RT_AST_EXPR_STMT, "Expr", RT_AST_STMT, 0, "value:T:expr" },
    { RT_AST_PASS, "Pass", RT_AST_STMT, 0, "" },
    { RT_AST_BREAK, "Break", RT_AST_STMT, 0, "" },
    { RT_AST_CONTINUE, "Continue", RT_AST_STMT, 0, "" },
    /* expr subclasses */
    { RT_AST_BOOL_OP, "BoolOp", RT_AST_EXPR, 0, "op:T:boolop,values:L:expr" },
    { RT_AST_NAMED_EXPR, "NamedExpr", RT_AST_EXPR, 0, "target:T:expr,value:T:expr" },
    { RT_AST_BIN_OP, "BinOp", RT_AST_EXPR, 0, "left:T:expr,op:T:operator,right:T:expr" },
    { RT_AST_UNARY_OP, "UnaryOp", RT_AST_EXPR, 0, "op:T:unaryop,operand:T:expr" },
    { RT_AST_LAMBDA, "Lambda", RT_AST_EXPR, 0, "args:T:arguments,body:T:expr" },
    { RT_AST_IF_EXP, "IfExp", RT_AST_EXPR, 0, "test:T:expr,body:T:expr,orelse:T:expr" },
    { RT_AST_DICT, "Dict", RT_AST_EXPR, 0, "keys:L:expr,values:L:expr" },
    { RT_AST_SET, "Set", RT_AST_EXPR, 0, "elts:L:expr" },
    { RT_AST_LIST_COMP, "ListComp", RT_AST_EXPR, 0, "elt:T:expr,generators:L:comprehension" },
    { RT_AST_SET_COMP, "SetComp", RT_AST_EXPR, 0, "elt:T:expr,generators:L:comprehension" },
    { RT_AST_DICT_COMP, "DictComp", RT_AST_EXPR, 0, "key:T:expr,value:O:expr,generators:L:comprehension" },
    { RT_AST_GENERATOR_EXP, "GeneratorExp", RT_AST_EXPR, 0, "elt:T:expr,generators:L:comprehension" },
    { RT_AST_AWAIT, "Await", RT_AST_EXPR, 0, "value:T:expr" },
    { RT_AST_YIELD, "Yield", RT_AST_EXPR, 0, "value:O:expr" },
    { RT_AST_YIELD_FROM, "YieldFrom", RT_AST_EXPR, 0, "value:T:expr" },
    { RT_AST_COMPARE, "Compare", RT_AST_EXPR, 0, "left:T:expr,ops:L:cmpop,comparators:L:expr" },
    { RT_AST_CALL, "Call", RT_AST_EXPR, 0, "func:T:expr,args:L:expr,keywords:L:keyword" },
    { RT_AST_FORMATTED_VALUE, "FormattedValue", RT_AST_EXPR, 0, "value:T:expr,conversion:T:int,format_spec:O:expr" },
    { RT_AST_INTERPOLATION, "Interpolation", RT_AST_EXPR, 0, "value:T:expr,str:T:object,conversion:T:int,format_spec:O:expr" },
    { RT_AST_JOINED_STR, "JoinedStr", RT_AST_EXPR, 0, "values:L:expr" },
    { RT_AST_TEMPLATE_STR, "TemplateStr", RT_AST_EXPR, 0, "values:L:expr" },
    { RT_AST_CONSTANT, "Constant", RT_AST_EXPR, 0, "value:T:object,kind:O:str" },
    { RT_AST_ATTRIBUTE, "Attribute", RT_AST_EXPR, 0, "value:T:expr,attr:T:str,ctx:T:expr_context" },
    { RT_AST_SUBSCRIPT, "Subscript", RT_AST_EXPR, 0, "value:T:expr,slice:T:expr,ctx:T:expr_context" },
    { RT_AST_STARRED, "Starred", RT_AST_EXPR, 0, "value:T:expr,ctx:T:expr_context" },
    { RT_AST_NAME, "Name", RT_AST_EXPR, 0, "id:T:str,ctx:T:expr_context" },
    { RT_AST_LIST, "List", RT_AST_EXPR, 0, "elts:L:expr,ctx:T:expr_context" },
    { RT_AST_TUPLE, "Tuple", RT_AST_EXPR, 0, "elts:L:expr,ctx:T:expr_context" },
    { RT_AST_SLICE, "Slice", RT_AST_EXPR, 0, "lower:O:expr,upper:O:expr,step:O:expr" },
    /* expr_context */
    { RT_AST_LOAD, "Load", RT_AST_EXPR_CONTEXT, 0, "" },
    { RT_AST_STORE, "Store", RT_AST_EXPR_CONTEXT, 0, "" },
    { RT_AST_DEL, "Del", RT_AST_EXPR_CONTEXT, 0, "" },
    /* boolop */
    { RT_AST_AND, "And", RT_AST_BOOLOP, 0, "" },
    { RT_AST_OR, "Or", RT_AST_BOOLOP, 0, "" },
    /* operator */
    { RT_AST_ADD, "Add", RT_AST_OPERATOR, 0, "" },
    { RT_AST_SUB, "Sub", RT_AST_OPERATOR, 0, "" },
    { RT_AST_MULT, "Mult", RT_AST_OPERATOR, 0, "" },
    { RT_AST_MAT_MULT, "MatMult", RT_AST_OPERATOR, 0, "" },
    { RT_AST_DIV, "Div", RT_AST_OPERATOR, 0, "" },
    { RT_AST_MOD_OP, "Mod", RT_AST_OPERATOR, 0, "" },
    { RT_AST_POW, "Pow", RT_AST_OPERATOR, 0, "" },
    { RT_AST_LSHIFT, "LShift", RT_AST_OPERATOR, 0, "" },
    { RT_AST_RSHIFT, "RShift", RT_AST_OPERATOR, 0, "" },
    { RT_AST_BIT_OR, "BitOr", RT_AST_OPERATOR, 0, "" },
    { RT_AST_BIT_XOR, "BitXor", RT_AST_OPERATOR, 0, "" },
    { RT_AST_BIT_AND, "BitAnd", RT_AST_OPERATOR, 0, "" },
    { RT_AST_FLOOR_DIV, "FloorDiv", RT_AST_OPERATOR, 0, "" },
    /* unaryop */
    { RT_AST_INVERT, "Invert", RT_AST_UNARYOP, 0, "" },
    { RT_AST_NOT, "Not", RT_AST_UNARYOP, 0, "" },
    { RT_AST_UADD, "UAdd", RT_AST_UNARYOP, 0, "" },
    { RT_AST_USUB, "USub", RT_AST_UNARYOP, 0, "" },
    /* cmpop */
    { RT_AST_EQ, "Eq", RT_AST_CMPOP, 0, "" },
    { RT_AST_NOT_EQ, "NotEq", RT_AST_CMPOP, 0, "" },
    { RT_AST_LT, "Lt", RT_AST_CMPOP, 0, "" },
    { RT_AST_LT_E, "LtE", RT_AST_CMPOP, 0, "" },
    { RT_AST_GT, "Gt", RT_AST_CMPOP, 0, "" },
    { RT_AST_GT_E, "GtE", RT_AST_CMPOP, 0, "" },
    { RT_AST_IS, "Is", RT_AST_CMPOP, 0, "" },
    { RT_AST_IS_NOT, "IsNot", RT_AST_CMPOP, 0, "" },
    { RT_AST_IN, "In", RT_AST_CMPOP, 0, "" },
    { RT_AST_NOT_IN, "NotIn", RT_AST_CMPOP, 0, "" },
    /* excepthandler */
    { RT_AST_EXCEPT_HANDLER, "ExceptHandler", RT_AST_EXCEPTHANDLER, 0, "type:O:expr,name:O:str,body:L:stmt" },
    /* type_ignore */
    { RT_AST_TYPE_IGNORE_NODE, "TypeIgnore", RT_AST_TYPE_IGNORE, 0, "lineno:T:int,tag:T:str" },
    /* pattern */
    { RT_AST_MATCH_VALUE, "MatchValue", RT_AST_PATTERN, 0, "value:T:expr" },
    { RT_AST_MATCH_SINGLETON, "MatchSingleton", RT_AST_PATTERN, 0, "value:T:object" },
    { RT_AST_MATCH_SEQUENCE, "MatchSequence", RT_AST_PATTERN, 0, "patterns:L:pattern" },
    { RT_AST_MATCH_MAPPING, "MatchMapping", RT_AST_PATTERN, 0, "keys:L:expr,patterns:L:pattern,rest:O:str" },
    { RT_AST_MATCH_CLASS, "MatchClass", RT_AST_PATTERN, 0, "cls:T:expr,patterns:L:pattern,kwd_attrs:L:str,kwd_patterns:L:pattern" },
    { RT_AST_MATCH_STAR, "MatchStar", RT_AST_PATTERN, 0, "name:O:str" },
    { RT_AST_MATCH_AS, "MatchAs", RT_AST_PATTERN, 0, "pattern:O:pattern,name:O:str" },
    { RT_AST_MATCH_OR, "MatchOr", RT_AST_PATTERN, 0, "patterns:L:pattern" },
    /* type_param */
    { RT_AST_TYPE_VAR, "TypeVar", RT_AST_TYPE_PARAM, 0, "name:T:str,bound:O:expr,default_value:O:expr" },
    { RT_AST_PARAM_SPEC, "ParamSpec", RT_AST_TYPE_PARAM, 0, "name:T:str,default_value:O:expr" },
    { RT_AST_TYPE_VAR_TUPLE, "TypeVarTuple", RT_AST_TYPE_PARAM, 0, "name:T:str,default_value:O:expr" },
    /* direct AST concrete subclasses */
    { RT_AST_COMPREHENSION, "comprehension", RT_AST_AST, 0, "target:T:expr,iter:T:expr,ifs:L:expr,is_async:T:int" },
    { RT_AST_ARGUMENTS, "arguments", RT_AST_AST, 0,
      "posonlyargs:L:arg,args:L:arg,vararg:O:arg,kwonlyargs:L:arg,kw_defaults:L:expr,kwarg:O:arg,defaults:L:expr" },
    { RT_AST_ARG, "arg", RT_AST_AST, AST_F_LOC_ATTRS | AST_F_END_DEFAULTS, "arg:T:str,annotation:O:expr,type_comment:O:str" },
    { RT_AST_KEYWORD, "keyword", RT_AST_AST, AST_F_LOC_ATTRS | AST_F_END_DEFAULTS, "arg:O:str,value:T:expr" },
    { RT_AST_ALIAS, "alias", RT_AST_AST, AST_F_LOC_ATTRS | AST_F_END_DEFAULTS, "name:T:str,asname:O:str" },
    { RT_AST_WITHITEM, "withitem", RT_AST_AST, 0, "context_expr:T:expr,optional_vars:O:expr" },
    { RT_AST_MATCH_CASE, "match_case", RT_AST_AST, 0, "pattern:T:pattern,guard:O:expr,body:L:stmt" }
};

rt_class rt_nc__ast_AST;
static rt_class ast_classes[RT_AST_COUNT];
static rt_class *ast_parent_ptrs[RT_AST_COUNT];
static rt_val ast_empty_tuple;
static rt_val ast_loc_attrs_tuple;
static int ast_types_ready;

rt_class *rt_ast_class(int id)
{
    if (!ast_types_ready) rt_ast_init_types();
    if (id == RT_AST_AST) return &rt_nc__ast_AST;
    return &ast_classes[id];
}

static rt_class *ast_cls_raw(int id)
{
    return (id == RT_AST_AST) ? &rt_nc__ast_AST : &ast_classes[id];
}

static rt_class *ast_resolve_type_name(const char *s, size_t n)
{
    if (n == 6 && memcmp(s, "object", 6) == 0) return &rt_type_object;
    if (n == 3 && memcmp(s, "str", 3) == 0) return &rt_type_str;
    if (n == 3 && memcmp(s, "int", 3) == 0) return &rt_type_int;
    for (int i = 0; i < RT_AST_COUNT; i++) {
        const char *cn = ast_specs[i].name;
        if (strlen(cn) == n && memcmp(cn, s, n) == 0) return ast_cls_raw(i);
    }
    return &rt_type_object;
}

static const char *ast_class_qual_prefix(rt_class *cls)
{
    rt_val mod;
    if (class_find(cls, rt_name_c("__module__"), &mod) && rt_val_is_str(mod) && rt_val_str_ptr(mod)->len > 0) {
        if (rt_val_str_ptr(mod)->len == 8 && memcmp(rt_val_str_ptr(mod)->p, "__main__", 8) == 0) return "";
        if (rt_val_str_ptr(mod)->len == 8 && memcmp(rt_val_str_ptr(mod)->p, "builtins", 8) == 0) return "";
        char *buf = (char *)rt_alloc_atomic((size_t)rt_val_str_ptr(mod)->len + 2);
        memcpy(buf, rt_val_str_ptr(mod)->p, (size_t)rt_val_str_ptr(mod)->len);
        buf[rt_val_str_ptr(mod)->len] = '.';
        buf[rt_val_str_ptr(mod)->len + 1] = '\0';
        return buf;
    }
    return "";
}

static bool ast_seq_contains_str(rt_val seq, const char *s, size_t len)
{
    if (rt_val_is_tuple(seq)) {
        for (int64_t i = 0; i < rt_val_tuple_ptr(seq)->len; i++) {
            rt_val it = rt_val_tuple_ptr(seq)->items[i];
            if (rt_val_is_str(it) && (size_t)rt_val_str_ptr(it)->len == len && memcmp(rt_val_str_ptr(it)->p, s, len) == 0) return true;
        }
    } else if (rt_val_is_list(seq)) {
        for (int64_t i = 0; i < rt_val_list_ptr(seq)->len; i++) {
            rt_val it = rt_list_item(rt_val_list_ptr(seq), i);
            if (rt_val_is_str(it) && (size_t)rt_val_str_ptr(it)->len == len && memcmp(rt_val_str_ptr(it)->p, s, len) == 0) return true;
        }
    }
    return false;
}

static int64_t ast_seq_index_str(rt_val seq, const char *s, size_t len)
{
    if (rt_val_is_tuple(seq)) {
        for (int64_t i = 0; i < rt_val_tuple_ptr(seq)->len; i++) {
            rt_val it = rt_val_tuple_ptr(seq)->items[i];
            if (rt_val_is_str(it) && (size_t)rt_val_str_ptr(it)->len == len && memcmp(rt_val_str_ptr(it)->p, s, len) == 0) return i;
        }
    } else if (rt_val_is_list(seq)) {
        for (int64_t i = 0; i < rt_val_list_ptr(seq)->len; i++) {
            rt_val it = rt_list_item(rt_val_list_ptr(seq), i);
            if (rt_val_is_str(it) && (size_t)rt_val_str_ptr(it)->len == len && memcmp(rt_val_str_ptr(it)->p, s, len) == 0) return i;
        }
    }
    return -1;
}

static int64_t ast_seq_len(rt_val seq)
{
    if (rt_val_is_tuple(seq)) return rt_val_tuple_ptr(seq)->len;
    if (rt_val_is_list(seq)) return rt_val_list_ptr(seq)->len;
    return 0;
}

static rt_val ast_seq_get(rt_val seq, int64_t i)
{
    if (rt_val_is_tuple(seq)) return rt_val_tuple_ptr(seq)->items[i];
    return rt_list_item(rt_val_list_ptr(seq), i);
}

static bool ast_is_list_field_type(rt_val ft)
{
    if (!rt_val_is_obj(ft) || !rt_class_is_subclass(rt_val_obj_ptr(ft)->cls, &rt_type_generic_alias)) return false;
    rt_val orig = rt_val_getattr_default(ft, rt_name_c("__origin__"), rt_val_none());
    return rt_val_is_class(orig) && rt_val_class_ptr(orig) == &rt_type_list;
}

static rt_val ast_new_impl(rt_val *a, int64_t n)
{
    (void)n;
    if (!rt_val_is_class(a[0])) {
        rt_fail("TypeError", "AST.__new__(X): X is not a type object");
    }
    rt_class *c = rt_val_class_ptr(a[0]);
    class_ready(c);
    if (!rt_class_is_subclass(c, &rt_nc__ast_AST)) {
        rt_fail_fmt("TypeError", "AST.__new__(%s): %s is not a subtype of AST", c->name, c->name);
    }
    size_t sz = c->size >= sizeof(rt_obj) ? c->size : sizeof(rt_obj);
    return rt_val_obj(rt_obj_new(c, sz));
}

static rt_val ast_init_impl(rt_val *a, int64_t n)
{
    (void)n;
    if (!rt_val_is_obj(a[0]) || !rt_class_is_subclass(rt_val_obj_ptr(a[0])->cls, &rt_nc__ast_AST)) {
        rt_fail("TypeError", "descriptor '__init__' requires an 'ast.AST' object");
    }
    rt_obj *self = rt_val_obj_ptr(a[0]);
    rt_class *cls = self->cls;
    rt_tuple *pos = rt_val_tuple_ptr(a[1]);
    rt_dict *kw = rt_val_dict_ptr(a[2]);

    rt_val fields_v = ast_empty_tuple;
    rt_val attrs_v = ast_empty_tuple;
    rt_val ftypes_v = rt_val_none();
    (void)class_find(cls, rt_name_c("_fields"), &fields_v);
    (void)class_find(cls, rt_name_c("_attributes"), &attrs_v);
    bool has_ftypes = class_find(cls, rt_name_c("_field_types"), &ftypes_v) && rt_val_is_dict(ftypes_v);

    int64_t nfields = ast_seq_len(fields_v);
    int64_t npos = pos ? pos->len : 0;

    if (npos > nfields) {
        rt_fail_fmt("TypeError", "%s constructor takes at most %lld positional argument%s",
                    cls->name, (long long)nfields, nfields == 1 ? "" : "s");
    }

    uint8_t *field_set = NULL;
    if (nfields > 0) {
        field_set = (uint8_t *)rt_alloc_atomic((size_t)nfields);
        memset(field_set, 0, (size_t)nfields);
    }

    for (int64_t i = 0; i < npos; i++) {
        rt_val fn = ast_seq_get(fields_v, i);
        if (rt_val_is_str(fn)) {
            ntab_put((ntab **)&self->extra, rt_name_intern(*rt_val_str_ptr(fn)), pos->items[i]);
        }
        field_set[i] = 1;
    }

    if (kw && kw->len > 0) {
        const char *pfx = NULL;
        for (int64_t bi = 0; bi < kw->nent; bi++) {
            if (rt_val_is_dummy(kw->ent[bi].key)) continue;
            rt_val kv_k = kw->ent[bi].key;
            rt_val kv_v = kw->ent[bi].value;
            if (!rt_val_is_str(kv_k)) {
                rt_fail("TypeError", "keywords must be strings");
            }
            const char *ks = rt_val_str_ptr(kv_k)->p;
            size_t klen = (size_t)rt_val_str_ptr(kv_k)->len;
            int64_t fidx = ast_seq_index_str(fields_v, ks, klen);
            if (fidx >= 0) {
                if (field_set[fidx]) {
                    if (!pfx) pfx = ast_class_qual_prefix(cls);
                    rt_fail_fmt("TypeError", "%s%s got multiple values for argument '%.*s'",
                                pfx, cls->name, (int)klen, ks);
                }
                ntab_put((ntab **)&self->extra, rt_name_intern(*rt_val_str_ptr(kv_k)), kv_v);
                field_set[fidx] = 1;
            } else if (ast_seq_contains_str(attrs_v, ks, klen)) {
                ntab_put((ntab **)&self->extra, rt_name_intern(*rt_val_str_ptr(kv_k)), kv_v);
            } else {
                if (!pfx) pfx = ast_class_qual_prefix(cls);
                rt_fail_fmt("TypeError", "%s%s.__init__ got an unexpected keyword argument '%.*s'",
                            pfx, cls->name, (int)klen, ks);
            }
        }
    }

    if (nfields > 0 && has_ftypes) {
        int64_t missing_count = 0;
        int64_t *missing_idx = NULL;
        for (int64_t i = 0; i < nfields; i++) {
            if (field_set[i]) continue;
            rt_val fn = ast_seq_get(fields_v, i);
            if (!rt_val_is_str(fn)) continue;
            rt_val ft;
            if (rt_dict_lookup(rt_val_dict_ptr(ftypes_v), fn, &ft)) {
                if (ast_is_list_field_type(ft)) {
                    ntab_put((ntab **)&self->extra, rt_name_intern(*rt_val_str_ptr(fn)), rt_val_list(rt_list_new()));
                    continue;
                }
                if (rt_val_is_class(ft) && rt_val_class_ptr(ft) == ast_cls_raw(RT_AST_EXPR_CONTEXT)) {
                    ntab_put((ntab **)&self->extra, rt_name_intern(*rt_val_str_ptr(fn)), rt_ast_node_new(RT_AST_LOAD));
                    continue;
                }
            }
            rt_val cls_def;
            if (class_find(cls, rt_name_intern(*rt_val_str_ptr(fn)), &cls_def)) {
                continue;
            }
            if (!missing_idx) {
                missing_idx = (int64_t *)rt_alloc_atomic((size_t)nfields * sizeof(int64_t));
            }
            missing_idx[missing_count++] = i;
        }
        if (missing_count > 0) {
            const char *pfx = ast_class_qual_prefix(cls);
            size_t mark = g_sb.len;
            char nbuf[32];
            sb_puts(pfx);
            sb_puts(cls->name);
            sb_puts(".__init__ missing ");
            snprintf(nbuf, sizeof nbuf, "%lld", (long long)missing_count);
            sb_puts(nbuf);
            sb_puts(missing_count == 1 ? " required positional argument: " : " required positional arguments: ");
            for (int64_t k = 0; k < missing_count; k++) {
                if (k > 0) {
                    if (missing_count == 2) sb_puts(" and ");
                    else if (k == missing_count - 1) sb_puts(", and ");
                    else sb_puts(", ");
                }
                rt_val fn = ast_seq_get(fields_v, missing_idx[k]);
                sb_putc('\'');
                sb_put(rt_val_str_ptr(fn)->p, (size_t)rt_val_str_ptr(fn)->len);
                sb_putc('\'');
            }
            rt_fail_str("TypeError", sb_take(mark));
        }
    }

    return rt_val_none();
}

static rt_obj *ast_repr_stack[64];
static int ast_repr_depth;

static rt_val ast_repr_impl(rt_val *a, int64_t n)
{
    (void)n;
    if (!rt_val_is_obj(a[0])) return cstr_val("<AST>");
    rt_obj *self = rt_val_obj_ptr(a[0]);
    for (int i = 0; i < ast_repr_depth; i++) {
        if (ast_repr_stack[i] == self) return cstr_val("...");
    }
    if (ast_repr_depth >= 64) return cstr_val("...");
    ast_repr_stack[ast_repr_depth++] = self;

    rt_val fields_v = ast_empty_tuple;
    (void)class_find(self->cls, rt_name_c("_fields"), &fields_v);
    int64_t nf = ast_seq_len(fields_v);

    rt_try t;
    rt_try_push(&t);
    if (RT_SETJMP(t.jb) == 0) {
        rt_str out = rt_str_concat((rt_str){ self->cls->name, (int64_t)strlen(self->cls->name) }, RT_STR("("));
        for (int64_t i = 0; i < nf; i++) {
            rt_val fn = ast_seq_get(fields_v, i);
            if (!rt_val_is_str(fn)) continue;
            if (i > 0) out = rt_str_concat(out, RT_STR(", "));
            rt_val fv = rt_val_getattr(a[0], rt_name_intern(*rt_val_str_ptr(fn)));
            rt_str fr = rt_val_repr(fv);
            out = rt_str_concat(out, *rt_val_str_ptr(fn));
            out = rt_str_concat(out, RT_STR("="));
            out = rt_str_concat(out, fr);
        }
        out = rt_str_concat(out, RT_STR(")"));
        rt_try_pop(&t);
        ast_repr_depth--;
        return rt_val_str(out);
    } else {
        rt_val exc = rt_try_caught(&t);
        ast_repr_depth--;
        rt_raise_again(exc);
    }
}

static rt_val ast_reduce_impl(rt_val *a, int64_t n)
{
    (void)n;
    if (!rt_val_is_obj(a[0])) rt_fail("TypeError", "descriptor '__reduce__' requires an 'ast.AST' object");
    rt_obj *self = rt_val_obj_ptr(a[0]);
    rt_class *cls = self->cls;

    rt_val fields_v = ast_empty_tuple;
    (void)class_find(cls, rt_name_c("_fields"), &fields_v);
    int64_t nf = ast_seq_len(fields_v);

    rt_tuple *nones = rt_tuple_new(nf);
    for (int64_t i = 0; i < nf; i++) nones->items[i] = rt_val_none();

    rt_val state = rt_val_getattr(a[0], rt_name_c("__dict__"));
    rt_dict *sdict = rt_dict_new();
    if (rt_val_is_dict(state)) {
        for (int64_t i = 0; i < rt_val_dict_ptr(state)->nent; i++) {
            if (!rt_val_is_dummy(rt_val_dict_ptr(state)->ent[i].key)) {
                rt_dict_set(sdict, rt_val_dict_ptr(state)->ent[i].key, rt_val_dict_ptr(state)->ent[i].value);
            }
        }
    }

    rt_tuple *res = rt_tuple_new(3);
    res->items[0] = rt_val_class(cls);
    res->items[1] = rt_val_tuple(nones);
    res->items[2] = rt_val_dict(sdict);
    return rt_val_tuple(res);
}

static rt_val ast_replace_impl(rt_val *a, int64_t n)
{
    (void)n;
    if (!rt_val_is_obj(a[0])) rt_fail("TypeError", "descriptor '__replace__' requires an 'ast.AST' object");
    rt_obj *self = rt_val_obj_ptr(a[0]);
    rt_class *cls = self->cls;
    rt_dict *changes = rt_val_dict_ptr(a[1]);

    rt_dict *merged = rt_dict_new();
    rt_val fields_v = ast_empty_tuple;
    rt_val attrs_v = ast_empty_tuple;
    (void)class_find(cls, rt_name_c("_fields"), &fields_v);
    (void)class_find(cls, rt_name_c("_attributes"), &attrs_v);

    int64_t nf = ast_seq_len(fields_v);
    for (int64_t i = 0; i < nf; i++) {
        rt_val fn = ast_seq_get(fields_v, i);
        if (!rt_val_is_str(fn)) continue;
        rt_val fv;
        if (rt_obj_extra_get(self, rt_name_intern(*rt_val_str_ptr(fn)), &fv)) {
            rt_dict_set(merged, fn, fv);
        }
    }
    int64_t na = ast_seq_len(attrs_v);
    for (int64_t i = 0; i < na; i++) {
        rt_val an = ast_seq_get(attrs_v, i);
        if (!rt_val_is_str(an)) continue;
        rt_val av;
        if (rt_obj_extra_get(self, rt_name_intern(*rt_val_str_ptr(an)), &av)) {
            rt_dict_set(merged, an, av);
        }
    }
    if (changes) {
        for (int64_t i = 0; i < changes->nent; i++) {
            if (!rt_val_is_dummy(changes->ent[i].key)) {
                rt_dict_set(merged, changes->ent[i].key, changes->ent[i].value);
            }
        }
    }

    int64_t nkw = merged->len;
    if (nkw == 0) {
        return rt_val_call(rt_val_class(cls), NULL, 0);
    }
    const char **kn = (const char **)rt_alloc((size_t)nkw * sizeof(const char *));
    rt_val *kv = (rt_val *)rt_alloc((size_t)nkw * sizeof(rt_val));
    int64_t idx = 0;
    for (int64_t i = 0; i < merged->nent; i++) {
        if (rt_val_is_dummy(merged->ent[i].key)) continue;
        rt_val k = merged->ent[i].key;
        if (!rt_val_is_str(k)) rt_fail("TypeError", "keywords must be strings");
        char *kc = (char *)rt_alloc_atomic((size_t)rt_val_str_ptr(k)->len + 1);
        if (rt_val_str_ptr(k)->len > 0) memcpy(kc, rt_val_str_ptr(k)->p, (size_t)rt_val_str_ptr(k)->len);
        kc[rt_val_str_ptr(k)->len] = '\0';
        kn[idx] = kc;
        kv[idx] = merged->ent[i].value;
        idx++;
    }
    return rt_call_kw(rt_val_class(cls), NULL, 0, kn, kv, nkw);
}

static rt_val ast_is_abstract_impl(rt_val *a, int64_t n)
{
    if (n != 1) rt_fail_fmt("TypeError", "_is_abstract() takes exactly one argument (%lld given)", (long long)n);
    if (!rt_val_is_class(a[0])) return rt_val_bool(false);
    rt_class *c = rt_val_class_ptr(a[0]);
    for (int i = 0; i < RT_AST_COUNT; i++) {
        if ((ast_specs[i].flags & AST_F_ABSTRACT) && ast_cls_raw(i) == c) {
            return rt_val_bool(true);
        }
    }
    return rt_val_bool(false);
}

static const char *const ast_self_pnames[] = { "self" };
static const char *const ast_cls_pnames[] = { "cls" };
static const rt_sig ast_var_sig = { 1, 0, 1, 1, NULL, NULL, NULL };
static const rt_sig ast_kw_sig = { 1, 0, 0, 1, NULL, NULL, NULL };

static rt_func ast_fn_new = {
    .fn = ast_new_impl,
    .name = "AST.__new__",
    .nparams = 1,
    .ndefaults = 0,
    .defaults = NULL,
    .pnames = ast_cls_pnames,
    .env = RT_VAL_NONE_INIT,
    .has_env = 0,
    .sig = &ast_var_sig
};

static rt_func ast_fn_init = {
    .fn = ast_init_impl,
    .name = "AST.__init__",
    .nparams = 1,
    .ndefaults = 0,
    .defaults = NULL,
    .pnames = ast_self_pnames,
    .env = RT_VAL_NONE_INIT,
    .has_env = 0,
    .sig = &ast_var_sig
};

static rt_func ast_fn_repr = {
    .fn = ast_repr_impl,
    .name = "AST.__repr__",
    .nparams = 1,
    .ndefaults = 0,
    .defaults = NULL,
    .pnames = NULL,
    .env = RT_VAL_NONE_INIT,
    .has_env = 0,
    .sig = NULL
};

static rt_func ast_fn_reduce = {
    .fn = ast_reduce_impl,
    .name = "AST.__reduce__",
    .nparams = 1,
    .ndefaults = 0,
    .defaults = NULL,
    .pnames = NULL,
    .env = RT_VAL_NONE_INIT,
    .has_env = 0,
    .sig = NULL
};

static rt_func ast_fn_replace = {
    .fn = ast_replace_impl,
    .name = "AST.__replace__",
    .nparams = 1,
    .ndefaults = 0,
    .defaults = NULL,
    .pnames = ast_self_pnames,
    .env = RT_VAL_NONE_INIT,
    .has_env = 0,
    .sig = &ast_kw_sig
};

static rt_func ast_fn_is_abstract = {
    .fn = ast_is_abstract_impl,
    .name = "_is_abstract",
    .nparams = -1,
    .ndefaults = 0,
    .defaults = NULL,
    .pnames = NULL,
    .env = RT_VAL_NONE_INIT,
    .has_env = 0,
    .sig = NULL
};

static rt_slot ast_root_slots[] = {
    RT_SLOT_FN("__new__", ast_fn_new),
    RT_SLOT_FN("__init__", ast_fn_init),
    RT_SLOT_FN("__repr__", ast_fn_repr),
    RT_SLOT_FN("__reduce__", ast_fn_reduce),
    RT_SLOT_FN("__replace__", ast_fn_replace)
};

static void ast_init_fields_for(int id)
{
    const AstClassSpec *sp = &ast_specs[id];
    rt_class *c = ast_cls_raw(id);
    if (!sp->fields_spec) {
        ntab_put((ntab **)&c->extra, rt_name_c("_fields"), ast_empty_tuple);
        ntab_put((ntab **)&c->extra, rt_name_c("__match_args__"), ast_empty_tuple);
        return;
    }

    rt_dict *ft = rt_dict_new();
    const char *p = sp->fields_spec;
    if (*p == '\0') {
        ntab_put((ntab **)&c->extra, rt_name_c("_fields"), ast_empty_tuple);
        ntab_put((ntab **)&c->extra, rt_name_c("__match_args__"), ast_empty_tuple);
        ntab_put((ntab **)&c->extra, rt_name_c("_field_types"), rt_val_dict(ft));
        return;
    }

    int count = 1;
    for (const char *q = p; *q; q++) if (*q == ',') count++;

    rt_tuple *ftup = rt_tuple_new(count);
    int idx = 0;
    while (*p) {
        const char *c1 = strchr(p, ':');
        const char *c2 = strchr(c1 + 1, ':');
        const char *comma = strchr(c2 + 1, ',');
        size_t flen = (size_t)(c1 - p);
        char kind = c1[1];
        const char *tname = c2 + 1;
        size_t tlen = comma ? (size_t)(comma - tname) : strlen(tname);

        char *fn_copy = (char *)rt_alloc_atomic(flen + 1);
        memcpy(fn_copy, p, flen);
        fn_copy[flen] = '\0';
        rt_val fval = rt_val_str((rt_str){ fn_copy, (int64_t)flen });
        ftup->items[idx++] = fval;

        rt_class *tcls = ast_resolve_type_name(tname, tlen);
        rt_val ftype;
        if (kind == 'L') {
            ftype = rt_class_getitem(rt_val_class(&rt_type_list), rt_val_class(tcls));
        } else if (kind == 'O') {
            ftype = rt_val_or(rt_val_class(tcls), rt_val_none());
            ntab_put((ntab **)&c->extra, rt_name_c(fn_copy), rt_val_none());
        } else {
            ftype = rt_val_class(tcls);
        }
        rt_dict_set(ft, fval, ftype);

        if (!comma) break;
        p = comma + 1;
    }

    rt_val ftv = rt_val_tuple(ftup);
    ntab_put((ntab **)&c->extra, rt_name_c("_fields"), ftv);
    ntab_put((ntab **)&c->extra, rt_name_c("__match_args__"), ftv);
    ntab_put((ntab **)&c->extra, rt_name_c("_field_types"), rt_val_dict(ft));
}

void rt_ast_init_types(void)
{
    if (ast_types_ready) return;
    ast_types_ready = 1;

    rt_gc_add_root(&rt_nc__ast_AST, sizeof rt_nc__ast_AST);
    rt_gc_add_root(ast_classes, sizeof ast_classes);
    rt_gc_add_root(&ast_empty_tuple, sizeof ast_empty_tuple);
    rt_gc_add_root(&ast_loc_attrs_tuple, sizeof ast_loc_attrs_tuple);

    ast_empty_tuple = rt_val_tuple(rt_tuple_new(0));
    rt_tuple *lat = rt_tuple_new(4);
    lat->items[0] = cstr_val("lineno");
    lat->items[1] = cstr_val("col_offset");
    lat->items[2] = cstr_val("end_lineno");
    lat->items[3] = cstr_val("end_col_offset");
    ast_loc_attrs_tuple = rt_val_tuple(lat);

    /* Pass 1: initialize all rt_class headers and MROs */
    for (int i = 0; i < RT_AST_COUNT; i++) {
        const AstClassSpec *sp = &ast_specs[i];
        rt_class *c = ast_cls_raw(i);
        memset(c, 0, sizeof *c);
        c->name = sp->name;
        c->qual = sp->name;
        c->size = sizeof(rt_obj);
        c->ready = RT_CLS_BUILTIN;
        if (i == RT_AST_AST) {
            c->slots = ast_root_slots;
            c->nslots = (int32_t)(sizeof ast_root_slots / sizeof ast_root_slots[0]);
        } else {
            ast_parent_ptrs[i] = ast_cls_raw(sp->parent_id);
            c->bases = &ast_parent_ptrs[i];
            c->nbases = 1;
        }
        rt_class_init(c);
        ntab_put((ntab **)&c->extra, rt_name_c("__module__"), cstr_val("ast"));
        if (i == RT_AST_AST) {
            ntab_put((ntab **)&c->extra, rt_name_c("_attributes"), ast_empty_tuple);
        } else if (sp->flags & AST_F_LOC_ATTRS) {
            ntab_put((ntab **)&c->extra, rt_name_c("_attributes"), ast_loc_attrs_tuple);
        } else if (sp->flags & AST_F_ABSTRACT) {
            ntab_put((ntab **)&c->extra, rt_name_c("_attributes"), ast_empty_tuple);
        }
        if (sp->flags & AST_F_END_DEFAULTS) {
            ntab_put((ntab **)&c->extra, rt_name_c("end_lineno"), rt_val_none());
            ntab_put((ntab **)&c->extra, rt_name_c("end_col_offset"), rt_val_none());
        }
    }

    /* Pass 2: populate _fields, __match_args__, _field_types, and optional None defaults */
    for (int i = 0; i < RT_AST_COUNT; i++) {
        ast_init_fields_for(i);
    }
}

rt_val rt_ast_node_new(int id)
{
    rt_class *c = rt_ast_class(id);
    return rt_val_obj(rt_obj_new(c, sizeof(rt_obj)));
}

void rt_ast_set_field(rt_val node, const char *name, rt_val val)
{
    ntab_put((ntab **)&rt_val_obj_ptr(node)->extra, rt_name_c(name), val);
}

void rt_ast_set_loc(rt_val node, int lineno, int col_offset, int end_lineno, int end_col_offset)
{
    ntab_put((ntab **)&rt_val_obj_ptr(node)->extra, rt_name_c("lineno"), rt_val_int(lineno));
    ntab_put((ntab **)&rt_val_obj_ptr(node)->extra, rt_name_c("col_offset"), rt_val_int(col_offset));
    if (end_lineno >= 0) {
        ntab_put((ntab **)&rt_val_obj_ptr(node)->extra, rt_name_c("end_lineno"), rt_val_int(end_lineno));
    }
    if (end_col_offset >= 0) {
        ntab_put((ntab **)&rt_val_obj_ptr(node)->extra, rt_name_c("end_col_offset"), rt_val_int(end_col_offset));
    }
}

bool rt_ast_is_node(rt_val v)
{
    if (!ast_types_ready) return false;
    return rt_val_is_obj(v) && rt_class_is_subclass(rt_val_obj_ptr(v)->cls, &rt_nc__ast_AST);
}

static void nm_build__ast(rt_obj *m)
{
    rt_ast_init_types();
    nm_set(m, "PyCF_ONLY_AST", rt_val_int(0x0400));
    nm_set(m, "PyCF_TYPE_COMMENTS", rt_val_int(0x1000));
    nm_set(m, "PyCF_ALLOW_TOP_LEVEL_AWAIT", rt_val_int(0x2000));
    nm_set(m, "PyCF_OPTIMIZED_AST", rt_val_int(0x8400));
    nm_set(m, "_is_abstract", rt_val_func(&ast_fn_is_abstract));
    for (int i = 0; i < RT_AST_COUNT; i++) {
        nm_set(m, ast_specs[i].name, rt_val_class(ast_cls_raw(i)));
    }
}

void rt_reg_mod__ast(void)
{
    rt_native_register("_ast", nm_build__ast);
}
