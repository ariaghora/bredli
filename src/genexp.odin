package main

// Generator expressions (docs/DESIGN.md "Generator expressions").
//
// canopy has no generator objects yet (F9). A generator expression is accepted only as the sole argument of a consumer, and the compiler
// FUSES its loops into the consumer: the item is produced, then consumed, before the next one is produced, so side effects and exceptions
// interleave exactly as in CPython and nothing is built that the consumer does not need.
//
//   sum / min / max   a reduction: the loops step an accumulator (rt_sum_acc, rt_minmax_acc), memory stays constant
//   set / frozenset   each item is hashed and added as it arrives (an unhashable item raises before the next item is produced)
//   list / tuple / sorted   build the whole collection anyway, so the eager comprehension loop is already item by item (em_comprehension)
//
// The outermost iterable is evaluated first, when the generator is created, and everything else lazily: em_comp_loops opens the first
// loop (which evaluates its iterable) before any condition or element code. Anything else (a generator expression that is stored, returned,
// passed to a user function, or given to another consumer) is a compile error until real generator objects exist.

import "core:fmt"

// Open the fused loops of generator expression `g`: enter its frame, open the loops and evaluate the element. The caller emits what
// consumes the element and then calls emg_close with the returned loop count.
emg_open :: proc(g: Node) -> (depth: int, elem: string, elem_type: Type_Id) {
	em_ln("rt_enter();")
	depth = em_comp_loops(g)
	elem = em_lower(g.a)
	elem_type = nodes[g.a].type
	return
}

emg_close :: proc(depth: int) {
	for _ in 0 ..< depth {
		em_loop_close()
	}
	em_ln("rt_leave();")
}

// An accumulator variable of C type `ctype`, declared at this point (it lives in memory: its address is passed, so it is never volatile).
emg_acc :: proc(ctype: string) -> string {
	em_tmp += 1
	name := fmt.tprintf("t%d", em_tmp)
	em_ln(ctype, " ", name, ";")
	return name
}

// sum(generator expression)
emg_sum :: proc(n: Node, g: Node) -> string {
	acc := emg_acc("rt_sum_acc")
	em_ln("rt_sum_init(&", acc, ");")
	depth, e, t := emg_open(g)
	if types[t].kind == .Int {
		em_ln("rt_sum_step_int(&", acc, ", ", e, ");")
	} else {
		em_ln("rt_sum_step(&", acc, ", ", em_box(e, t), ");")
	}
	emg_close(depth)
	r := em_temp(TY_VALUE, fmt.tprintf("rt_sum_done(&%s)", acc))
	return em_coerce_atom(r, TY_VALUE, n.type, n.pos)
}

// min / max(generator expression, key=..., default=...). The checker only lets key= and default= be a name, a lambda or a literal
// (ck_gen_key_default), so evaluating them before the loops starts is not observable.
emg_minmax :: proc(n: Node, g: Node) -> string {
	is_max := "true" if n.builtin == .Max else "false"
	key := "rt_val_none()"
	has_default := "false"
	dflt := "rt_val_none()"
	kws := list_get(n.c)
	for i := 0; i + 1 < len(kws); i += 2 {
		switch intern_get(kws[i]) {
		case "key":
			key = emi_key(kws[i + 1])
			if !em_is_temp(key) {
				key = em_temp(TY_VALUE, key)
			}
		case "default":
			has_default = "true"
			dflt = em_temp(TY_VALUE, em_box(em_lower(kws[i + 1]), nodes[kws[i + 1]].type))
		}
	}
	acc := emg_acc("rt_minmax_acc")
	em_ln("rt_minmax_init(&", acc, ", ", key, ", ", is_max, ");")
	depth, e, t := emg_open(g)
	em_ln("rt_minmax_step(&", acc, ", ", em_box(e, t), ");")
	emg_close(depth)
	r := em_temp(TY_VALUE, fmt.tprintf("rt_minmax_done(&%s, %s, %s)", acc, has_default, dflt))
	return em_coerce_atom(r, TY_VALUE, n.type, n.pos)
}

// any / all(iterable) -> bool: stops at the first item that decides the answer, so the items after it are never produced (CPython does
// not resume the generator either). The loops are left with a goto; a generator expression leaves its frame after the label. Any other
// iterable (a list, a str, a range, enumerate(...), ...) is walked with the same loop a `for` statement uses.
emg_any_all :: proc(n: Node) -> string {
	args := list_get(n.b)
	is_any := n.builtin == .Any
	res := em_temp(TY_BOOL, "false" if is_any else "true")
	em_tmp += 1
	done := fmt.tprintf("any_done%d", em_tmp)
	src := nodes[args[0]]
	depth: int
	e: string
	t: Type_Id
	if src.kind == .Gen_Exp {
		depth, e, t = emg_open(src)
	} else {
		lp := em_loop_open(args[0])
		depth = 1
		e = lp.elem
		t = lp.elem_type
	}
	truth := em_truth(e, t)
	em_ln("if (", truth if is_any else fmt.tprintf("!%s", truth), ") {")
	em_ind += 1
	em_ln(res, " = ", "true" if is_any else "false", ";")
	em_ln("goto ", done, ";")
	em_ind -= 1
	em_ln("}")
	for _ in 0 ..< depth {
		em_loop_close()
	}
	em_ln(done, ":;")
	if src.kind == .Gen_Exp {
		em_ln("rt_leave();")
	}
	return res
}

// set / frozenset(generator expression): each item is added as soon as it is produced.
emg_set :: proc(n: Node, g: Node) -> string {
	res := em_temp(TY_SET, fmt.tprintf("rt_set_empty(%d)", 1 if n.builtin == .Frozenset else 0))
	depth, e, t := emg_open(g)
	em_ln("rt_set_add(rt_val_set_ptr(", res, "), ", em_box(e, t), ");")
	emg_close(depth)
	return res
}

// Checker: key= and default= of min / max over a generator expression must be a name, a lambda or a literal (with an optional unary
// minus): such an expression has no side effect, so evaluating it before the generator's first item matches CPython's order (outermost
// iterable, then key, then default, then the items). Anything else is rejected rather than evaluated in a different order.
ck_gen_key_default :: proc(name: string, kw_nodes: [2]u32) {
	for k in kw_nodes {
		if k == 0 {
			continue
		}
		nd := nodes[k]
		simple := false
		#partial switch nd.kind {
		case .Int_Lit, .Float_Lit, .Str_Lit, .Bool_Lit, .None_Lit, .Name, .Lambda:
			simple = true
		case .Unary:
			inner := nodes[nd.a]
			simple = (nd.op == .Neg || nd.op == .Pos) && (inner.kind == .Int_Lit || inner.kind == .Float_Lit)
		}
		if !simple {
			fatal(nd.pos, "%s() of a generator expression only supports a name, a lambda or a literal for key= and default= (CPython would evaluate any other expression after the generator's first iterable but before its items, which canopy cannot match yet)", name)
		}
	}
}
