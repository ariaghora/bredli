package main

import "core:fmt"
import "core:os"
import "core:strings"
import "core:time"

// Build progress, on stderr only. What it shows:
//   * every Python file that canopy reads and parses (the main file and each imported module), with a count;
//   * then the stages after parsing: checking and emitting C (with throttled live round, function, and module
//     progress), and the C compiler steps (runtime object, program, link).
// The number of files is only known when the last import has been found, so while files are being read the count is
// "found so far" and the total appears in the line that ends the stage.
//
// Modes (progress_init):
//   Off   : nothing is written. This is the mode when stderr is not a terminal, so scripts, pipes and tests see exactly
//           the output they always saw, and when --no-progress is given.
//   Live  : stderr is a terminal. One line that overwrites itself while files are parsed and while canopy's own stages run;
//           the lines that end a stage and the C compiler steps are kept (they end with a newline), because the C
//           compiler writes to the same terminal and its messages must not land on a half-overwritten line.
//   Plain : --progress. The same events as one line each, with no escape sequences, terminal or not.
// Anything else that is written to stderr (errors, warnings, notes) first calls progress_clear, which erases a live line.

Progress_Mode :: enum {
	Off,
	Live,
	Plain,
}

PROGRESS_LIVE_INTERVAL  :: 100 * time.Millisecond
PROGRESS_PLAIN_INTERVAL :: 1000 * time.Millisecond

progress_mode: Progress_Mode
progress_live: bool // a live line is on the screen, with the cursor at its end
progress_files: int
progress_start: time.Tick
progress_stage_name: string
progress_stage_start: time.Tick
progress_stage_drawn: time.Tick

progress_init :: proc(off: bool, plain: bool) {
	progress_start = time.tick_now()
	switch {
	case off:
		progress_mode = .Off
	case plain:
		progress_mode = .Plain
	case os.is_tty(os.stderr):
		// Windows consoles need a setting before they obey escape sequences: plain lines there.
		progress_mode = .Plain if ODIN_OS == .Windows else .Live
	case:
		progress_mode = .Off
	}
}

// Erase the live line, if one is on the screen. Call it before writing anything else to stderr.
progress_clear :: proc() {
	if progress_live {
		fmt.eprint("\r\x1b[2K", sep = "")
		progress_live = false
	}
}

// Control characters of a file name would act on the terminal.
progress_safe :: proc(text: string) -> string {
	b := make([]byte, len(text))
	for i in 0 ..< len(text) {
		c := text[i]
		b[i] = '?' if c < 0x20 || c == 0x7f else c
	}
	return string(b)
}

// A line that the next status replaces (Live), or a plain line.
progress_status :: proc(format: string, args: ..any) {
	switch progress_mode {
	case .Off:
	case .Live:
		// \r: column 0; ESC[2K: erase the line; ESC[?7l / ESC[?7h: no line wrap, so a long path is cut at the window
		// edge and the line stays one line that can be erased.
		fmt.eprint("\r\x1b[2K\x1b[?7lcanopy: ", progress_safe(fmt.tprintf(format, ..args)), "\x1b[?7h", sep = "")
		progress_live = true
	case .Plain:
		fmt.eprintfln("canopy: %s", progress_safe(fmt.tprintf(format, ..args)))
	}
}

// A line that stays on the screen.
progress_keep :: proc(format: string, args: ..any) {
	switch progress_mode {
	case .Off:
	case .Live, .Plain:
		progress_clear()
		fmt.eprintfln("canopy: %s", progress_safe(fmt.tprintf(format, ..args)))
	}
}

// A Lib/ file of CPython is shown as Lib/<name>.py instead of its long installed path.
progress_short :: proc(path: string) -> string {
	if ld_lib_probed && ld_lib_dir != "" {
		lib := ld_lib_dir
		for len(lib) > 1 && lib[len(lib) - 1] == '/' {
			lib = lib[:len(lib) - 1]
		}
		if strings.has_prefix(path, lib) && len(path) > len(lib) && path[len(lib)] == '/' {
			return strings.concatenate({"Lib/", strings.trim_left(path[len(lib):], "/")})
		}
	}
	return path
}

// A Python file is about to be read and parsed.
progress_file :: proc(path: string) {
	if progress_mode == .Off {
		return
	}
	progress_files += 1
	if progress_mode == .Live {
		progress_status("parsing Python files, %d found so far: %s", progress_files, progress_short(path))
	} else {
		progress_status("parsing file %d: %s", progress_files, progress_short(path))
	}
}

// Every file is parsed: the total is known now.
progress_parsed :: proc() {
	progress_keep("parsed %d Python file%s", progress_files, "" if progress_files == 1 else "s")
}

// The last line: what was written and how long canopy took.
progress_done :: proc(what: string) {
	if progress_mode == .Off {
		return
	}
	progress_keep("%s (%.1f s)", what, time.duration_seconds(time.tick_since(progress_start)))
}

// Start a long compiler stage (`checking`, `emitting C`, ...) whose status updates as work advances.
progress_stage_begin :: proc(name: string) {
	if progress_mode == .Off {
		return
	}
	now := time.tick_now()
	progress_stage_name = name
	progress_stage_start = now
	progress_stage_drawn = now
	progress_status("%s", name)
}

// True when enough time has passed since the last stage status draw (always false in Off mode).
progress_stage_due :: proc() -> bool {
	switch progress_mode {
	case .Off:
		return false
	case .Live:
		return time.tick_since(progress_stage_drawn) >= PROGRESS_LIVE_INTERVAL
	case .Plain:
		return time.tick_since(progress_stage_drawn) >= PROGRESS_PLAIN_INTERVAL
	}
	return false
}

// Draw an updated status line for the active stage with elapsed stage time.
progress_stage_update :: proc(format: string, args: ..any) {
	if progress_mode == .Off {
		return
	}
	now := time.tick_now()
	progress_stage_drawn = now
	elapsed := time.duration_seconds(time.tick_diff(progress_stage_start, now))
	detail := fmt.tprintf(format, ..args)
	progress_status("%s (%s, %.1f s)", progress_stage_name, detail, elapsed)
}
