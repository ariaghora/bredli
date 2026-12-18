package main

import "core:fmt"

// The builtin functions of milestone F3 that are one runtime call on boxed arguments: callable, hash, id, divmod, pow, round, bin, oct, hex and
// ascii (Builtin.Misc_Fn; the function is chosen by the callee's name; runtime/rt_f3.inc, docs/DESIGN.md "Builtins of the stdlib closure (F3)").
// Every argument is evaluated and boxed, the runtime does the work with CPython's results and error texts, and the call has a fixed static type
// where CPython's result type is fixed (callable: bool, hash and id: int, bin oct hex ascii: str, divmod: tuple) and the Value type otherwise
// (pow; round, whose result is an int or a float by the values). The argument counts are checked here, keyword arguments are refused (ck_args).

// `pow(a, b)` is `a ** b`, so it follows the same rule: a negative base with a fractional exponent is a complex number in Python and canopy has
// none, so the call is refused unless the operands prove it cannot happen (the person's decision for `**`, applied by ck_pow_type and
// ck_dyn_pow_ok). The three-argument form takes ints only (a float raises TypeError at run time), so it has no complex result.
ck_pow_builtin_complex :: proc(lt, rt: Type_Id, lhs, rhs: u32, pos: u32) {
	if lt == TY_INVALID || rt == TY_INVALID {
		return
	}
	if lt == TY_COMPLEX || rt == TY_COMPLEX {
		return
	}
	if ck_is_dyn(lt) || ck_is_dyn(rt) {
		if (lt == TY_VALUE || rt == TY_VALUE) && !ck_dyn_pow_ok(rt, lhs, rhs) && !ld_pos_is_lib_or_tp(pos) {
			_ = ck_unsupported(pos, "pow() with a Value operand needs a non-negative literal base, an int exponent or a constant whole-number exponent (a negative base with a fractional float exponent is a complex number in Python)")
		}
		return
	}
	if ck_mask(lt) != 0 && ck_mask(rt) != 0 {
		_ = ck_pow_type(lt, rt, lhs, rhs, pos)
	}
}

ck_misc_builtin :: proc(nd: Node, name: string) -> Type_Id {
	switch name {
	case "callable":
		args := ck_args(nd, name, 1, 1)
		ck_expr(args[0], false)
		return TY_BOOL
	case "hash", "id":
		args := ck_args(nd, name, 1, 1)
		ck_expr(args[0], false)
		return TY_INT
	case "bin", "oct", "hex", "ascii":
		args := ck_args(nd, name, 1, 1)
		ck_expr(args[0], false)
		return TY_STR
	case "dir":
		args := ck_args(nd, name, 1, 1)
		if ck_expr(args[0], false) != TY_VALUE && !ld_pos_is_lib_or_tp(nd.pos) {
			fatal(nd.pos, "the builtin 'dir' is only supported for a value of unknown type (a module): the attributes of an instance, a class or a builtin value are not listed")
		}
		return TY_LIST
	case "divmod":
		args := ck_args(nd, name, 2, 2)
		t0 := ck_expr(args[0], false)
		t1 := ck_expr(args[1], false)
		if t0 == TY_INVALID || t1 == TY_INVALID {
			return TY_INVALID
		}
		if (t0 == TY_INT || t0 == TY_BOOL || t0 == TY_FLOAT) && (t1 == TY_INT || t1 == TY_BOOL || t1 == TY_FLOAT) {
			return TY_TUPLE
		}
		return TY_VALUE
	case "pow":
		args := ck_args(nd, name, 2, 3)
		arg_types: [3]Type_Id
		for arg, i in args {
			arg_types[i] = ck_expr(arg, false)
		}
		// pow(a, b, None) means pow(a, b) (rt_f3_pow), and a third argument of unknown type may hold None: both follow the rule of `**` as well
		if len(args) == 2 || arg_types[2] == TY_NONE || arg_types[2] == TY_VALUE {
			ck_pow_builtin_complex(arg_types[0], arg_types[1], args[0], args[1], nd.pos)
		}
		return TY_VALUE
	case "round":
		args := ck_args(nd, name, 1, 2)
		first := ck_expr(args[0], false)
		second := TY_NONE
		if len(args) == 2 {
			second = ck_expr(args[1], false)
		}
		if first == TY_INVALID || second == TY_INVALID {
			return TY_INVALID
		}
		#partial switch types[first].kind {
		case .Int, .Bool:
			return TY_INT
		case .Float:
			#partial switch types[second].kind {
			case .None:
				return TY_INT
			case .Int, .Bool:
				return TY_FLOAT
			}
		}
		return TY_VALUE
	}
	fatal(nd.pos, "internal error: unknown F3 builtin '%s'", name)
}

// rt_f3_<name>(array of the boxed arguments, count): a Value, converted to the call's static type.
em_misc_call :: proc(n: Node) -> string {
	name := intern_get(nodes[n.a].a)
	args := list_get(n.b)
	arr := em_array(em_elements(args))
	r := em_temp(TY_VALUE, fmt.tprintf("rt_f3_%s(%s, %d)", name, arr, len(args)))
	return em_coerce_atom(r, TY_VALUE, n.type, n.pos)
}
