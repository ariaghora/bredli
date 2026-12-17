package main

import "core:fmt"
import "core:strings"

// Emitter helpers of keyword-only parameters (see callbind.odin).

// The C atoms of the arguments of a thunk call (the dynamic calling convention): `args[k]` unboxed, one slot per parameter. The
// runtime (rt_sig.inc, call_func) has bound the arguments: counts checked, defaults of positional parameters filled in, `*args` a tuple,
// `**kwargs` a dict. A keyword-only parameter with a default that nobody passed holds a value with tag RT_T_DUMMY: its default goes there.
em_thunk_atoms :: proc(fnode: u32, ptypes: []u32, qual: string) -> []string {
	_ = qual
	params := list_get(nodes[fnode].b)
	atoms := make([]string, len(ptypes), context.temp_allocator)
	for pt, k in ptypes {
		a := fmt.tprintf("args[%d]", k)
		_, d := param_split(params[3 * k + 1])
		if param_kwonly(params[3 * k + 1]) && d != 0 {
			v := fmt.tprintf("kwv%d", k)
			em_ln("rt_val ", v, " = ", a, ";")
			em_ln("if (", v, ".tag == RT_T_DUMMY) {")
			em_ind += 1
			dv := em_lower(d)
			em_ln(v, " = ", em_box(dv, nodes[d].type), ";")
			em_ind -= 1
			em_ln("}")
			a = v
		}
		u := em_coerce(a, TY_VALUE, Type_Id(pt), 0)
		atoms[k] = em_temp(Type_Id(pt), u) if u != a else a
	}
	return atoms
}

// Does the parameter list need an rt_sig (*args, **kwargs, keyword-only or positional-only parameters)?
em_sig_needed :: proc(params: []u32) -> bool {
	for i in 0 ..< len(params) / 3 {
		if param_flags(params[3 * i + 1]) != 0 {
			return true
		}
	}
	return false
}

// The static `rt_sig` of a parameter list (file scope): `<cname>__sig`. Emits nothing when em_sig_needed says no.
em_sig_decl :: proc(cname: string, params: []u32) {
	if !em_sig_needed(params) {
		return
	}
	nposonly, nkwonly, va, vk := 0, 0, 0, 0
	flags := make([dynamic]string, 0, 4, context.temp_allocator)
	for i in 0 ..< len(params) / 3 {
		f := param_flags(params[3 * i + 1])
		if f & PF_POSONLY != 0 {
			nposonly = i + 1
		}
		if f & PF_VARARGS != 0 {
			va = 1
		}
		if f & PF_VARKW != 0 {
			vk = 1
		}
		if f & PF_KWONLY != 0 {
			nkwonly += 1
			_, d := param_split(params[3 * i + 1])
			append(&flags, "2" if f & PF_CLOSURE_KW != 0 else ("1" if d != 0 else "0"))
		}
	}
	kwd := "NULL"
	if nkwonly > 0 {
		em_ln("static const uint8_t ", cname, "__kwd[] = { ", strings.join(flags[:], ", ", context.temp_allocator), " };")
		kwd = fmt.tprintf("%s__kwd", cname)
	}
	em_ln("static const rt_sig ", cname, fmt.tprintf("__sig = {{ %d, %d, %d, %d, ", nposonly, nkwonly, va, vk), kwd, ", NULL, NULL };")
}
