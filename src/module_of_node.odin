package main

// The loader puts every source file one after the other into one text (ld_finalize_sources) and moves the positions of
// the nodes of a module by the length of the files before it, so a position says which file it is in, but its value depends
// on the files that were loaded first. A name that must stay the same when other modules change is made from the module
// and the position inside its own file.

// The module whose file holds byte position `pos` of the combined source (0: the main file), and `pos` inside that file.
ld_module_of_pos :: proc(pos: u32) -> (mi: int, local: u32) {
	for i := len(ld_modules) - 1; i > 0; i -= 1 {
		rec := ld_modules[i]
		if pos >= rec.base && pos < rec.base + u32(len(rec.data)) {
			return i, pos - rec.base
		}
	}
	return 0, pos
}

// `pos` inside its own file.
ld_local_pos :: proc(pos: u32) -> u32 {
	_, local := ld_module_of_pos(pos)
	return local
}
