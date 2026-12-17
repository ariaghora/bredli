package main

import "core:fmt"
import "core:strings"

// Flags of a parameter word (the `c` of its Param_Default node; 0 for a plain positional parameter). The parameter list is ordered:
// positional (positional-only ones first), keyword-only, `*args`, `**kwargs`. The parser gives `*args` the annotation `tuple` and
// `**kwargs` the annotation `dict`.
PF_KWONLY :: u32(1)

PF_VARARGS :: u32(2)

PF_VARKW :: u32(4)

PF_POSONLY :: u32(8)

// A keyword-only parameter of a function that closures.odin lifted: its default is not a constant, so the closure evaluates it where it is made
// (closure_convert, `__canopy_closure`'s defaults tuple, after the positional defaults) and the parameter has no default expression of its own.
// The emitter gives its slot of the rt_sig the value 2 in `kwhasdef` (runtime/rt_obj.inc, rt_closure_new).
PF_CLOSURE_KW :: u32(16)

// The bits the plan words of a bound call carry in their parameter index (see ck_plan): an extra positional argument that goes into the
// `*args` tuple, an extra keyword that goes into the `**kwargs` dict, and the parameters that receive an empty tuple / dict.
PLAN_VAR_ITEM :: u32(1 << 30)

PLAN_KW_ITEM :: u32(1 << 29)

PLAN_EMPTY_TUPLE :: u32(1 << 28)

PLAN_EMPTY_DICT :: u32(1 << 27)

PLAN_FLAGS :: PLAN_VAR_ITEM | PLAN_KW_ITEM | PLAN_EMPTY_TUPLE | PLAN_EMPTY_DICT

param_flags :: proc(word: u32) -> u32 {
	if word != 0 && nodes[word].kind == .Param_Default {
		return nodes[word].c
	}
	return 0
}

/*
Keyword arguments, keyword-only parameters and parameter defaults of user functions, methods and constructors (milestone 3, item 5).

PARAMETER WORDS. The middle word of a parameter triple is 0, an annotation node or a Param_Default node (a = annotation or 0,
  b = default expression or 0, c = 1 for a KEYWORD-ONLY parameter, i.e. one that follows a bare `*`). Keyword-only parameters come last
  in the list. `param_split` still gives (annotation, default); `param_kwonly(word)` tells the flag; `param_npos(params)` is the number of
  positional parameters (the receiver of a method included). A positional default is always followed by positional defaults only.

BINDING (checker). `ck_bind` maps the arguments of a call to the parameters exactly as CPython's initialize_locals does, in its order:
  the positional arguments, then every keyword in written order ("got an unexpected keyword argument 'z'" / "got multiple values for
  argument 'a'"), then "takes N positional arguments but M were given", then the missing positional ones, then the missing keyword-only
  ones. Every failure is a TypeError at RUN time (CPython raises it when the call executes): the checker sets Node_Flag.Bad_Arity on
  the Call and `Call.f` = the interned message; the emitter evaluates the receiver and every argument left to right and then
  `rt_fail("TypeError", message)`, the result being the Value None (the node has type TY_VALUE). The qualified name is `f`, `C.m`,
  `C.__init__`.

PLAN (checker -> emitter). A call that binds gets `Call.f` = a list of pairs `(node, parameter index)` in EVALUATION order: the
  positional arguments, the keyword values in written order, then the defaults of the parameters nobody supplied. The parameter index is
  the index in the Func type of the callee (the receiver of a method is parameter 0, supplied by the emitter). A default is a
  COPY of the default expression made for this call site (`ck_dflt_nodes`, cached per (call node, parameter index) so the nodes do not
  grow with the rounds) and checked in the context of the caller: its Name nodes are ordinary reads there. The emitter lowers the nodes
  in order and converts each atom to the parameter type (`em_bound_atoms`).
*/

// A parameter is keyword-only when it follows a bare `*` or `*args`.
param_kwonly :: proc(word: u32) -> bool {
	return param_flags(word) & PF_KWONLY != 0
}

// `*args` or `**kwargs`
param_special :: proc(word: u32) -> bool {
	return param_flags(word) & (PF_VARARGS | PF_VARKW) != 0
}

// The number of positional parameters of a parameter list (`name, word, symbol` triples): the keyword-only ones, `*args` and `**kwargs` come last.
param_npos :: proc(params: []u32) -> int {
	count := len(params) / 3
	for i in 0 ..< count {
		if param_flags(params[3 * i + 1]) & (PF_KWONLY | PF_VARARGS | PF_VARKW) != 0 {
			return i
		}
	}
	return count
}

Call_Bind :: struct {
	first:     int, // 1 for a method call (parameter 0 is the receiver), else 0
	slot:      []u32, // per parameter: the node that supplies it (an argument, or this call's copy of the default), 0 = none
	dflt:      []bool, // per parameter: slot[j] is a default
	err:       string, // the TypeError text when the call cannot succeed ("" otherwise); temp allocated: intern it
	va, vk:    int, // the index of the `*args` / `**kwargs` parameter, -1 = none
	extra_pos: [dynamic]u32, // the argument nodes that go into `*args`
	extra_kw:  [dynamic]u32, // the keyword value nodes that go into `**kwargs`
}

// The copies of default expressions made for call sites, keyed by (call node, parameter index).
ck_dflt_nodes: map[u64]u32

// "'a'", "'a' and 'b'", "'a', 'b', and 'c'"
bind_name_list :: proc(names: []string) -> string {
	switch len(names) {
	case 1:
		return fmt.tprintf("'%s'", names[0])
	case 2:
		return fmt.tprintf("'%s' and '%s'", names[0], names[1])
	}
	sb: strings.Builder
	strings.builder_init(&sb, context.temp_allocator)
	for name, k in names {
		if k == len(names) - 1 {
			strings.write_string(&sb, fmt.tprintf("and '%s'", name))
		} else {
			strings.write_string(&sb, fmt.tprintf("'%s', ", name))
		}
	}
	return strings.to_string(sb)
}

ck_bind :: proc(call: Node, params: []u32, first: int, qual: string) -> Call_Bind {
	total := len(params) / 3
	npos := param_npos(params)
	nposonly := 0
	va, vk := -1, -1
	named_end := total
	for i in 0 ..< total {
		f := param_flags(params[3 * i + 1])
		if f & PF_POSONLY != 0 {
			nposonly = i + 1
		}
		if f & PF_VARARGS != 0 {
			va = i
			named_end = min(named_end, i)
		}
		if f & PF_VARKW != 0 {
			vk = i
			named_end = min(named_end, i)
		}
	}
	out := Call_Bind{first = first, va = va, vk = vk}
	out.slot = make([]u32, total, context.temp_allocator)
	out.dflt = make([]bool, total, context.temp_allocator)
	out.extra_pos = make([dynamic]u32, 0, 4, context.temp_allocator)
	out.extra_kw = make([dynamic]u32, 0, 4, context.temp_allocator)
	args := list_get(call.b)
	kws := list_get(call.c)
	ndef := 0
	for i in 0 ..< npos {
		_, d := param_split(params[3 * i + 1])
		if d != 0 {
			ndef += 1
		}
	}
	for a, i in args {
		if first + i < npos {
			out.slot[first + i] = a
		} else if va >= 0 {
			append(&out.extra_pos, a)
		}
	}
	for k := 0; k + 1 < len(kws); k += 2 {
		j := -1
		for p in nposonly ..< named_end {
			if params[3 * p] == kws[k] {
				j = p
				break
			}
		}
		if j < 0 {
			if vk >= 0 {
				append(&out.extra_kw, kws[k + 1])
				continue
			}
			hits := make([dynamic]string, 0, 2, context.temp_allocator)
			for k2 := 0; k2 + 1 < len(kws); k2 += 2 {
				for p in 0 ..< nposonly {
					if params[3 * p] == kws[k2] {
						append(&hits, intern_get(kws[k2]))
						break
					}
				}
			}
			if len(hits) > 0 {
				out.err = fmt.tprintf("%s() got some positional-only arguments passed as keyword arguments: '%s'", qual, strings.join(hits[:], ", ", context.temp_allocator))
				return out
			}
			bad := intern_get(kws[k])
			named := make([dynamic]string, 0, total, context.temp_allocator)
			for p in nposonly ..< named_end {
				append(&named, intern_get(params[3 * p]))
			}
			if best, ok := suggest_name(bad, named[:]); ok {
				out.err = fmt.tprintf("%s() got an unexpected keyword argument '%s'. Did you mean '%s'?", qual, bad, best)
			} else {
				out.err = fmt.tprintf("%s() got an unexpected keyword argument '%s'", qual, bad)
			}
			return out
		}
		if j < first || out.slot[j] != 0 {
			out.err = fmt.tprintf("%s() got multiple values for argument '%s'", qual, intern_get(kws[k]))
			return out
		}
		out.slot[j] = kws[k + 1]
	}
	given := len(args) + first
	if given > npos && va < 0 {
		kwonly_given := 0
		for j in npos ..< named_end {
			if out.slot[j] != 0 {
				kwonly_given += 1
			}
		}
		sig: string
		plural: bool
		if ndef > 0 {
			sig = fmt.tprintf("from %d to %d", npos - ndef, npos)
			plural = true
		} else {
			sig = fmt.tprintf("%d", npos)
			plural = npos != 1
		}
		extra := ""
		if kwonly_given > 0 {
			extra = fmt.tprintf(" positional argument%s (and %d keyword-only argument%s)", "s" if given != 1 else "", kwonly_given, "s" if kwonly_given != 1 else "")
		}
		out.err = fmt.tprintf("%s() takes %s positional argument%s but %d%s %s given", qual, sig, "s" if plural else "", given, extra, "was" if given == 1 && kwonly_given == 0 else "were")
		return out
	}
	missing := make([dynamic]string, 0, 4, context.temp_allocator)
	for j in first ..< npos - ndef {
		if out.slot[j] == 0 {
			append(&missing, intern_get(params[3 * j]))
		}
	}
	if len(missing) > 0 {
		out.err = fmt.tprintf("%s() missing %d required positional argument%s: %s", qual, len(missing), "s" if len(missing) != 1 else "", bind_name_list(missing[:]))
		return out
	}
	for j in npos ..< named_end {
		_, d := param_split(params[3 * j + 1])
		if out.slot[j] == 0 && d == 0 {
			append(&missing, intern_get(params[3 * j]))
		}
	}
	if len(missing) > 0 {
		out.err = fmt.tprintf("%s() missing %d required keyword-only argument%s: %s", qual, len(missing), "s" if len(missing) != 1 else "", bind_name_list(missing[:]))
	}
	return out
}

// Is `node` one of `list`?
node_in_list :: proc(list: []u32, node: u32) -> bool {
	for x in list {
		if x == node {
			return true
		}
	}
	return false
}

// Checks the argument expressions of a call in written order (positional, then keyword values). `unknown` is set when one has
// no type yet (an earlier round of the checker has not typed something it depends on).
ck_eval_call_args :: proc(call: Node) -> (types_of: map[u32]Type_Id, unknown: bool) {
	types_of = make(map[u32]Type_Id, 8, context.temp_allocator)
	for arg in list_get(call.b) {
		t := ck_expr(arg, false)
		types_of[arg] = t
		if t == TY_INVALID {
			unknown = true
		}
	}
	kws := list_get(call.c)
	for k := 1; k < len(kws); k += 2 {
		t := ck_expr(kws[k], false)
		types_of[kws[k]] = t
		if t == TY_INVALID {
			unknown = true
		}
	}
	return
}

// Gives every parameter that no argument supplies this call's own copy of its default expression, checked in the caller's context.
ck_bind_defaults :: proc(n: u32, bind: ^Call_Bind, params: []u32, types_of: ^map[u32]Type_Id) {
	for j in 0 ..< len(bind.slot) {
		if bind.slot[j] != 0 {
			continue
		}
		_, d := param_split(params[3 * j + 1])
		if d == 0 {
			continue
		}
		key := u64(n) << 16 | u64(j)
		dn, found := ck_dflt_nodes[key]
		if !found {
			dn = ck_copy_node(d)
			ck_dflt_nodes[key] = dn
		}
		types_of[dn] = ck_expr(dn, false)
		bind.slot[j] = dn
		bind.dflt[j] = true
	}
}

// The plan list of a bound call (see the contract above): pairs `node, parameter index` in evaluation order. An argument that goes into
// `*args` / `**kwargs` has PLAN_VAR_ITEM / PLAN_KW_ITEM in its index word (the parameter index is the rest); a parameter that receives
// no extra argument gets the pair `0, index | PLAN_EMPTY_TUPLE` / `PLAN_EMPTY_DICT`.
ck_plan :: proc(call: Node, bind: Call_Bind) -> u32 {
	words := make([dynamic]u32, 0, 16, context.temp_allocator)
	for a, i in list_get(call.b) {
		if node_in_list(bind.extra_pos[:], a) {
			append(&words, a, u32(bind.va) | PLAN_VAR_ITEM)
		} else {
			append(&words, a, u32(bind.first + i))
		}
	}
	kws := list_get(call.c)
	for k := 1; k < len(kws); k += 2 {
		if node_in_list(bind.extra_kw[:], kws[k]) {
			append(&words, kws[k], u32(bind.vk) | PLAN_KW_ITEM)
			continue
		}
		for j in 0 ..< len(bind.slot) {
			if bind.slot[j] == kws[k] && !bind.dflt[j] {
				append(&words, kws[k], u32(j))
				break
			}
		}
	}
	for j in 0 ..< len(bind.slot) {
		if bind.dflt[j] {
			append(&words, bind.slot[j], u32(j))
		}
	}
	if bind.va >= 0 && len(bind.extra_pos) == 0 {
		append(&words, 0, u32(bind.va) | PLAN_EMPTY_TUPLE)
	}
	if bind.vk >= 0 && len(bind.extra_kw) == 0 {
		append(&words, 0, u32(bind.vk) | PLAN_EMPTY_DICT)
	}
	return list_add(words[:])
}

// ---- emitter ----

em_bound_atoms :: proc(n: Node, ptypes: []u32) -> []string {
	pairs := list_get(n.f)
	raw := make([]string, len(pairs) / 2, context.temp_allocator)
	for k := 0; k + 1 < len(pairs); k += 2 {
		if pairs[k] != 0 {
			raw[k / 2] = em_lower(pairs[k])
		}
	}
	atoms := make([]string, len(ptypes), context.temp_allocator)
	for k := 0; k + 1 < len(pairs); k += 2 {
		node := pairs[k]
		j := pairs[k + 1]
		if j & PLAN_FLAGS != 0 {
			continue
		}
		atoms[j] = em_coerce_atom(raw[k / 2], nodes[node].type, Type_Id(ptypes[j]), nodes[node].pos)
	}
	// `*args` and `**kwargs`: the extra arguments, boxed, in the order they were evaluated
	kws := list_get(n.c)
	for j in 0 ..< len(ptypes) {
		mode := u32(0)
		items := make([dynamic]string, 0, 4, context.temp_allocator)
		names := make([dynamic]string, 0, 4, context.temp_allocator)
		for k := 0; k + 1 < len(pairs); k += 2 {
			p := pairs[k + 1]
			if p & PLAN_FLAGS == 0 || int(p & ~PLAN_FLAGS) != j {
				continue
			}
			mode = p & PLAN_FLAGS
			if pairs[k] == 0 {
				continue
			}
			append(&items, em_box(raw[k / 2], nodes[pairs[k]].type))
			for q := 0; q + 1 < len(kws); q += 2 {
				if kws[q + 1] == pairs[k] {
					append(&names, intern_get(kws[q]))
				}
			}
		}
		switch mode {
		case PLAN_VAR_ITEM:
			t := em_temp(TY_TUPLE, fmt.tprintf("rt_tuple_from(%d, %s)", len(items), em_array(items[:])))
			atoms[j] = em_coerce_atom(t, TY_TUPLE, Type_Id(ptypes[j]), 0)
		case PLAN_EMPTY_TUPLE:
			t := em_temp(TY_TUPLE, "rt_tuple_empty()")
			atoms[j] = em_coerce_atom(t, TY_TUPLE, Type_Id(ptypes[j]), 0)
		case PLAN_KW_ITEM, PLAN_EMPTY_DICT:
			d := em_temp(TY_DICT, "rt_dict_new()")
			for item, q in items {
				em_ln("rt_kwargs_set_c(", d, ", ", emf_c_lit(names[q]), ", ", item, ", rt_val_none());")
			}
			atoms[j] = em_coerce_atom(d, TY_DICT, Type_Id(ptypes[j]), 0)
		}
	}
	return atoms
}

// A call that cannot succeed (Bad_Arity): the operands (`pre` first: the receiver) are evaluated left to right, then the TypeError.
em_call_fail :: proc(n: Node, pre: []string) {
	for v in pre {
		emf_discard(v)
	}
	for a in list_get(n.b) {
		emf_discard(em_lower(a))
	}
	kws := list_get(n.c)
	for k := 1; k < len(kws); k += 2 {
		emf_discard(em_lower(kws[k]))
	}
	em_ln("rt_fail(\"TypeError\", ", emf_c_lit(intern_get(n.f)), ");")
}
