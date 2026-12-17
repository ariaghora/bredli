package main

import "core:fmt"

// F11: slice assignment and slice deletion: `x[a:b:c] = v`, `x[a:b:c] op= v`, `del x[a:b:c]`.
// Only a list (or a Value that holds one) can be changed; the runtime does the work (rt_val_setslice, rt_val_delslice).
// The value of an assignment was evaluated first (as for every assignment); then the object and the bounds, left to right.
// A missing bound is None.

// The checker side. `nd` is the Subscript node whose index is a Slice (its bounds were checked); `ot` the type of the object.
// The result is the type recorded on the target: a Value (an augmented assignment reads the slice as a Value too).
ck_slice_target :: proc(nd: Node, ot: Type_Id, mode: Ck_Sub_Mode) -> Type_Id {
	#partial switch types[ot].kind {
	case .List, .Value:
		return TY_VALUE
	case .Dict:
		return TY_VALUE // a slice is a hashable key since Python 3.12; the runtime decides (rt_val_delslice, rt_val_setslice)
	}
	if mode == .Del {
		return ck_terr(nd.pos, "%s", ck_no_item_deletion(ot, false))
	}
	return ck_terr(nd.pos, "'%s' object does not support item assignment", ck_pyname(ot))
}

// The three bounds of a Slice node as boxed C values (rt_val_none() for an absent one), evaluated left to right.
em_slice_bounds :: proc(sl: Node) -> [3]string {
	parts := [3]u32{sl.a, sl.b, sl.c}
	vals: [3]string
	for p, k in parts {
		if p != 0 {
			vals[k] = em_box(em_lower(p), nodes[p].type)
		} else {
			vals[k] = "rt_val_none()"
		}
	}
	return vals
}

// tn[a:b:c] = v
em_slice_store :: proc(tn: Node, v: string, vt: Type_Id) {
	obj := em_box(em_lower(tn.a), nodes[tn.a].type)
	b := em_slice_bounds(nodes[tn.b])
	em_ln("rt_val_setslice(", obj, ", ", b[0], ", ", b[1], ", ", b[2], ", ", em_box(v, vt), ");")
}

// del tn[a:b:c]
em_slice_del :: proc(tn: Node) {
	obj := em_box(em_lower(tn.a), nodes[tn.a].type)
	b := em_slice_bounds(nodes[tn.b])
	em_ln("rt_val_delslice(", obj, ", ", b[0], ", ", b[1], ", ", b[2], ");")
}

// tn[a:b:c] op= value: the slice is read (a new list), updated in place, and stored back.
em_slice_aug :: proc(n: Node, tn: Node) {
	obj := em_box(em_lower(tn.a), nodes[tn.a].type)
	b := em_slice_bounds(nodes[tn.b])
	cur := em_temp(TY_VALUE, fmt.tprintf("rt_val_slice(%s, %s, %s, %s)", obj, b[0], b[1], b[2]))
	v := em_lower(n.b)
	em_aug_update(n, cur, TY_VALUE, v, nodes[n.b].type)
	em_ln("rt_val_setslice(", obj, ", ", b[0], ", ", b[1], ", ", b[2], ", ", cur, ");")
}
