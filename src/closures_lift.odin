package main

import "core:fmt"

// ===========================================================================================================
// Constructs that closures.odin cannot see as scopes (F8): a comprehension whose lambdas use its variable, and a lambda at module level
// that holds another lambda. A tree rewrite that runs before the closure conversion turns each into the nested def CPython makes of it:
//
//     [lambda: i for i in xs]          ==>    def __canopy_lcN(__canopy_it):  (placed before the statement that holds the comprehension)
//                                                 __canopy_lcr = []
//                                                 for i in __canopy_it:
//                                                     __canopy_lcr += [lambda: i]
//                                                 return __canopy_lcr
//                                             __canopy_lcN(xs)                (the first iterable is evaluated in the enclosing scope)
//
//     adder = lambda x: lambda y: x + y   ==>   def __canopy_lamN(x): return lambda y: x + y     adder = __canopy_lamN
//
// The closure conversion then sees ordinary nested functions: the comprehension variable is a local of the lifted def, which a lambda
// captures in a cell like the loop variable of a `for` (every lambda sees the last value, as in CPython). Set and dict comprehensions use
// `|= {e}` and `[k] = v`. A comprehension with an assignment expression is left alone (CPython binds that name in the enclosing scope), and
// so is a comprehension in the body of a lambda or in a class body. The lifted def is named `<listcomp>` / `<setcomp>` / `<dictcomp>` in
// __qualname__ (CPython before 3.12 does the same).
// ===========================================================================================================

@(thread_local) cv_lc_counter: int
@(thread_local) cv_lc_depth:   int // 0 outside every def: a lambda here has no enclosing function

// The direct sub-expressions of an expression (the parts of a comprehension and the defaults and body of a lambda included).
cv_children :: proc(n: u32, out: ^[dynamic]u32) {
	nd := nodes[n]
	#partial switch nd.kind {
	case .Unary, .Attribute, .Starred:
		if nd.a != 0 {
			append(out, nd.a)
		}
	case .Binary, .Bool_Op, .Subscript, .Super:
		append(out, nd.a, nd.b)
	case .Compare:
		append(out, nd.a)
		words := list_get(nd.b)
		for i := 1; i < len(words); i += 2 {
			append(out, words[i])
		}
	case .If_Exp, .Slice:
		for x in ([3]u32{nd.a, nd.b, nd.c}) {
			if x != 0 {
				append(out, x)
			}
		}
	case .Call:
		append(out, nd.a)
		append(out, ..list_get(nd.b))
		kws := list_get(nd.c)
		for i := 1; i < len(kws); i += 2 {
			append(out, kws[i])
		}
	case .List_Display, .Tuple_Display, .Set_Display, .Dict_Display:
		append(out, ..list_get(nd.a))
	case .List_Comp, .Gen_Exp:
		append(out, nd.a)
		for cl in list_get(nd.b) {
			cf := nodes[cl]
			append(out, cf.b)
			append(out, ..list_get(cf.c))
		}
	case .Lambda:
		params := list_get(nd.a)
		for k := 0; k + 2 < len(params); k += 3 {
			_, dflt := param_split(params[k + 1])
			if dflt != 0 {
				append(out, dflt)
			}
		}
		append(out, nd.b)
	case .Walrus:
		append(out, nd.b)
	}
}

// Does the expression contain a node of this kind?
cv_lc_has :: proc(e: u32, kind: Node_Kind) -> bool {
	if e == 0 {
		return false
	}
	if nodes[e].kind == kind {
		return true
	}
	kids := make([dynamic]u32, 0, 4, context.temp_allocator)
	cv_children(e, &kids)
	for k in kids {
		if cv_lc_has(k, kind) {
			return true
		}
	}
	return false
}

// Every name the expression reads or writes (an over-approximation of what a lambda uses).
cv_lc_names :: proc(e: u32, names: ^map[u32]bool) {
	if e == 0 {
		return
	}
	if nodes[e].kind == .Name {
		names[nodes[e].a] = true
	}
	kids := make([dynamic]u32, 0, 4, context.temp_allocator)
	cv_children(e, &kids)
	for k in kids {
		cv_lc_names(k, names)
	}
}

cv_lc_target_names :: proc(t: u32, names: ^map[u32]bool) {
	tn := nodes[t]
	#partial switch tn.kind {
	case .Name:
		names[tn.a] = true
	case .Tuple_Display, .List_Display:
		for e in list_get(tn.a) {
			cv_lc_target_names(e, names)
		}
	case .Starred:
		cv_lc_target_names(tn.a, names)
	}
}

// Is there, in the part of a comprehension that runs in its own scope, a lambda that uses one of its variables, or a comprehension that
// will be lifted (which then has to nest inside this one)?
cv_lc_scan :: proc(e: u32, targets: ^map[u32]bool) -> bool {
	if e == 0 {
		return false
	}
	nd := nodes[e]
	#partial switch nd.kind {
	case .Lambda:
		used := make(map[u32]bool, 8, context.temp_allocator)
		cv_lc_names(nd.b, &used)
		for t in targets {
			if used[t] {
				return true
			}
		}
	case .List_Comp:
		if cv_lc_needs_lift(e) {
			return true
		}
	}
	kids := make([dynamic]u32, 0, 4, context.temp_allocator)
	cv_children(e, &kids)
	for k in kids {
		if cv_lc_scan(k, targets) {
			return true
		}
	}
	return false
}

cv_lc_needs_lift :: proc(comp: u32) -> bool {
	nd := nodes[comp]
	if nd.kind != .List_Comp || cv_lc_has(comp, .Walrus) {
		return false
	}
	targets := make(map[u32]bool, 4, context.temp_allocator)
	clauses := list_get(nd.b)
	for cl in clauses {
		cv_lc_target_names(nodes[cl].a, &targets)
	}
	if cv_lc_scan(nd.a, &targets) {
		return true
	}
	for cl, i in clauses {
		cf := nodes[cl]
		if i > 0 && cv_lc_scan(cf.b, &targets) {
			return true
		}
		for cond in list_get(cf.c) {
			if cv_lc_scan(cond, &targets) {
				return true
			}
		}
	}
	return false
}

cv_lc_set_base :: proc(name: u32, text: string) {
	if deco_base == nil {
		deco_base = make(map[u32]string)
		deco_owner = make(map[u32]string)
	}
	deco_base[name] = text
}

// The comprehension `n` becomes a call of a def that is added to `pre` (it goes before the statement that holds the comprehension).
cv_lc_lift :: proc(n: u32, pre: ^[dynamic]u32) {
	nd := nodes[n]
	pos := nd.pos
	clauses := make([dynamic]u32, 0, 4, context.temp_allocator)
	append(&clauses, ..list_get(nd.b))
	first_iter := nodes[clauses[0]].b
	cv_lc_expr(first_iter, pre) // runs in the enclosing scope
	name := intern(fmt.tprintf("__canopy_lc%d", cv_lc_counter))
	cv_lc_counter += 1
	it_name := intern("__canopy_it")
	// range(...), enumerate(...), zip(...) and reversed(...) are only supported where a loop or a comprehension iterates over them, so
	// the lifted def receives their arguments (evaluated in the enclosing scope, as CPython evaluates the first iterable) and makes the
	// iterable itself
	it_params := make([dynamic]u32, 0, 3, context.temp_allocator)
	it_args := make([dynamic]u32, 0, 2, context.temp_allocator)
	first_it: u32
	fn := nodes[first_iter]
	direct := true
	if fn.kind == .Call && nodes[fn.a].kind == .Name && len(list_get(fn.c)) == 0 && len(list_get(fn.b)) > 0 {
		cname := intern_get(nodes[fn.a].a)
		if cname == "range" || cname == "enumerate" || cname == "zip" || cname == "reversed" {
			direct = false
			for a in list_get(fn.b) {
				if nodes[a].kind == .Starred {
					direct = true
				}
			}
			if !direct {
				pnames := make([dynamic]u32, 0, 2, context.temp_allocator)
				for a, j in list_get(fn.b) {
					pn := intern(fmt.tprintf("__canopy_it%d", j))
					append(&pnames, p_mk(.Name, pos, pn))
					append(&it_params, pn, 0, 0)
					append(&it_args, a)
				}
				first_it = cv_call(pos, cname, ..pnames[:])
			}
		}
	}
	if direct {
		append(&it_params, it_name, 0, 0)
		append(&it_args, first_iter)
		first_it = p_mk(.Name, pos, it_name)
	}
	res_name := intern("__canopy_lcr")
	elt := nd.a
	inner: u32
	base: string
	switch nd.c {
	case 1:
		base = "<setcomp>"
		inner = node_add(Node{kind = .Aug_Assign, op = .Bit_Or, pos = pos, a = p_mk(.Name, pos, res_name), b = p_mk(.Set_Display, pos, list_add([]u32{elt}))})
	case 2:
		base = "<dictcomp>"
		items := list_get(nodes[elt].a)
		k, v := items[0], items[1]
		inner = node_add(Node{kind = .Assign, pos = pos, a = p_mk(.Subscript, pos, p_mk(.Name, pos, res_name), k), b = v})
	case:
		base = "<listcomp>"
		inner = node_add(Node{kind = .Aug_Assign, op = .Add, pos = pos, a = p_mk(.Name, pos, res_name), b = p_mk(.List_Display, pos, list_add([]u32{elt}))})
	}
	body := list_add([]u32{inner})
	for i := len(clauses) - 1; i >= 0; i -= 1 {
		cf := nodes[clauses[i]]
		conds := make([dynamic]u32, 0, 2, context.temp_allocator)
		append(&conds, ..list_get(cf.c))
		for j := len(conds) - 1; j >= 0; j -= 1 {
			cond_if := node_add(Node{kind = .If, pos = pos, a = conds[j], b = body})
			body = list_add([]u32{cond_if})
		}
		iter := cf.b if i > 0 else first_it
		loop := node_add(Node{kind = .For, pos = pos, a = cf.a, b = iter, c = body})
		body = list_add([]u32{loop})
	}
	init_value: u32
	switch nd.c {
	case 1:
		init_value = cv_call(pos, "set")
	case 2:
		init_value = p_mk(.Dict_Display, pos, 0)
	case:
		init_value = p_mk(.List_Display, pos, 0)
	}
	init := node_add(Node{kind = .Assign, pos = pos, a = p_mk(.Name, pos, res_name), b = init_value})
	ret := p_mk(.Return, pos, p_mk(.Name, pos, res_name))
	stmts := make([dynamic]u32, 0, 4, context.temp_allocator)
	append(&stmts, init)
	append(&stmts, ..list_get(body))
	append(&stmts, ret)
	def := node_add(Node{kind = .Func_Def, pos = pos, a = name, b = list_add(it_params[:]), c = list_add(stmts[:])})
	cv_lc_set_base(name, base)
	cv_lc_depth += 1
	newbody := cv_lc_body(nodes[def].c)
	cv_lc_depth -= 1
	nodes[def].c = newbody
	append(pre, def)
	call := cv_call(pos, intern_get(name), ..it_args[:])
	nodes[n] = nodes[call]
}

cv_lc_lift_lambda :: proc(n: u32, pre: ^[dynamic]u32, dyn: bool) {
	nd := nodes[n]
	name := intern(fmt.tprintf("__canopy_lam%d", cv_lc_counter))
	cv_lc_counter += 1
	ret := p_mk(.Return, nd.pos, nd.b)
	params := nd.a
	dflts: [dynamic]u32
	if dyn {
		// a default that is not a constant is evaluated each time the lambda expression runs, so the def takes it from the closure's
		// defaults tuple and the expression becomes a call that makes the closure (as the defs in the blocks of a module do)
		newparams: [dynamic]u32
		newparams, dflts = cv_lift_params(list_get(nd.a), nd.pos, false)
		params = list_add(newparams[:])
	}
	def := node_add(Node{kind = .Func_Def, pos = nd.pos, a = name, b = params, c = list_add([]u32{ret})})
	cv_lc_set_base(name, "<lambda>")
	cv_lc_depth += 1
	newbody := cv_lc_body(nodes[def].c)
	cv_lc_depth -= 1
	nodes[def].c = newbody
	append(pre, def)
	if dyn {
		empty_env := p_mk(.Tuple_Display, nd.pos)
		defaults := p_mk(.Tuple_Display, nd.pos, cv_list(dflts[:]))
		call := cv_call(nd.pos, "__canopy_closure", p_mk(.Name, nd.pos, name), empty_env, defaults, cv_str(nd.pos, "<lambda>"))
		nodes[n] = nodes[call]
		return
	}
	ref := p_mk(.Name, nd.pos, name)
	nodes[n] = nodes[ref]
}

cv_lc_expr :: proc(e: u32, pre: ^[dynamic]u32) {
	if e == 0 {
		return
	}
	nd := nodes[e]
	#partial switch nd.kind {
	case .List_Comp:
		if cv_lc_needs_lift(e) {
			cv_lc_lift(e, pre)
			return
		}
	case .Lambda:
		params := list_get(nd.a)
		dyn := false
		for k := 0; k + 2 < len(params); k += 3 {
			_, dflt := param_split(params[k + 1])
			cv_lc_expr(dflt, pre)
			if dflt != 0 && !p_default_is_const(dflt) && !(nodes[dflt].kind == .Name && name_is_hidden_default(nodes[dflt].a)) {
				dyn = true
			}
		}
		if cv_lc_depth == 0 && (dyn || cv_lc_has(nd.b, .Lambda)) {
			cv_lc_lift_lambda(e, pre, dyn)
		}
		return // a comprehension in the body of a lambda stays where it is
	}
	kids := make([dynamic]u32, 0, 4, context.temp_allocator)
	cv_children(e, &kids)
	for k in kids {
		cv_lc_expr(k, pre)
	}
}

cv_lc_block :: proc(ref: u32, pre: ^[dynamic]u32) {
	for s in list_get(ref) {
		cv_lc_stmt(s, pre)
	}
}

// The statement `s`: its expressions and its nested blocks. The defs to put before the enclosing top-level statement go to `pre`.
cv_lc_stmt :: proc(s: u32, pre: ^[dynamic]u32) {
	nd := nodes[s]
	#partial switch nd.kind {
	case .Expr_Stmt, .Return:
		cv_lc_expr(nd.a, pre)
	case .Assign:
		cv_lc_expr(nd.b, pre)
		cv_lc_expr(nd.a, pre)
		for t in list_get(nd.c) {
			cv_lc_expr(t, pre)
		}
	case .Ann_Assign:
		cv_lc_expr(nd.c, pre)
	case .Aug_Assign:
		cv_lc_expr(nd.b, pre)
		cv_lc_expr(nd.a, pre)
	case .If:
		cv_lc_expr(nd.a, pre)
		cv_lc_block(nd.b, pre)
		cv_lc_block(nd.c, pre)
	case .While:
		cv_lc_expr(nd.a, pre)
		cv_lc_block(nd.b, pre)
	case .For:
		cv_lc_expr(nd.b, pre)
		cv_lc_block(nd.c, pre)
	case .Raise, .Assert:
		cv_lc_expr(nd.a, pre)
		cv_lc_expr(nd.b, pre)
	case .Del:
		for t in list_get(nd.a) {
			cv_lc_expr(t, pre)
		}
	case .Try:
		cv_lc_block(nd.a, pre)
		for h in list_get(nd.b) {
			cv_lc_expr(nodes[h].a, pre)
			cv_lc_block(nodes[h].c, pre)
		}
		cv_lc_block(nd.c, pre)
		cv_lc_block(nd.d, pre)
	case .Func_Def:
		params := list_get(nd.b)
		for k := 0; k + 2 < len(params); k += 3 {
			_, dflt := param_split(params[k + 1])
			cv_lc_expr(dflt, pre)
		}
		cv_lc_depth += 1
		newbody := cv_lc_body(nd.c)
		cv_lc_depth -= 1
		nodes[s].c = newbody
	}
}

// The statements of a def body: the defs made for the comprehensions of a statement go in front of it.
cv_lc_body :: proc(ref: u32) -> u32 {
	stmts := list_get(ref)
	out := make([dynamic]u32, 0, len(stmts) + 2, context.temp_allocator)
	changed := false
	for s in stmts {
		pre := make([dynamic]u32, 0, 2, context.temp_allocator)
		cv_lc_stmt(s, &pre)
		if len(pre) > 0 {
			changed = true
			append(&out, ..pre[:])
		}
		append(&out, s)
	}
	if !changed {
		return ref
	}
	return list_add(out[:])
}

// The pre-pass over a whole module: the statements of the module, the bodies of its defs and the methods of its classes.
cv_lc_module :: proc() {
	cv_lc_depth = 0
	old := list_get(nodes[module_root].a)
	out := make([dynamic]u32, 0, len(old) + 4)
	for s in old {
		pre := make([dynamic]u32, 0, 2, context.temp_allocator)
		#partial switch nodes[s].kind {
		case .Class_Def:
			for m in list_get(nodes[s].b) {
				if nodes[m].kind == .Func_Def {
					cv_lc_stmt(m, &pre)
				}
			}
		case:
			cv_lc_stmt(s, &pre)
		}
		append(&out, ..pre[:])
		append(&out, s)
	}
	nodes[module_root].a = list_add(out[:])
}
