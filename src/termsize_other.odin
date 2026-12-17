#+build !darwin
#+build !linux
package main

// Columns of the terminal that stderr is, or 0 when they cannot be read (not implemented on this system).
terminal_columns :: proc() -> int {
	return 0
}
