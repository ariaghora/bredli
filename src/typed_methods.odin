package main

import "core:fmt"
import "core:strings"

// Typed method calls (milestone 3, item 3). A method call `recv.m(args)` whose receiver has the static type str, list, dict or tuple
// and whose name the runtime implements (runtime/rt_meth.inc) is checked here and emitted as a call of the runtime's name dispatch
// (`rt_str_call_method` for str, `rt_val_call_method` on the boxed container otherwise). The checker stores `Method.Value_Method` in
// the call node and returns the precise static result type of the table below, so the emitter unboxes the result into a plain C
// value (`rt_val_as_str`, `rt_val_as_list`, ...). `list.append`, `dict.keys/values/items` and `str.upper/lower` keep their direct
// entry points (Method.List_Append and friends). Keywords: see tm_kw_params.

Tm_Entry :: struct {
	name:   string,
	result: Type_Id,
}

TM_STR := [?]Tm_Entry {
	{"center", TY_STR}, {"count", TY_INT}, {"endswith", TY_BOOL}, {"expandtabs", TY_STR}, {"find", TY_INT}, {"index", TY_INT},
	{"isascii", TY_BOOL}, {"isspace", TY_BOOL}, {"join", TY_STR}, {"ljust", TY_STR}, {"lstrip", TY_STR}, {"partition", TY_TUPLE},
	{"removeprefix", TY_STR}, {"removesuffix", TY_STR}, {"replace", TY_STR}, {"rfind", TY_INT}, {"rindex", TY_INT}, {"rjust", TY_STR},
	{"rpartition", TY_TUPLE}, {"rsplit", TY_LIST}, {"rstrip", TY_STR}, {"split", TY_LIST}, {"splitlines", TY_LIST},
	{"startswith", TY_BOOL}, {"strip", TY_STR}, {"zfill", TY_STR},
	{"capitalize", TY_STR}, {"casefold", TY_STR}, {"isalnum", TY_BOOL}, {"isalpha", TY_BOOL}, {"isdecimal", TY_BOOL},
	{"isdigit", TY_BOOL}, {"isidentifier", TY_BOOL}, {"islower", TY_BOOL}, {"isnumeric", TY_BOOL}, {"isprintable", TY_BOOL},
	{"istitle", TY_BOOL}, {"isupper", TY_BOOL}, {"swapcase", TY_STR}, {"title", TY_STR},
	{"encode", TY_VALUE}, {"format", TY_STR}, {"maketrans", TY_DICT}, {"translate", TY_STR},
}

TM_LIST := [?]Tm_Entry {
	{"clear", TY_NONE}, {"copy", TY_LIST}, {"count", TY_INT}, {"extend", TY_NONE}, {"index", TY_INT}, {"insert", TY_NONE},
	{"pop", TY_VALUE}, {"remove", TY_NONE}, {"reverse", TY_NONE}, {"sort", TY_NONE},
}

TM_DICT := [?]Tm_Entry {
	{"clear", TY_NONE}, {"copy", TY_DICT}, {"fromkeys", TY_DICT}, {"get", TY_VALUE}, {"pop", TY_VALUE}, {"popitem", TY_TUPLE},
	{"setdefault", TY_VALUE}, {"update", TY_NONE},
}

TM_TUPLE := [?]Tm_Entry {
	{"count", TY_INT}, {"index", TY_INT},
}

TM_FLOAT := [?]Tm_Entry {
	{"conjugate", TY_FLOAT}, {"is_integer", TY_BOOL}, {"as_integer_ratio", TY_TUPLE},
}

TM_NUM := [?]Tm_Entry {
	{"conjugate", TY_VALUE}, {"is_integer", TY_BOOL}, {"as_integer_ratio", TY_TUPLE},
}

// Methods that CPython's str has and that this compiler rejects at compile time (the runtime does not implement them).
TM_STR_UNIMPL := [?]string{"format_map"}

TM_KW_SPLIT := [?]string{"sep", "maxsplit"}
TM_KW_KEEPENDS := [?]string{"keepends"}
TM_KW_TABSIZE := [?]string{"tabsize"}
TM_KW_SORT := [?]string{"key", "reverse"}

// The methods of builtin values that the runtime reads as bound-method values (BM_NAMES in runtime/rt_meth.inc): the callee of a call with
// `*xs` or `**d` may name one on a receiver of unknown or builtin static type; the run time finds it, or raises CPython's AttributeError.
TM_BOUND_NAMES := [?]string {
	"__contains__", "__delitem__", "__getitem__", "__len__", "__setitem__",
	"add", "discard", "append", "as_integer_ratio", "bit_count", "bit_length", "center", "clear", "conjugate", "copy", "count", "decode", "endswith", "expandtabs",
	"extend", "fromkeys", "find", "format", "get", "index", "insert", "is_integer", "isascii", "isspace", "items", "join", "keys", "ljust",
	"lower", "lstrip", "partition", "pop", "popitem", "remove", "removeprefix", "removesuffix", "replace", "reverse", "rfind", "rindex",
	"rjust", "rpartition", "rsplit", "rstrip", "setdefault", "sort", "split", "splitlines", "startswith", "strip", "update", "upper",
	"values", "zfill", "capitalize", "casefold", "hex", "isalnum", "isalpha", "isdecimal", "isdigit", "isidentifier", "islower", "isnumeric",
	"isprintable", "istitle", "isupper", "swapcase", "take_bytes", "title", "translate",
	"difference", "difference_update", "encode", "intersection", "intersection_update",
	"isdisjoint", "issubset", "issuperset", "maketrans", "symmetric_difference",
	"symmetric_difference_update", "union",
}

tm_bound_name :: proc(name: string) -> bool {
	for known in TM_BOUND_NAMES {
		if known == name {
			return true
		}
	}
	return false
}

tm_table :: proc(kind: Type_Kind) -> []Tm_Entry {
	#partial switch kind {
	case .Str:
		return TM_STR[:]
	case .List:
		return TM_LIST[:]
	case .Dict:
		return TM_DICT[:]
	case .Tuple:
		return TM_TUPLE[:]
	case .Int, .Bool:
		return TM_INT[:]
	case .Float:
		return TM_FLOAT[:]
	case .Num:
		return TM_NUM[:]
	}
	return nil
}

// The static result type of the implemented method `name` of the receiver kind.
tm_lookup :: proc(kind: Type_Kind, name: string) -> (Type_Id, bool) {
	for entry in tm_table(kind) {
		if entry.name == name {
			return entry.result, true
		}
	}
	return TY_INVALID, false
}

// A method that CPython's type has and that the compiler rejects.
tm_unimpl :: proc(kind: Type_Kind, name: string) -> bool {
	if kind == .Str {
		for known in TM_STR_UNIMPL {
			if known == name {
				return true
			}
		}
	}
	return false
}

// Is `name` a method of some builtin type this file knows (so a call on a receiver of another type is an AttributeError, not an unknown name)?
tm_known_elsewhere :: proc(name: string) -> bool {
	kinds := [?]Type_Kind{.Str, .List, .Dict, .Tuple, .Int}
	for kind in kinds {
		if _, ok := tm_lookup(kind, name); ok || tm_unimpl(kind, name) {
			return true
		}
	}
	return false
}

// Is `name` implemented by the runtime on at least one of str, list, dict, tuple (so it may be called on a receiver of unknown type)?
tm_implemented_anywhere :: proc(name: string) -> bool {
	// the methods of a generator object (runtime/rt_gen.inc); a Value that is not a generator raises AttributeError at run time
	switch name {
	case "send", "throw", "close", "__next__", "__iter__":
		return true
	// the methods of a set / frozenset (rt_set_call_method): a Value that is not a set raises AttributeError at run time
	case "add", "discard", "union", "intersection", "difference", "symmetric_difference", "issubset", "issuperset", "isdisjoint",
	     "update", "intersection_update", "difference_update", "symmetric_difference_update":
		return true
	}
	for known in TM_BYTES_NAMES {
		if known == name {
			return true
		}
	}
	kinds := [?]Type_Kind{.Str, .List, .Dict, .Tuple, .Int}
	for kind in kinds {
		if _, ok := tm_lookup(kind, name); ok {
			return true
		}
	}
	return false
}

// The keyword parameters of a typed method, by position; `kw_only` when they cannot be given positionally (list.sort).
// Methods not listed do not take keywords (nil).
tm_kw_params :: proc(kind: Type_Kind, name: string) -> (params: []string, kw_only: bool) {
	if kind == .Str || kind == .Value {
		switch name {
		case "split", "rsplit":
			return TM_KW_SPLIT[:], false
		case "splitlines":
			return TM_KW_KEEPENDS[:], false
		case "encode", "decode":
			return TM_KW_CODEC[:], false
		case "hex":
			return TM_KW_HEX[:], false
		case "to_bytes":
			return TM_KW_TOBYTES[:], false
		case "from_bytes":
			return TM_KW_FROMBYTES[:], false
		case "expandtabs":
			return TM_KW_TABSIZE[:], false
		}
	}
	if (kind == .Int || kind == .Bool) && name == "to_bytes" {
		return TM_KW_TOBYTES[:], false
	}
	if (kind == .List || kind == .Value) && name == "sort" {
		return TM_KW_SORT[:], true
	}
	if kind == .Value && name == "translate" {
		return TM_KW_TRANSLATE[:], false
	}
	return nil, false
}

// Checks the arguments of a call of the implemented method `name` of a receiver of type rt and checks the argument expressions.
// Only keyword names, duplicates and list.sort's positional arguments are decided here; the number and types of the other arguments are
// the runtime's TypeError, with CPython's text.
tm_check_args :: proc(n: u32, rt: Type_Id, name: string) {
	nd := nodes[n]
	kind := types[rt].kind
	if kind == .Str && name == "format" {
		// any keyword name is a replacement-field name; only a repeated one is an error (CPython: SyntaxError)
		for arg in list_get(nd.b) {
			ck_expr(arg, false)
		}
		fkws := list_get(nd.c)
		for i := 0; i + 1 < len(fkws); i += 2 {
			for j := 0; j < i; j += 2 {
				if fkws[j] == fkws[i] {
					fatal(nd.pos, "keyword argument repeated: %s", intern_get(fkws[i]))
				}
			}
			ck_expr(fkws[i + 1], false)
		}
		return
	}
	params, kw_only := tm_kw_params(kind, name)
	if kind == .Dict && name == "update" {
		// d.update(m, **kw): any keyword name is an entry; only a repeated one is an error (CPython: SyntaxError). The count of the
		// positional arguments is the runtime's TypeError.
		for arg in list_get(nd.b) {
			ck_expr(arg, false)
		}
		ukws := list_get(nd.c)
		for i := 0; i + 1 < len(ukws); i += 2 {
			for j := 0; j < i; j += 2 {
				if ukws[j] == ukws[i] {
					fatal(nd.pos, "keyword argument repeated: %s", intern_get(ukws[i]))
				}
			}
			ck_expr(ukws[i + 1], false)
		}
		return
	}
	if name == "encode" || name == "decode" {
		ck_codec_method_literals(nd)
	}
	args := list_get(nd.b)
	if kw_only && len(args) > 0 {
		fatal(nd.pos, "%s.%s() takes no positional arguments", ck_pyname(rt), name)
	}
	for arg in args {
		ck_expr(arg, false)
	}
	kws := list_get(nd.c)
	seen := make([]bool, len(params) + 1, context.temp_allocator)
	for i := 0; i + 1 < len(kws); i += 2 {
		kw := intern_get(kws[i])
		idx := -1
		for p, k in params {
			if p == kw {
				idx = k
			}
		}
		if idx < 0 {
			fatal(nd.pos, "%s.%s() got an unexpected keyword argument '%s'", ck_pyname(rt), name, kw)
		}
		if seen[idx] || (!kw_only && idx < len(args)) {
			fatal(nd.pos, "%s.%s() got multiple values for argument '%s'", ck_pyname(rt), name, kw)
		}
		seen[idx] = true
		ck_expr(kws[i + 1], false)
	}
}

// Emits the call of an implemented method on a receiver of static type str, list, dict or tuple. `atoms` are the already lowered
// positional arguments; the keyword values are lowered here, after them (left to right as written).
em_typed_method_call :: proc(n: Node, recv: string, recv_t: Type_Id, atoms: []string) -> string {
	callee := nodes[n.a]
	name := intern_get(callee.b)
	rk := types[recv_t].kind
	args := list_get(n.b)
	kws := list_get(n.c)
	params, _ := tm_kw_params(rk, name)
	kwatoms := make([]string, len(kws) / 2, context.temp_allocator)
	for i := 0; i + 1 < len(kws); i += 2 {
		kwatoms[i / 2] = em_lower(kws[i + 1])
	}
	if rk == .Str && name == "format" {
		fpos := "NULL"
		if len(args) > 0 {
			fboxed := make([]string, len(args), context.temp_allocator)
			for arg, k in args {
				fboxed[k] = em_box(atoms[k], nodes[arg].type)
			}
			fpos = em_array(fboxed)
		}
		fnames, fvals := "NULL", "NULL"
		if len(kws) > 0 {
			nk := len(kws) / 2
			ns := make([]string, nk, context.temp_allocator)
			vs := make([]string, nk, context.temp_allocator)
			for k in 0 ..< nk {
				ns[k] = emf_c_lit(intern_get(kws[2 * k]))
				vs[k] = em_box(kwatoms[k], nodes[kws[2 * k + 1]].type)
			}
			fnames = fmt.tprintf("(const char *const[]){{ %s }}", strings.join(ns, ", ", context.temp_allocator))
			fvals = em_array(vs)
		}
		return em_temp(TY_STR, fmt.tprintf("rt_str_fmt_method(%s, %s, %d, %s, %s, %d)", recv, fpos, len(args), fnames, fvals, len(kws) / 2))
	}
	if rk == .Dict && name == "update" && len(kws) > 0 {
		upos := "NULL"
		if len(args) > 0 {
			uboxed := make([]string, len(args), context.temp_allocator)
			for arg, k in args {
				uboxed[k] = em_box(atoms[k], nodes[arg].type)
			}
			upos = em_array(uboxed)
		}
		nk := len(kws) / 2
		uns := make([]string, nk, context.temp_allocator)
		uvs := make([]string, nk, context.temp_allocator)
		for k in 0 ..< nk {
			uns[k] = emf_c_lit(intern_get(kws[2 * k]))
			uvs[k] = em_box(kwatoms[k], nodes[kws[2 * k + 1]].type)
		}
		unames := fmt.tprintf("(const char *const[]){{ %s }}", strings.join(uns, ", ", context.temp_allocator))
		em_ln("rt_dict_update_kw(", em_box(recv, recv_t), ", ", upos, ", ", fmt.tprintf("%d", len(args)), ", ", unames, ", ", em_array(uvs), ", ", fmt.tprintf("%d", nk), ");")
		return "RT_NONE"
	}
	if (rk == .List || rk == .Value) && name == "sort" {
		key := "rt_val_none()"
		reverse := "rt_val_bool(0)"
		for i := 0; i + 1 < len(kws); i += 2 {
			boxed := em_box(kwatoms[i / 2], nodes[kws[i + 1]].type)
			if intern_get(kws[i]) == "key" {
				key = boxed
			} else {
				reverse = boxed
			}
		}
		if rk == .Value {
			em_ln("rt_val_sort_kw(", recv, ", ", key, ", ", reverse, ");")
		} else {
			em_ln("rt_list_sort_kw(", recv, ", ", key, ", ", reverse, ");")
		}
		return "RT_NONE"
	}
	boxed := make([dynamic]string, context.temp_allocator)
	for arg, k in args {
		append(&boxed, em_box(atoms[k], nodes[arg].type))
	}
	for i := 0; i + 1 < len(kws); i += 2 {
		kw := intern_get(kws[i])
		idx := 0
		for p, k in params {
			if p == kw {
				idx = k
			}
		}
		for len(boxed) <= idx {
			append(&boxed, "rt_val_none()")
		}
		boxed[idx] = em_box(kwatoms[i / 2], nodes[kws[i + 1]].type)
	}
	arr := "NULL"
	if len(boxed) > 0 {
		arr = em_array(boxed[:])
	}
	call: string
	if rk == .Str {
		call = fmt.tprintf("rt_str_call_method_nm(%s, %s, %s, %d)", recv, emc_name(callee.b), arr, len(boxed))
	} else {
		call = fmt.tprintf("rt_val_call_method_ic(%s, %s, %s, %d, %s)", em_box(recv, recv_t), emc_name(callee.b), arr, len(boxed), em_alloc_cic())
	}
	r := em_temp(TY_VALUE, call)
	return em_coerce_atom(r, TY_VALUE, n.type, n.pos)
}
