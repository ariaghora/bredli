package main

// ===========================================================================================================
// Class-body names (F10, scope item 1).
//
// A class body runs in its own namespace: a name that the body bound earlier is visible to the statements that follow it in the body
// (`_randbelow = _randbelow_with_getrandbits`, `DOUBLE = LIMIT * 2`), but not inside the methods, lambdas and comprehensions of the body
// (they look at the enclosing function or module). canopy moves a class-body assignment behind the class as the statement `C.x = v`
// (parser.odin, p_class_attrs), so a read of a name that the body bound before is rewritten to the class attribute `C.name`. The names
// that the body binds later, or never, keep reading the enclosing scope, which is what CPython does as well.
//
// The rewrite follows CPython's scoping rules: it enters the expressions that run in the class namespace (operands, call arguments,
// subscripts, displays, the defaults of a lambda and the first iterable of a comprehension) and stops at the body of a lambda and at
// the element, conditions and later iterables of a comprehension, which are functions of their own.
// ===========================================================================================================

// A default value that is not a constant is evaluated once, before the class statement, as a hidden module-level assignment (callbind_defaults.odin).
// CPython evaluates it in the class namespace, so a default that reads a name the body bound before the def would read the module name instead: a
// compile error, because an exact match is not feasible with a module-level evaluation.
p_check_class_defaults :: proc(body: []u32) {
	for h in p_hoisted {
		hn := nodes[h]
		if (hn.kind != .Assign && hn.kind != .Ann_Assign) || nodes[hn.a].kind != .Name || !name_is_hidden_default(nodes[hn.a].a) {
			continue
		}
		value := hn.b if hn.kind == .Assign else hn.c
		for s in body {
			sn := nodes[s]
			if sn.pos >= hn.pos {
				break
			}
			names: [dynamic]u32
			names.allocator = context.temp_allocator
			#partial switch sn.kind {
			case .Func_Def:
				append(&names, sn.a)
			case .Assign:
				if nodes[sn.a].kind == .Name {
					append(&names, nodes[sn.a].a)
				}
				for t in list_get(sn.c) {
					if nodes[t].kind == .Name {
						append(&names, nodes[t].a)
					}
				}
			case .Ann_Assign:
				if sn.c != 0 && nodes[sn.a].kind == .Name {
					append(&names, nodes[sn.a].a)
				}
			}
			for name in names {
				if ck_mentions(value, name, false) {
					p_failf(hn.pos, "a default value that is not a constant reads the class-body name '%s': CPython evaluates it in the class namespace, canopy evaluates it at module level", intern_get(name))
				}
			}
		}
	}
}

cb_is_bound :: proc(bound: []u32, name: u32) -> bool {
	for b in bound {
		if b == name {
			return true
		}
	}
	return false
}

// Rewrites, in place, every Name node of the expression `e` that reads a name in `bound` into the attribute read `<cls>.<name>`.
cb_rewrite :: proc(e: u32, bound: []u32, cls: u32) {
	if e == 0 || len(bound) == 0 {
		return
	}
	nd := nodes[e]
	#partial switch nd.kind {
	case .Name:
		if cb_is_bound(bound, nd.a) {
			obj := p_mk(.Name, nd.pos, cls)
			nodes[e] = Node{kind = .Attribute, pos = nd.pos, a = obj, b = nd.a}
		}
	case .Unary, .Attribute, .Starred:
		cb_rewrite(nd.a, bound, cls)
	case .Binary, .Bool_Op, .Subscript:
		cb_rewrite(nd.a, bound, cls)
		cb_rewrite(nd.b, bound, cls)
	case .Compare:
		cb_rewrite(nd.a, bound, cls)
		words := list_get(nd.b)
		for i := 1; i < len(words); i += 2 {
			cb_rewrite(words[i], bound, cls)
		}
	case .If_Exp, .Slice:
		cb_rewrite(nd.a, bound, cls)
		cb_rewrite(nd.b, bound, cls)
		cb_rewrite(nd.c, bound, cls)
	case .Call:
		cb_rewrite(nd.a, bound, cls)
		for arg in list_get(nd.b) {
			cb_rewrite(arg, bound, cls)
		}
		kws := list_get(nd.c)
		for i := 1; i < len(kws); i += 2 {
			cb_rewrite(kws[i], bound, cls)
		}
	case .List_Display, .Tuple_Display, .Set_Display, .Dict_Display:
		for item in list_get(nd.a) {
			cb_rewrite(item, bound, cls)
		}
	case .List_Comp, .Gen_Exp:
		clauses := list_get(nd.b)
		if len(clauses) > 0 {
			cb_rewrite(nodes[clauses[0]].b, bound, cls) // only the first iterable runs in the class namespace
		}
	case .Lambda:
		params := list_get(nd.a)
		for k := 0; k + 2 < len(params); k += 3 {
			_, dflt := param_split(params[k + 1])
			cb_rewrite(dflt, bound, cls)
		}
	}
}
