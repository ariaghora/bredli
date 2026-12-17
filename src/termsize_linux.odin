package main

import "core:sys/linux"

// Columns of the terminal that stderr is, or 0 when they cannot be read.
terminal_columns :: proc() -> int {
	Winsize :: struct {
		row, col, xpixel, ypixel: u16,
	}
	ws: Winsize
	if linux.ioctl(linux.Fd(2), linux.TIOCGWINSZ, uintptr(&ws)) == 0 {
		return int(ws.col)
	}
	return 0
}
