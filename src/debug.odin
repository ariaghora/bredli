package main

import "core:fmt"

import "core:strings"

// Debug aid behind `canopy file.py --dump-ast`: prints the tree, one node per line:
//   [label: ]Kind details [: type] [[cond]] [builtin=X] @line:col
// Children are indented by two spaces. Lists of statements are introduced by `body:` / `else:` lines.
// Works after the checker too: it then shows types, symbol ids, builtins and the Cond flag.

dump_line_starts: [dynamic]u32

dump_line_col :: proc(pos: u32) -> (line: int, col: int) {
	lo, hi := 0, len(dump_line_starts) - 1
	for lo < hi {
		mid := (lo + hi + 1) / 2
		if dump_line_starts[mid] <= pos {
			lo = mid
		} else {
			hi = mid - 1
		}
	}
	return lo + 1, int(pos - dump_line_starts[lo]) + 1
}

dump_indent :: proc(b: ^strings.Builder, depth: int) {
	for _ in 0 ..< depth {
		strings.write_string(b, "  ")
	}
}

// Source-like text of an annotation / simple expression, for the headers of the dump.
dump_ann_text :: proc(idx: u32) -> string {
	if idx == 0 {
		return "<missing>"
	}
	n := nodes[idx]
	#partial switch n.kind {
	case .Name:
		return intern_get(n.a)
	case .None_Lit:
		return "None"
	case .Str_Lit:
		return fmt.tprintf("%q", intern_get(n.a))
	case .Int_Lit:
		return fmt.tprintf("%d", node_i64(n))
	case .Attribute:
		return fmt.tprintf("%s.%s", dump_ann_text(n.a), intern_get(n.b))
	case .Subscript:
		return fmt.tprintf("%s[%s]", dump_ann_text(n.a), dump_ann_text(n.b))
	case .Tuple_Display:
		parts := make([dynamic]string, 0, 4, context.temp_allocator)
		for item in list_get(n.a) {
			append(&parts, dump_ann_text(item))
		}
		return strings.join(parts[:], ", ", context.temp_allocator)
	case .List_Display:
		return "[...]"
	case .Ellipsis_Lit:
		return "..."
	}
	return "<?>"
}

// The parameter list of a Func_Def / Lambda as a header text; defaults are dumped as children by dump_param_defaults.
dump_params_text :: proc(b: ^strings.Builder, ref: u32) {
	if ref == 0 {
		return
	}
	params := list_get(ref)
	for k := 0; k + 2 < len(params); k += 3 {
		if k > 0 {
			strings.write_string(b, ", ")
		}
		ann, dflt := param_split(params[k + 1])
		fmt.sbprintf(b, "%s", intern_get(params[k]))
		if ann != 0 {
			fmt.sbprintf(b, ": %s", dump_ann_text(ann))
		}
		if dflt != 0 {
			strings.write_string(b, " = ...")
		}
		if params[k + 2] != 0 {
			fmt.sbprintf(b, " sym=%d", params[k + 2])
		}
	}
}

dump_param_defaults :: proc(b: ^strings.Builder, ref: u32, depth: int) {
	if ref == 0 {
		return
	}
	params := list_get(ref)
	for k := 0; k + 2 < len(params); k += 3 {
		_, dflt := param_split(params[k + 1])
		if dflt != 0 {
			dump_node(b, dflt, depth, fmt.tprintf("default %s", intern_get(params[k])))
		}
	}
}

dump_list :: proc(b: ^strings.Builder, ref: u32, depth: int, label: string) {
	if ref == 0 {
		return
	}
	dump_indent(b, depth)
	fmt.sbprintf(b, "%s:\n", label)
	for item in list_get(ref) {
		dump_node(b, item, depth + 1, "")
	}
}

dump_node :: proc(b: ^strings.Builder, idx: u32, depth: int, label: string) {
	n := nodes[idx]
	dump_indent(b, depth)
	if label != "" {
		fmt.sbprintf(b, "%s: ", label)
	}
	fmt.sbprintf(b, "%v", n.kind)
	switch n.kind {
	case .Invalid:
	case .Int_Lit:
		fmt.sbprintf(b, " %d", node_i64(n))
	case .Float_Lit:
		fmt.sbprintf(b, " %.17g (0x%016x)", node_f64(n), node_bits(n))
	case .Str_Lit:
		s := intern_get(n.a)
		fmt.sbprintf(b, " %q", s)
		for c in transmute([]u8)s {
			if c < 0x20 || c > 0x7e || c == '"' || c == '\\' {
				strings.write_string(b, " hex=") // exact bytes, for tests
				for byte in transmute([]u8)s {
					fmt.sbprintf(b, "%02x", byte)
				}
				break
			}
		}
	case .Bool_Lit:
		fmt.sbprintf(b, " %s", "True" if n.a != 0 else "False")
	case .None_Lit:
	case .Name:
		fmt.sbprintf(b, " %s", intern_get(n.a))
		if n.b != 0 {
			fmt.sbprintf(b, " sym=%d", n.b)
		}
	case .Unary, .Binary, .Bool_Op, .Aug_Assign:
		fmt.sbprintf(b, " %v", n.op)
	case .Compare, .If_Exp, .Call, .Module, .Expr_Stmt, .Assign, .Ann_Assign, .If, .While, .For:
	case .Break, .Continue, .Pass, .Return, .Assert:
	case .Ellipsis_Lit:
	case .Starred, .Super:
	case .List_Display, .Tuple_Display, .Dict_Display, .Set_Display, .Subscript, .Slice, .List_Comp, .Gen_Exp, .Comp_For,
	     .Param_Default, .Del, .Try, .Except_Handler, .Raise, .Walrus:
	case .Attribute:
		fmt.sbprintf(b, " .%s", intern_get(n.b))
	case .Lambda:
		strings.write_string(b, " (")
		dump_params_text(b, n.a)
		strings.write_string(b, ")")
		if n.c != 0 {
			fmt.sbprintf(b, " sym=%d", n.c)
		}
	case .Class_Def:
		fmt.sbprintf(b, " %s", intern_get(n.a))
		if n.c != 0 {
			fmt.sbprintf(b, " class=%d", n.c)
		}
	case .Import:
		if n.a != 0 {
			words := list_get(n.a)
			for k := 0; k + 1 < len(words); k += 2 {
				strings.write_string(b, ", " if k > 0 else " ")
				strings.write_string(b, intern_get(words[k]))
				if words[k + 1] != 0 {
					fmt.sbprintf(b, " as %s", intern_get(words[k + 1]))
				}
			}
		}
	case .Import_From:
		strings.write_string(b, " from ")
		for _ in 0 ..< n.b {
			strings.write_byte(b, '.')
		}
		strings.write_string(b, intern_get(n.a))
		strings.write_string(b, " import")
		if n.d != 0 {
			strings.write_string(b, " *")
		} else if n.c != 0 {
			words := list_get(n.c)
			for k := 0; k + 1 < len(words); k += 2 {
				strings.write_string(b, "," if k > 0 else "")
				strings.write_byte(b, ' ')
				strings.write_string(b, intern_get(words[k]))
				if words[k + 1] != 0 {
					fmt.sbprintf(b, " as %s", intern_get(words[k + 1]))
				}
			}
		}
	case .Func_Def:
		fmt.sbprintf(b, " %s(", intern_get(n.a))
		dump_params_text(b, n.b)
		fmt.sbprintf(b, ") -> %s", dump_ann_text(n.d))
		if n.e != 0 {
			fmt.sbprintf(b, " sym=%d", n.e)
		}
	}
	if n.type != 0 {
		fmt.sbprintf(b, " : %s", type_name(n.type))
	}
	if .Cond in n.flags {
		strings.write_string(b, " [cond]")
	}
	if n.builtin != .None {
		fmt.sbprintf(b, " builtin=%v", n.builtin)
	}
	if idx != 0 {
		line, col := dump_line_col(n.pos)
		fmt.sbprintf(b, " @%d:%d", line, col)
	}
	strings.write_byte(b, '\n')

	switch n.kind {
	case .Invalid, .Int_Lit, .Float_Lit, .Str_Lit, .Bool_Lit, .None_Lit, .Name, .Break, .Continue, .Pass, .Import,
	     .Import_From, .Param_Default:
	case .Ellipsis_Lit:
	case .Unary, .Expr_Stmt, .Starred, .Super:
		dump_node(b, n.a, depth + 1, "")
	case .Binary, .Bool_Op, .Walrus:
		dump_node(b, n.a, depth + 1, "")
		dump_node(b, n.b, depth + 1, "")
	case .Assign:
		dump_node(b, n.a, depth + 1, "target")
		dump_node(b, n.b, depth + 1, "value")
		if n.c != 0 {
			for t in list_get(n.c) {
				dump_node(b, t, depth + 1, "target")
			}
		}
	case .Aug_Assign:
		dump_node(b, n.a, depth + 1, "target")
		dump_node(b, n.b, depth + 1, "value")
	case .Compare:
		dump_node(b, n.a, depth + 1, "")
		if n.b != 0 {
			pairs := list_get(n.b)
			for k := 0; k + 1 < len(pairs); k += 2 {
				dump_node(b, pairs[k + 1], depth + 1, fmt.tprintf("%v", Op(pairs[k])))
			}
		}
	case .If_Exp:
		dump_node(b, n.a, depth + 1, "cond")
		dump_node(b, n.b, depth + 1, "then")
		dump_node(b, n.c, depth + 1, "else")
	case .Call:
		dump_node(b, n.a, depth + 1, "callee")
		if n.b != 0 {
			for arg in list_get(n.b) {
				dump_node(b, arg, depth + 1, "arg")
			}
		}
		if n.c != 0 {
			kws := list_get(n.c)
			for k := 0; k + 1 < len(kws); k += 2 {
				dump_node(b, kws[k + 1], depth + 1, fmt.tprintf("kw %s", intern_get(kws[k])))
			}
		}
	case .Module:
		dump_list(b, n.a, depth + 1, "body")
	case .Ann_Assign:
		dump_node(b, n.a, depth + 1, "target")
		dump_node(b, n.b, depth + 1, "annotation")
		if n.c != 0 {
			dump_node(b, n.c, depth + 1, "value")
		}
	case .If:
		dump_node(b, n.a, depth + 1, "cond")
		dump_list(b, n.b, depth + 1, "body")
		dump_list(b, n.c, depth + 1, "else")
	case .While:
		dump_node(b, n.a, depth + 1, "cond")
		dump_list(b, n.b, depth + 1, "body")
	case .For:
		dump_node(b, n.a, depth + 1, "target")
		dump_node(b, n.b, depth + 1, "iter")
		dump_list(b, n.c, depth + 1, "body")
	case .Return:
		if n.a != 0 {
			dump_node(b, n.a, depth + 1, "")
		}
	case .Assert:
		dump_node(b, n.a, depth + 1, "test")
		if n.b != 0 {
			dump_node(b, n.b, depth + 1, "msg")
		}
	case .Try:
		dump_list(b, n.a, depth + 1, "body")
		for h in list_get(n.b) {
			dump_node(b, h, depth + 1, "handler")
		}
		dump_list(b, n.c, depth + 1, "else")
		dump_list(b, n.d, depth + 1, "finally")
	case .Except_Handler:
		if n.a != 0 {
			dump_node(b, n.a, depth + 1, "type")
		}
		dump_list(b, n.c, depth + 1, "body")
	case .Raise:
		if n.a != 0 {
			dump_node(b, n.a, depth + 1, "exception")
		}
		if n.b != 0 {
			dump_node(b, n.b, depth + 1, "cause")
		}
	case .Func_Def:
		dump_param_defaults(b, n.b, depth + 1)
		dump_list(b, n.c, depth + 1, "body")
	case .List_Display, .Tuple_Display, .Set_Display:
		if n.a != 0 {
			for item in list_get(n.a) {
				dump_node(b, item, depth + 1, "")
			}
		}
	case .Dict_Display:
		if n.a != 0 {
			pairs := list_get(n.a)
			for k := 0; k + 1 < len(pairs); k += 2 {
				dump_node(b, pairs[k], depth + 1, "key")
				dump_node(b, pairs[k + 1], depth + 1, "value")
			}
		}
	case .Subscript:
		dump_node(b, n.a, depth + 1, "object")
		dump_node(b, n.b, depth + 1, "index")
	case .Slice:
		if n.a != 0 {
			dump_node(b, n.a, depth + 1, "lower")
		}
		if n.b != 0 {
			dump_node(b, n.b, depth + 1, "upper")
		}
		if n.c != 0 {
			dump_node(b, n.c, depth + 1, "step")
		}
	case .Attribute:
		dump_node(b, n.a, depth + 1, "object")
	case .Lambda:
		dump_param_defaults(b, n.a, depth + 1)
		dump_node(b, n.b, depth + 1, "body")
	case .List_Comp, .Gen_Exp:
		dump_node(b, n.a, depth + 1, "element")
		if n.b != 0 {
			for clause in list_get(n.b) {
				dump_node(b, clause, depth + 1, "")
			}
		}
	case .Comp_For:
		dump_node(b, n.a, depth + 1, "target")
		dump_node(b, n.b, depth + 1, "iter")
		if n.c != 0 {
			for cond in list_get(n.c) {
				dump_node(b, cond, depth + 1, "if")
			}
		}
	case .Class_Def:
		dump_list(b, n.b, depth + 1, "body")
	case .Del:
		if n.a != 0 {
			for t in list_get(n.a) {
				dump_node(b, t, depth + 1, "target")
			}
		}
	}
}

dump_ast :: proc() {
	b := strings.builder_make(context.temp_allocator)
	dump_line_starts = make([dynamic]u32, 0, 64, context.temp_allocator)
	append(&dump_line_starts, 0)
	for c, i in source {
		if c == '\n' {
			append(&dump_line_starts, u32(i + 1))
		}
	}
	dump_node(&b, module_root, 0, "")
	fmt.print(strings.to_string(b))
}
