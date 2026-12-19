package main

// Stage 1. Bytes to tokens (struct of arrays). Plain scalar code behind one entry
// procedure, `lex`; a SIMD version will replace its body later.
//
// The token stream is what Python 3.12's `tokenize` module produces (kinds Name, Number,
// String, Op, Newline, Indent, Dedent, Endmarker; no NL, no COMMENT), with these rules:
//   * Indentation follows CPython's tokenizer: a tab advances the column to the next multiple
//     of 8, and a second column count with tab size 1 must order identically (TabError).
//   * Lines inside ()[]{} are joined; a backslash joins the next line; blank and comment-only
//     lines produce no token; a form feed resets the column.
//   * A final line without a newline still gets a Newline token (length 0, offset len(src)).
//   * f-strings are ONE String token (the lexer scans nested fields so the end is found the
//     way Python 3.12 finds it); the parser rejects them.
//   * Bytes >= 0x80 are identifier characters; the parser rejects non-ASCII identifiers.
//   * Where `tokenize` is more lenient than the compiler (`01`, `1abc`, unmatched brackets, ...)
//     the lexer follows the compiler and reports the error, because a program that CPython
//     refuses must never be compiled. A lone '\r' line ending is not supported (error).
//
// Token count bound. Every token except Dedent, the empty Newline at the end of input and
// Endmarker covers at least one byte of the source and tokens do not overlap, so they are at
// most `len(src)`. A Dedent undoes an Indent. An indented line needs one byte of white space,
// one byte for its first token and (except the last line) a newline byte, so with I indents
// len(src) >= 3 * I - 1 and the Dedents are at most (len(src) + 1) / 3. Adding the one empty
// Newline and the Endmarker gives len(src) + len(src) / 3 + 3 tokens at most. The array is
// allocated with capacity len(src) + len(src) / 3 + 8 from `token_arena`, alone in that arena,
// and `emit` stops with an internal error instead of ever growing it.

MAX_INDENT :: 100 // CPython's MAXINDENT
MAX_LEVEL :: 200 // CPython's MAXLEVEL (nested brackets)
MAX_FSTRING_LEVEL :: 150 // CPython's MAXFSTRINGLEVEL

Bracket :: struct {
	ch:  u8,
	pos: u32,
}

Lexer :: struct {
	src:       []byte,
	toks:      #soa[dynamic]Token,
	capacity:  int,
	ind_col:   [MAX_INDENT]u32,
	ind_alt:   [MAX_INDENT]u32,
	indent:    int, // index of the top of the indentation stacks
	level:     int, // number of open brackets
	brackets:  [MAX_LEVEL]Bracket,
	str_start: int, // start of the string literal being scanned (error position)
	in_fstring: bool, // the string literal being scanned is an f-string (error wording)
}

is_digit :: proc(c: u8) -> bool {
	return c >= '0' && c <= '9'
}

is_xdigit :: proc(c: u8) -> bool {
	return (c >= '0' && c <= '9') || (c >= 'a' && c <= 'f') || (c >= 'A' && c <= 'F')
}

is_ident_start :: proc(c: u8) -> bool {
	return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || c == '_' || c >= 0x80
}

is_ident_char :: proc(c: u8) -> bool {
	return is_ident_start(c) || is_digit(c)
}

// Byte at index i, or 0 past the end of the source.
at :: proc(l: ^Lexer, i: int) -> u8 {
	if i < len(l.src) {
		return l.src[i]
	}
	return 0
}

emit :: proc(l: ^Lexer, kind: Token_Kind, start: int, end: int) {
	if len(l.toks) >= l.capacity {
		fatal(u32(start), "internal error: token count bound exceeded")
	}
	append(&l.toks, Token{kind = kind, start = u32(start), len = u32(end - start)})
}

// 1-based line number of a byte offset.
line_of :: proc(l: ^Lexer, pos: int) -> int {
	line := 1
	for i in 0 ..< min(pos, len(l.src)) {
		if l.src[i] == '\n' {
			line += 1
		}
	}
	return line
}

// Offset of the end of the line that contains `pos` (at its '\n' / '\r', or the end of input).
line_end :: proc(l: ^Lexer, pos: int) -> int {
	e := pos
	for e < len(l.src) && l.src[e] != '\n' && l.src[e] != '\r' {
		e += 1
	}
	return e
}

lookahead :: proc(l: ^Lexer, i: int, text: string) -> bool {
	for k in 0 ..< len(text) {
		if at(l, i + k) != text[k] {
			return false
		}
	}
	return !is_ident_char(at(l, i + len(text))) // CPython: the keyword must end there
}

// ---------------------------------------------------------------------------
// Numbers (CPython's tok_get number rules; `i` below is the index of the byte
// being looked at, which is not part of the number yet)
// ---------------------------------------------------------------------------

// The number may only be followed by an identifier character when that is one of the
// keywords `and else for if in is not or` (`1if x else y`, `0x1for`).
verify_end_of_number :: proc(l: ^Lexer, i: int, kind: string) {
	c := at(l, i)
	ok := false
	switch c {
	case 'a':
		ok = lookahead(l, i + 1, "nd")
	case 'e':
		ok = lookahead(l, i + 1, "lse")
	case 'f':
		ok = lookahead(l, i + 1, "or")
	case 'n':
		ok = lookahead(l, i + 1, "ot")
	case 'o':
		ok = lookahead(l, i + 1, "r")
	case 'i':
		c2 := at(l, i + 1)
		ok = c2 == 'f' || c2 == 'n' || c2 == 's'
	}
	if !ok && is_ident_char(c) {
		fatal(u32(i - 1), "invalid %s literal", kind)
	}
}

// `i` is at a digit; returns the index after the digits (single '_' allowed between digits).
decimal_tail :: proc(l: ^Lexer, i0: int) -> int {
	i := i0
	for {
		for {
			i += 1
			if !is_digit(at(l, i)) {
				break
			}
		}
		if at(l, i) != '_' {
			break
		}
		i += 1
		if !is_digit(at(l, i)) {
			fatal(u32(i - 1), "invalid decimal literal")
		}
	}
	return i
}

// Rest of a decimal number: `i` is after the integer digits (or after the '.' when
// `in_fraction`). Handles the fraction, the exponent and the imaginary suffix.
scan_decimal_rest :: proc(l: ^Lexer, i0: int, in_fraction: bool) -> int {
	i := i0
	c := at(l, i)
	fraction := in_fraction
	if !fraction && c == '.' {
		i += 1
		c = at(l, i)
		fraction = true
	}
	if fraction && is_digit(c) {
		i = decimal_tail(l, i)
		c = at(l, i)
	}
	if c == 'e' || c == 'E' {
		e := i
		i += 1
		c = at(l, i)
		if c == '+' || c == '-' {
			i += 1
			c = at(l, i)
			if !is_digit(c) {
				fatal(u32(i - 1), "invalid decimal literal")
			}
		} else if !is_digit(c) {
			// `1else`: the number ends before the 'e'
			verify_end_of_number(l, e, "decimal")
			return e
		}
		i = decimal_tail(l, i)
		c = at(l, i)
	}
	if c == 'j' || c == 'J' {
		i += 1
		verify_end_of_number(l, i, "imaginary")
	} else {
		verify_end_of_number(l, i, "decimal")
	}
	return i
}

digit_of_base :: proc(c: u8, base: u8) -> bool {
	switch base {
	case 16:
		return is_xdigit(c)
	case 8:
		return c >= '0' && c < '8'
	}
	return c == '0' || c == '1'
}

// Digits of a 0x / 0o / 0b literal after the prefix.
scan_prefixed_digits :: proc(l: ^Lexer, i0: int, base: u8, kind: string) -> int {
	i := i0
	c := at(l, i)
	for {
		if c == '_' {
			i += 1
			c = at(l, i)
		}
		if !digit_of_base(c, base) {
			if base != 16 && is_digit(c) {
				fatal(u32(i), "invalid digit '%c' in %s literal", rune(c), kind)
			}
			fatal(u32(i - 1), "invalid %s literal", kind)
		}
		for {
			i += 1
			c = at(l, i)
			if !digit_of_base(c, base) {
				break
			}
		}
		if c != '_' {
			break
		}
	}
	if base != 16 && is_digit(c) {
		fatal(u32(i), "invalid digit '%c' in %s literal", rune(c), kind)
	}
	verify_end_of_number(l, i, kind)
	return i
}

// `start` is at a digit, or at a '.' followed by a digit. Returns the end offset.
scan_number :: proc(l: ^Lexer, start: int) -> int {
	c := at(l, start)
	if c == '.' {
		return scan_decimal_rest(l, start + 1, true)
	}
	if c != '0' {
		return scan_decimal_rest(l, decimal_tail(l, start), false)
	}
	i := start + 1
	c = at(l, i)
	switch c {
	case 'x', 'X':
		return scan_prefixed_digits(l, i + 1, 16, "hexadecimal")
	case 'o', 'O':
		return scan_prefixed_digits(l, i + 1, 8, "octal")
	case 'b', 'B':
		return scan_prefixed_digits(l, i + 1, 2, "binary")
	}
	// A run of zeros (`0`, `00`, `0_0`), then maybe more digits (an error unless the number
	// turns out to be a float or imaginary).
	nonzero := false
	for {
		if c == '_' {
			i += 1
			c = at(l, i)
			if !is_digit(c) {
				fatal(u32(i - 1), "invalid decimal literal")
			}
		}
		if c != '0' {
			break
		}
		i += 1
		c = at(l, i)
	}
	if is_digit(c) {
		nonzero = true
		i = decimal_tail(l, i)
		c = at(l, i)
	}
	if c == '.' || c == 'e' || c == 'E' || c == 'j' || c == 'J' {
		return scan_decimal_rest(l, i, false)
	}
	if nonzero {
		fatal(
			u32(start),
			"leading zeros in decimal integer literals are not permitted; use an 0o prefix for octal integers",
		)
	}
	verify_end_of_number(l, i, "decimal")
	return i
}

// ---------------------------------------------------------------------------
// Strings
// ---------------------------------------------------------------------------

unterminated :: proc(l: ^Lexer, i: int, triple: bool) -> ! {
	if triple {
		// CPython reports the line the input ended on (a final newline does not start a line)
		lines := 0
		for b in l.src {
			if b == '\n' {
				lines += 1
			}
		}
		if len(l.src) > 0 && l.src[len(l.src) - 1] != '\n' {
			lines += 1
		}
		fatal(
			u32(l.str_start),
			"unterminated triple-quoted %s literal (detected at line %d)",
			"f-string" if l.in_fstring else "string",
			max(lines, 1),
		)
	}
	fatal(
		u32(l.str_start),
		"unterminated %s literal (detected at line %d)",
		"f-string" if l.in_fstring else "string",
		line_of(l, i),
	)
}

// `i0` is at a backslash inside a string: skip it and the character it escapes.
skip_escape :: proc(l: ^Lexer, i0: int) -> int {
	i := i0 + 1
	if i < len(l.src) {
		if l.src[i] == '\r' && at(l, i + 1) == '\n' {
			i += 2
		} else {
			i += 1
		}
	}
	return i
}

// `qi` is at the opening quote. Returns the offset after the closing quote.
scan_plain_string :: proc(l: ^Lexer, qi: int) -> int {
	n := len(l.src)
	q := l.src[qi]
	i := qi + 1
	triple := false
	if at(l, i) == q {
		if at(l, i + 1) != q {
			return i + 1 // empty string
		}
		triple = true
		i += 2
	}
	for {
		if i >= n {
			unterminated(l, n, triple)
		}
		c := l.src[i]
		if c == q {
			if !triple {
				return i + 1
			}
			if at(l, i + 1) == q && at(l, i + 2) == q {
				return i + 3
			}
			i += 1
		} else if c == '\\' {
			i = skip_escape(l, i)
		} else if (c == '\n' || c == '\r') && !triple {
			unterminated(l, i, false)
		} else {
			i += 1
		}
	}
}

// f-strings (Python 3.12 / PEP 701): literal text with `{expression!r:spec}` fields. Only
// the end of the literal matters here, so the scanner follows the field syntax just far
// enough to find it: nested brackets, nested strings (which may reuse the quote), nested
// f-strings, comments and format specs.

// `qi` is at the opening quote. Returns the offset after the closing quote.
scan_fstring :: proc(l: ^Lexer, qi: int, raw: bool, depth: int) -> int {
	if depth >= MAX_FSTRING_LEVEL {
		fatal(u32(l.str_start), "too many nested f-strings")
	}
	q := l.src[qi]
	i := qi + 1
	triple := false
	if at(l, i) == q {
		if at(l, i + 1) != q {
			return i + 1
		}
		triple = true
		i += 2
	}
	return fstring_literal(l, i, q, triple, raw, depth, false)
}

// Literal text of an f-string. Returns the offset after the closing quote, or, inside a
// format spec (`in_spec`), the offset of the '}' that ends the spec.
fstring_literal :: proc(l: ^Lexer, i0: int, q: u8, triple: bool, raw: bool, depth: int, in_spec: bool) -> int {
	n := len(l.src)
	i := i0
	for {
		if i >= n {
			if in_spec {
				fatal(u32(l.str_start), "f-string: expecting '}'")
			}
			unterminated(l, n, triple)
		}
		c := l.src[i]
		if c == q {
			if in_spec {
				fatal(u32(l.str_start), "f-string: expecting '}'")
			}
			if !triple {
				return i + 1
			}
			if at(l, i + 1) == q && at(l, i + 2) == q {
				return i + 3
			}
			i += 1
		} else if c == '\\' {
			j := i + 1
			if at(l, j) == '\r' && at(l, j + 1) == '\n' {
				j += 1
			}
			next := at(l, j)
			if next == '{' || next == '}' {
				i += 1 // the backslash is literal; the brace is handled by the next round
			} else if !raw && next == 'N' && at(l, j + 1) == '{' {
				k := j + 2 // \N{NAME}: the braces belong to the escape
				for k < n && l.src[k] != '}' && l.src[k] != '\n' {
					k += 1
				}
				i = k + 1 if at(l, k) == '}' else k
			} else {
				i = j + 1
			}
		} else if c == '{' {
			if !in_spec && at(l, i + 1) == '{' {
				i += 2
			} else {
				i = fstring_field(l, i + 1, q, triple, raw, depth)
			}
		} else if c == '}' {
			if in_spec {
				return i
			}
			if at(l, i + 1) != '}' {
				fatal(u32(i), "f-string: single '}' is not allowed")
			}
			i += 2
		} else if (c == '\n' || c == '\r') && !triple && !in_spec {
			unterminated(l, i, false)
		} else {
			i += 1
		}
	}
}

// A replacement field; `i0` is after the '{'. Returns the offset after the matching '}'.
fstring_field :: proc(l: ^Lexer, i0: int, q: u8, triple: bool, raw: bool, depth: int) -> int {
	n := len(l.src)
	opened: [MAX_LEVEL]u8
	level := 0
	i := i0
	for {
		if i >= n {
			fatal(u32(l.str_start), "f-string: expecting '}'")
		}
		c := l.src[i]
		switch c {
		case '\'', '"':
			i = scan_plain_string(l, i)
		case 'a' ..= 'z', 'A' ..= 'Z', '_', 0x80 ..= 0xff:
			j := i
			for j < n && is_ident_char(l.src[j]) {
				j += 1
			}
			quote := at(l, j)
			if (quote == '"' || quote == '\'') && j - i <= 2 {
				raw_p, f_p, ok := string_prefix(l.src[i:j])
				if ok {
					if f_p {
						i = scan_fstring(l, j, raw_p, depth + 1)
					} else {
						i = scan_plain_string(l, j)
					}
					continue
				}
			}
			i = j
		case '(', '[', '{':
			if level >= MAX_LEVEL {
				fatal(u32(i), "too many nested parentheses")
			}
			opened[level] = c
			level += 1
			i += 1
		case ')', ']', '}':
			if level == 0 {
				if c == '}' {
					return i + 1
				}
				fatal(u32(i), "f-string: unmatched '%c'", rune(c))
			}
			level -= 1
			if !brackets_match(opened[level], c) {
				fatal(
					u32(i),
					"f-string: closing parenthesis '%c' does not match opening parenthesis '%c'",
					rune(c),
					rune(opened[level]),
				)
			}
			i += 1
		case ':':
			if level == 0 {
				return fstring_literal(l, i + 1, q, triple, raw, depth, true) + 1
			}
			i += 1
		case '!':
			i += 2 if at(l, i + 1) == '=' else 1
		case '#':
			i = line_end(l, i)
		case:
			i += 1
		}
	}
}

// A string prefix (`r`, `u`, `b`, `f`, `t`, `rb`, `br`, `fr`, `rf`, `tr`, `rt`, any case) -> its flags.
string_prefix :: proc(p: []byte) -> (raw: bool, fstr: bool, ok: bool) {
	saw_b, saw_r, saw_u, saw_f, saw_t: bool
	for ch in p {
		switch ch | 0x20 {
		case 'b':
			if saw_b || saw_u || saw_f || saw_t {
				return
			}
			saw_b = true
		case 'u':
			if saw_b || saw_u || saw_r || saw_f || saw_t {
				return
			}
			saw_u = true
		case 'r':
			if saw_r || saw_u {
				return
			}
			saw_r = true
		case 'f':
			if saw_f || saw_t || saw_b || saw_u {
				return
			}
			saw_f = true
		case 't':
			if saw_t || saw_f || saw_b || saw_u {
				return
			}
			saw_t = true
		case:
			return
		}
	}
	return saw_r, saw_f || saw_t, true
}

brackets_match :: proc(open: u8, close: u8) -> bool {
	return (open == '(' && close == ')') || (open == '[' && close == ']') || (open == '{' && close == '}')
}

// ---------------------------------------------------------------------------
// Lines
// ---------------------------------------------------------------------------

// The input ended while a line continuation was pending.
continuation_eof :: proc(l: ^Lexer, pos: int) -> ! {
	if l.level > 0 {
		unclosed := l.brackets[l.level - 1]
		fatal(unclosed.pos, "'%c' was never closed", rune(unclosed.ch))
	}
	fatal(u32(pos), "unexpected EOF while parsing")
}

// `p` is at a backslash outside a string. Returns the offset of the first byte of the next line.
continuation :: proc(l: ^Lexer, p: int) -> int {
	n := len(l.src)
	i := p + 1
	if at(l, i) == '\r' && at(l, i + 1) == '\n' {
		i += 1
	}
	if i >= n {
		continuation_eof(l, n)
	}
	if l.src[i] != '\n' {
		fatal(u32(i), "unexpected character after line continuation character")
	}
	i += 1
	if i >= n {
		continuation_eof(l, i - 1)
	}
	return i
}

// Reject a '\r' that is not part of '\r\n'.
check_carriage_returns :: proc(src: []byte) {
	for b, i in src {
		if b == '\r' && (i + 1 >= len(src) || src[i + 1] != '\n') {
			fatal(u32(i), "a lone carriage return ('\\r') is not supported as a line ending; use '\\n' or '\\r\\n'")
		}
	}
}

// Length of the operator at `p` (longest match), tracking brackets.
scan_operator :: proc(l: ^Lexer, p: int) -> int {
	c := l.src[p]
	n1 := at(l, p + 1)
	n2 := at(l, p + 2)
	switch c {
	case '(', '[', '{':
		if l.level >= MAX_LEVEL {
			fatal(u32(p), "too many nested parentheses")
		}
		l.brackets[l.level] = Bracket {
			ch  = c,
			pos = u32(p),
		}
		l.level += 1
	case ')', ']', '}':
		if l.level == 0 {
			fatal(u32(p), "unmatched '%c'", rune(c))
		}
		l.level -= 1
		opened := l.brackets[l.level]
		if !brackets_match(opened.ch, c) {
			open_line := line_of(l, int(opened.pos))
			if open_line != line_of(l, p) {
				fatal(
					u32(p),
					"closing parenthesis '%c' does not match opening parenthesis '%c' on line %d",
					rune(c),
					rune(opened.ch),
					open_line,
				)
			}
			fatal(u32(p), "closing parenthesis '%c' does not match opening parenthesis '%c'", rune(c), rune(opened.ch))
		}
	case '*', '/':
		if n1 == c {
			return 3 if n2 == '=' else 2 // ** **= // //=
		}
		if n1 == '=' {
			return 2
		}
	case '<', '>':
		if n1 == c {
			return 3 if n2 == '=' else 2 // << <<= >> >>=
		}
		if n1 == '=' || (c == '<' && n1 == '>') {
			return 2 // <= >= <>
		}
	case '-':
		if n1 == '=' || n1 == '>' {
			return 2
		}
	case '+', '%', '&', '|', '^', '@', '=', '!', ':':
		if n1 == '=' {
			return 2
		}
	case '.':
		if n1 == '.' && n2 == '.' {
			return 3
		}
	case '~', ',', ';', '$', '?', '`':
	case:
		fatal(u32(p), "invalid non-printable character U+%04X", u32(c))
	}
	return 1
}

import vmem "core:mem/virtual"

// Source bytes to tokens.
lex :: proc(src: []byte, begin := 0, in_field := false) -> #soa[dynamic]Token {
	n := len(src)
	l := Lexer {
		src = src,
	}

	capacity := (n - begin) + (n - begin) / 3 + 8 // see "Token count bound" above
	if uint(capacity) * size_of(Token) > ARRAY_RESERVE / 2 {
		fatal(0, "source file is too large")
	}
	tok_alloc := context.allocator if (fe_err_catch != nil && fe_err_catch.active) else vmem.arena_allocator(&token_arena)
	toks, alloc_err := make(#soa[dynamic]Token, 0, capacity, tok_alloc)
	arena_check(alloc_err)
	l.toks = toks
	l.capacity = capacity
	if in_field {
		// the text of a replacement field of an f-string (src/fstring_parse.odin): one logical line, as if inside brackets
		l.level = 1
		l.brackets[0] = Bracket {
			ch  = '(',
			pos = u32(begin),
		}
	} else {
		check_carriage_returns(src)
	}

	pos := begin
	at_bol := true // at the beginning of a physical line that starts a statement or continues brackets
	on_line := false // the logical line has a token (other than Indent/Dedent) and no Newline yet
	for {
		if at_bol {
			at_bol = false
			if l.level == 0 {
				// Measure the indentation.
				line_start := pos
				col, alt, cont_col := 0, 0, 0
				for pos < n {
					ch := src[pos]
					if ch == ' ' {
						col += 1
						alt += 1
						pos += 1
					} else if ch == '\t' {
						col = (col / 8 + 1) * 8
						alt += 1
						pos += 1
					} else if ch == '\f' {
						col = 0
						alt = 0
						pos += 1
					} else if ch == '\\' {
						if cont_col == 0 {
							cont_col = col
						}
						pos = continuation(&l, pos)
						line_start = pos
					} else {
						break
					}
				}
				first := at(&l, pos)
				if pos < n && (first == '#' || first == '\n' || first == '\r') || (pos >= n && pos > line_start) {
					// Blank or comment-only line: no tokens, no effect on the indentation.
					if first == '#' && pos < n {
						pos = line_end(&l, pos)
					}
					if pos < n {
						pos += 2 if src[pos] == '\r' else 1
					}
					at_bol = true
					continue
				}
				if cont_col != 0 {
					col = cont_col
					alt = cont_col
				}
				top := l.indent
				if col == int(l.ind_col[top]) {
					if alt != int(l.ind_alt[top]) {
						fatal(u32(pos), "inconsistent use of tabs and spaces in indentation")
					}
				} else if col > int(l.ind_col[top]) {
					if top + 1 >= MAX_INDENT {
						fatal(u32(pos), "too many levels of indentation")
					}
					if alt <= int(l.ind_alt[top]) {
						fatal(u32(pos), "inconsistent use of tabs and spaces in indentation")
					}
					l.indent += 1
					l.ind_col[l.indent] = u32(col)
					l.ind_alt[l.indent] = u32(alt)
					emit(&l, .Indent, line_start, pos)
				} else {
					dedents := 0
					for l.indent > 0 && col < int(l.ind_col[l.indent]) {
						l.indent -= 1
						dedents += 1
					}
					if col != int(l.ind_col[l.indent]) {
						fatal(u32(line_end(&l, pos)), "unindent does not match any outer indentation level")
					}
					if alt != int(l.ind_alt[l.indent]) {
						fatal(u32(pos), "inconsistent use of tabs and spaces in indentation")
					}
					for _ in 0 ..< dedents {
						emit(&l, .Dedent, pos, pos)
					}
				}
			}
		}

		for pos < n && (src[pos] == ' ' || src[pos] == '\t' || src[pos] == '\f') {
			pos += 1
		}
		if pos >= n {
			if in_field && l.level == 1 {
				emit(&l, .Endmarker, n, n)
				break
			}
			if l.level > 0 {
				unclosed := l.brackets[l.level - 1]
				fatal(unclosed.pos, "'%c' was never closed", rune(unclosed.ch))
			}
			if on_line {
				emit(&l, .Newline, n, n) // the implicit newline of the last line
				on_line = false
				at_bol = true // the indentation code then emits the Dedents
				continue
			}
			emit(&l, .Endmarker, n, n)
			break
		}

		start := pos
		c := src[pos]
		switch {
		case c == '#':
			pos = line_end(&l, pos)
			continue
		case c == '\n' || c == '\r':
			pos += 2 if c == '\r' else 1
			at_bol = true
			if l.level == 0 && on_line {
				emit(&l, .Newline, start, pos)
				on_line = false
			}
			continue
		case c == '\\':
			pos = continuation(&l, pos)
			continue
		case is_ident_start(c):
			// Name, or a string with a prefix (r, u, b, f, t, rb, br, fr, rf, tr, rt in any case)
			j := pos
			saw_b, saw_r, saw_u, saw_f, saw_t, is_string: bool
			for j < n {
				lc := src[j] | 0x20
				if lc == 'b' && !(saw_b || saw_u || saw_f || saw_t) {
					saw_b = true
				} else if lc == 'u' && !(saw_b || saw_u || saw_r || saw_f || saw_t) {
					saw_u = true
				} else if lc == 'r' && !(saw_r || saw_u) {
					saw_r = true
				} else if lc == 'f' && !(saw_f || saw_t || saw_b || saw_u) {
					saw_f = true
				} else if lc == 't' && !(saw_t || saw_f || saw_b || saw_u) {
					saw_t = true
				} else {
					break
				}
				j += 1
				if at(&l, j) == '"' || at(&l, j) == '\'' {
					is_string = true
					break
				}
			}
			if is_string {
				l.str_start = start
				l.in_fstring = saw_f || saw_t
				if saw_f || saw_t {
					pos = scan_fstring(&l, j, saw_r, 0)
				} else {
					pos = scan_plain_string(&l, j)
				}
				emit(&l, .String, start, pos)
			} else {
				for j < n && is_ident_char(src[j]) {
					j += 1
				}
				pos = j
				emit(&l, .Name, start, pos)
			}
		case is_digit(c) || (c == '.' && is_digit(at(&l, pos + 1))):
			pos = scan_number(&l, pos)
			emit(&l, .Number, start, pos)
		case c == '"' || c == '\'':
			l.str_start = start
			l.in_fstring = false
			pos = scan_plain_string(&l, pos)
			emit(&l, .String, start, pos)
		case:
			pos += scan_operator(&l, pos)
			emit(&l, .Op, start, pos)
		}
		on_line = true
	}

	if !in_field {
		free_all(context.temp_allocator)
	}
	return l.toks
}
