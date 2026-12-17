package main

import "core:fmt"
import "core:strings"

// Notes about imports inside the functions of CPython Lib files that canopy cannot compile (ld_resolve_path): the
// import raises ImportError when that function runs. A program that imports a big Lib module (random, os) gets about
// eight of them on every build, and they are about files the program does not own, so by default they are collapsed
// into one line; --lib-notes prints each of them as it always did.
Ld_Lib_Note :: struct {
	file:   string, // the Lib file that holds the import
	module: string, // the module that cannot be imported
}

ld_lib_notes: [dynamic]Ld_Lib_Note
ld_lib_notes_full: bool // --lib-notes

ld_lib_note :: proc(file, module: string) {
	append(&ld_lib_notes, Ld_Lib_Note{file, module})
}

// Write the collected notes to stderr (once, after every module is loaded).
lib_notes_report :: proc() {
	if len(ld_lib_notes) == 0 {
		return
	}
	progress_clear()
	if ld_lib_notes_full {
		for n in ld_lib_notes {
			fmt.eprintf(
				"%s: note: the import of '%s' inside a function raises ImportError when that function runs: canopy cannot compile Lib/%s.py yet (docs/GAPS.md)\n",
				n.file,
				n.module,
				n.module,
			)
		}
		return
	}
	names := make([dynamic]string)
	for n in ld_lib_notes {
		seen := false
		for name in names {
			if name == n.module {
				seen = true
				break
			}
		}
		if !seen {
			append(&names, n.module)
		}
	}
	shown := strings.join(names[:min(len(names), 8)], ", ")
	if len(names) > 8 {
		shown = strings.concatenate({shown, ", ..."})
	}
	count := len(ld_lib_notes)
	if count == 1 {
		fmt.eprintf("canopy: note: 1 import inside a CPython Lib function raises ImportError if run (%s); --lib-notes lists it\n", shown)
	} else {
		fmt.eprintf("canopy: note: %d imports inside CPython Lib functions raise ImportError if run (%s); --lib-notes lists them\n", count, shown)
	}
}
