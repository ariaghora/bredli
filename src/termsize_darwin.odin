package main

import "core:sys/darwin"

// Columns of the terminal that stderr is, or 0 when they cannot be read.
terminal_columns :: proc() -> int {
	Winsize :: struct {
		row, col, xpixel, ypixel: u16,
	}
	TIOCGWINSZ :: 0x40087468
	ws: Winsize
	if darwin.syscall_ioctl(2, TIOCGWINSZ, &ws) == 0 {
		return int(ws.col)
	}
	return 0
}
