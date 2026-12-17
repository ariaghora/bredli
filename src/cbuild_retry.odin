package main

import "core:os"

// A module's C file leaves out the declarations of the main file's own names (`py_x`): the file of a CPython Lib module
// mentions `py_p` for a local variable `p`, which would pull in the declaration of a global `p` of whatever program it is
// built for, and the C text (and so the cache key) of the module would change with it. No module of the Lib refers to a
// name of the main file, so the file compiles without it. If the C compiler still refuses a module, the modules are
// compiled again with every declaration they mention (Split_Unit.full_text), as before this was done.
// $CANOPY_SPLIT_STRICT=2 turns that second attempt into an error, to find out whether it ever happens.

split_full: bool // the second attempt: use full_text
split_quiet: bool // the first attempt may be followed by a second: show no compiler messages of it
split_job_failed: bool // the last attempt failed because a C compiler job failed

unit_text :: proc(u: Split_Unit) -> string {
	if split_full && u.full_text != "" {
		return u.full_text
	}
	return u.text
}

build_split_retry :: proc(opts: Options, units: []Split_Unit, tmp: string) -> (msg: string, retry: bool) {
	has_alt := false
	for u in units {
		if u.full_text != "" {
			has_alt = true
		}
	}
	split_full = false
	split_job_failed = false
	split_quiet = has_alt
	msg, retry = build_split(opts, units, tmp)
	split_quiet = false
	if msg == "" || !has_alt || !split_job_failed {
		return msg, retry
	}
	if level, set := os.lookup_env("CANOPY_SPLIT_STRICT", context.allocator); set && level == "2" {
		return "a module needed a declaration of the main file (CANOPY_SPLIT_STRICT=2)", false
	}
	progress_keep("a module needs declarations of the main file; compiling the modules again with them")
	split_full = true
	return build_split(opts, units, tmp)
}
