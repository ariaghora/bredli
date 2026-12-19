package main

import "core:fmt"

// ===========================================================================================================
// `def` inside a module-level block (F10, scope item 2): `if X: def f(): ...`, `try: ... except ImportError: def f(): ...`, `else:`,
// `for` and `while` bodies (os.py, types.py, posixpath.py, functools.py, ...).
//
// The function table of the checker holds module-level functions, so the parser lifts such a def exactly as closures.odin lifts a nested one:
//
//     if X:                                       def __canopy_cdefN_f(__canopy_env, a, b): ...     (before the statement that holds the block)
//         def f(a, b=expr): ...        ==>        if X:
//                                                     f = __canopy_closure(__canopy_cdefN_f, (), (expr,), "f")
//
// The assignment runs where the `def` would run, so the defaults are evaluated each time the statement runs and the name is bound only when
// the branch runs. A name bound in two branches (`if X: def f ... else: def f ...`) is an ordinary module variable assigned twice, and
// `f` is a function value (a call goes through the value, like a slot of the M2.6 table). The hidden name reads as `f` in __name__,
// __qualname__ and error messages (deco_base).
// ===========================================================================================================

@(thread_local) p_modhoist:     [dynamic]u32 // lifted defs that parse() puts before the module-level statement being parsed
@(thread_local) p_cdef_counter: int
@(thread_local) cdef_target:    map[u32]u32 // lifted name -> the name the def binds

// A lifted function is only created by the statement that binds its name, so a read of that name (recursion) is always assigned.
cdef_own_binding :: proc(fn_sym: u32, var_sym: u32) -> bool {
	target, lifted := cdef_target[symbols[fn_sym].name]
	return lifted && symbols[var_sym].name == target
}

// A def here is inside a block (`if`, `try`, `for`, ...) of the module's own code, not in a function or a class body.
p_in_module_block :: proc() -> bool {
	return !p_in_func && !p_in_class && p_depth != 0
}

// Lift a module-level `def name(...)` into a hidden function plus `name = __canopy_closure(hidden, (), defaults, "name")`,
// so `name` is an ordinary mutable module variable.
p_lift_def :: proc(def: u32) -> u32 {
	nd := nodes[def]
	text := display_name(nd.a)
	lifted := intern(fmt.tprintf("__canopy_cdef%d_%s", p_cdef_counter, text))
	p_cdef_counter += 1
	if deco_base == nil {
		deco_base = make(map[u32]string)
		deco_owner = make(map[u32]string)
	}
	deco_base[lifted] = text
	if cdef_target == nil {
		cdef_target = make(map[u32]u32)
	}
	cdef_target[lifted] = nd.a
	newparams, dflts := cv_lift_params(list_get(nd.b), nd.pos, false)
	empty_env := p_mk(.Tuple_Display, nd.pos)
	defaults := p_mk(.Tuple_Display, nd.pos, cv_list(dflts[:]))
	call := cv_call(nd.pos, "__canopy_closure", p_mk(.Name, nd.pos, lifted), empty_env, defaults, cv_str(nd.pos, display_qual(nd.a, "")))
	target := p_mk(.Name, nd.pos, nd.a)
	assign := node_add(Node{kind = .Assign, pos = nd.pos, a = target, b = call})
	plist := list_add(newparams[:])
	nodes[def].a = lifted
	nodes[def].b = plist
	return assign
}

// The parsed def goes to `out`: as it is, or lifted when it is inside a block of the module.
p_emit_def :: proc(out: ^[dynamic]u32, def: u32) {
	if !p_in_module_block() {
		append(out, def)
		return
	}
	assign := p_lift_def(def)
	append(&p_modhoist, def)
	append(out, assign)
}
