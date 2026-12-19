package main

import "core:fmt"

// Names that do not depend on the rest of the program (docs/DESIGN.md, "Faster builds"), so that the C text of a
// module is the same in every program that makes the same C for it and its cached object is reused.
//
// Module tag: the loader gives each name of an imported module the prefix `__canopy_m<tag>_`, and the start-up
// functions, flags and bound-variables of a module carry the same tag. The tag used to be the module's position in
// the load order, so one import more or less before it renumbered it. It is now a hash of the module's name, with
// the next free number when two modules of one program hash alike (that case only costs reuse, never correctness).
//
// Counters of hidden names (`__canopy_fn<N>_x`, `__canopy_d<N>`, `__genexpr_<N>`, ...): each counter starts at 0 for
// every file that is parsed, because every hidden name that stands at module level is given the module's prefix by
// the loader, and the others are local.

ld_tag_of: map[int]int // module index -> tag
ld_tag_owner: map[int]int // tag -> module index

// The tag of module `mi` (0 for the main file, which has none).
ld_tag :: proc(mi: int) -> int {
	if mi == 0 {
		return 0
	}
	if tag, found := ld_tag_of[mi]; found {
		return tag
	}
	h := u32(2166136261)
	for c in transmute([]u8)ld_modules[mi].name_text {
		h = (h ~ u32(c)) * 16777619
	}
	tag := int(h & 0xFFFFFF)
	if tag == 0 {
		tag = 1
	}
	for {
		if _, used := ld_tag_owner[tag]; !used {
			break
		}
		tag = tag % 0xFFFFFF + 1
	}
	ld_tag_of[mi] = tag
	ld_tag_owner[tag] = mi
	return tag
}

// A class of the runtime kind was made by p_rt_class in some file (the counter of it restarts for every file).
@(thread_local) p_rtc_made: bool

parse_counters_reset :: proc() {
	p_hoist_count = 0
	p_hidden_count = 0
	p_cdef_counter = 0
	deco_counter = 0
	p_genexp_count = 0
	p_rtc_counter = 0
	cv_lc_counter = 0
	cv_counter = 0
	p_fused_at = -1
	p_lambda_hoists = 0
	clear(&p_lam_hoist_list)
}

// For the tests of this file's idea: the C name prefix of a module.
ld_prefix_text :: proc(mi: int) -> string {
	return fmt.aprintf("__canopy_m%d_", ld_tag(mi))
}
