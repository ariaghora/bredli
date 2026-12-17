package main

import "core:fmt"

// Milestone 3, item 4: f-strings and format().
//
// The parser (src/fstring_parse.odin) turns an f-string into plain nodes: the literal pieces are Str_Lit, every replacement field
// `{expr!c:spec}` is a call of the hidden builtin `<format>(expr, spec, conv)` (a name no program can write), and the pieces are
// joined with `+`. `spec` is a str expression (a Str_Lit, or the same kind of join when the spec has nested fields) and `conv` an
// Int_Lit: 0 none, 1 `!r`, 2 `!s`, 3 `!a`. The user builtin `format(value, spec)` is the same builtin with 1 or 2 arguments.
// The result is always a str; the work is rt_val_format (runtime/rt_format.inc).

ck_format_call :: proc(nd: Node, name: string) -> Type_Id {
	hidden := name == "<format>"
	args := ck_args(nd, name, 3 if hidden else 1, 3 if hidden else 2)
	ck_expr_view(args[0], true)
	if len(args) > 1 {
		st := ck_expr(args[1], false)
		if st != TY_INVALID && st != TY_STR && types[st].kind != .Value {
			return ck_terr(nodes[args[1]].pos, "format() argument 2 must be str (got %s)", type_name(st))
		}
	}
	if hidden {
		ck_expr(args[2], false)
	}
	return TY_STR
}

em_format_call :: proc(n: Node) -> string {
	args := list_get(n.b)
	val := em_lower(args[0])
	vt := nodes[args[0]].type
	conv := 0
	if len(args) > 2 {
		conv = int(node_i64(nodes[args[2]]))
	}
	spec_node := u32(0)
	if len(args) > 1 {
		spec_node = args[1]
	}
	spec_empty := spec_node == 0 || (nodes[spec_node].kind == .Str_Lit && intern_get(nodes[spec_node].a) == "")
	spec := "RT_STR(\"\")"
	if !spec_empty {
		sv := em_lower(spec_node)
		spec = sv if types[nodes[spec_node].type].kind == .Str else em_unbox(sv, TY_STR)
	}
	kind := types[vt].kind
	switch conv {
	case 1:
		#partial switch kind {
		case .Str:
			val = em_temp(TY_STR, fmt.tprintf("rt_str_repr(%s)", val))
		case .Int, .Float, .Bool, .None, .Num:
			val = em_to_str(val, vt) // repr and str agree for these
		case:
			val = em_temp(TY_STR, fmt.tprintf("rt_val_repr(%s)", em_box(val, vt)))
		}
		vt = TY_STR
	case 2:
		val = em_to_str(val, vt)
		vt = TY_STR
	case 3:
		if kind == .Str {
			val = em_temp(TY_STR, fmt.tprintf("rt_str_ascii(%s)", val))
		} else {
			val = em_temp(TY_STR, fmt.tprintf("rt_val_ascii(%s)", em_box(val, vt)))
		}
		vt = TY_STR
	}
	kind = types[vt].kind
	// An empty spec is str(x) for every type but an instance (it may define __format__) and a Value (it may hold one).
	if spec_empty && kind != .Value && kind != .Instance {
		return em_to_str(val, vt)
	}
	#partial switch kind {
	case .Str:
		return em_temp(TY_STR, fmt.tprintf("rt_fmt_str(%s, %s)", val, spec))
	case .Int:
		return em_temp(TY_STR, fmt.tprintf("rt_fmt_int(%s, %s)", val, spec))
	case .Float:
		return em_temp(TY_STR, fmt.tprintf("rt_fmt_float(%s, %s)", val, spec))
	}
	return em_temp(TY_STR, fmt.tprintf("rt_val_format(%s, %s)", em_box(val, vt), spec))
}
