package main

import "core:strings"

// F-strings, parser side (milestone 3, item 4). The lexer returns an f-string as ONE String token (it found the end with
// scan_fstring). Here the token body is split the way CPython 3.12 (PEP 701) does it:
//   literal text      escapes decoded like a plain string (p_decode_body); `{{` is `{` and `}}` is `}`; a backslash before a
//                     brace is a literal backslash (`\{x}` is a backslash and the field x); in a raw f-string no escape is decoded;
//   {expr}            `expr` is found with the same bracket / string / comment scan as the lexer (the quote may be reused inside
//                     the field, fields nest, a triple-quoted f-string may break the field over several lines) and parsed by lexing
//                     the source slice (`lex(source[:end], start, true)`: offsets stay valid in `source`) and running the
//                     expression parser on it (a comma list is a tuple, `f'{1, 2}'`);
//   {expr=}           the debug form: the source text of the field up to and including the `=` and the white space after it
//                     is literal text before the value; without a conversion and without a format spec (`:` absent) the
//                     conversion is `!r`;
//   {expr!r} !s !a    a conversion (white space may follow the letter);
//   {expr:spec}       the spec is literal text with nested fields (`{x:{w}.{p}f}`), to any depth.
// The result is plain nodes: literal pieces are Str_Lit, a field is `<format>(expr, spec, conv)` (see src/fstring.odin; the name
// cannot be written in a program), the pieces are joined with `+`, adjacent plain and f-string literals are merged.

Fs_Parts :: struct {
	nodes:     [dynamic]u32, // finished pieces: Str_Lit and field calls
	lit:       strings.Builder, // the literal text since the last piece
	t_strings: [dynamic]u32, // PEP 750 t-string literal segments
	t_interps: [dynamic]u32, // PEP 750 t-string Interpolation calls
}

Fs_Ctx :: struct {
	end:     int, // offset in `source` of the end of the string body
	raw:     bool,
	is_tstr: bool,
	lx:      Lexer, // scan_plain_string / scan_fstring need one
}

fs_new_parts :: proc() -> Fs_Parts {
	return Fs_Parts {
		nodes = make([dynamic]u32, 0, 8, context.temp_allocator),
		lit = strings.builder_make(context.temp_allocator),
		t_strings = make([dynamic]u32, 0, 8, context.temp_allocator),
		t_interps = make([dynamic]u32, 0, 8, context.temp_allocator),
	}
}

// Does the String token carry an `f` in its prefix?
fs_is_fstring :: proc(tok: int) -> bool {
	text := token_text(tok)
	for j in 0 ..< len(text) {
		c := text[j]
		if c == '\'' || c == '"' {
			return false
		}
		if c == 'f' || c == 'F' {
			return true
		}
	}
	return false
}

// Does the String token carry a `t` in its prefix (PEP 750 template string)?
fs_is_tstring :: proc(tok: int) -> bool {
	text := token_text(tok)
	for j in 0 ..< len(text) {
		c := text[j]
		if c == '\'' || c == '"' {
			return false
		}
		if c == 't' || c == 'T' {
			return true
		}
	}
	return false
}

// Build a PEP 750 Template node from accumulated t-string segments and interpolations.
ts_join :: proc(ps: ^Fs_Parts, pos: u32) -> u32 {
	append(&ps.t_strings, p_mk(.Str_Lit, pos, intern(strings.to_string(ps.lit))))
	strings.builder_reset(&ps.lit)
	strs_tup := p_mk(.Tuple_Display, pos, list_add(ps.t_strings[:]))
	ips_tup := p_mk(.Tuple_Display, pos, list_add(ps.t_interps[:]))
	callee := p_mk(.Name, pos, intern("__canopy_template"))
	return p_mk(.Call, pos, callee, list_add([]u32{strs_tup, ips_tup}))
}
fs_flush :: proc(ps: ^Fs_Parts, pos: u32) {
	if strings.builder_len(ps.lit) > 0 {
		append(&ps.nodes, p_mk(.Str_Lit, pos, intern(strings.to_string(ps.lit))))
		strings.builder_reset(&ps.lit)
	}
}

// All pieces as one str expression: a Str_Lit, a field call, or a left-leaning chain of `+`.
fs_join :: proc(ps: ^Fs_Parts, pos: u32) -> u32 {
	fs_flush(ps, pos)
	if len(ps.nodes) == 0 {
		return p_mk(.Str_Lit, pos, intern(""))
	}
	acc := ps.nodes[0]
	for k in 1 ..< len(ps.nodes) {
		acc = node_add(Node{kind = .Binary, op = .Add, pos = pos, a = acc, b = ps.nodes[k]})
	}
	return acc
}

fs_is_space :: proc(c: u8) -> bool {
	return c == ' ' || c == '\t' || c == '\n' || c == '\r' || c == '\f'
}

// Adds the f-string token `tok` to ps.
fs_token :: proc(tok: int, ps: ^Fs_Parts) {
	fs_token_ex(tok, ps, false)
}

// Adds the t-string token `tok` to ps.
ts_token :: proc(tok: int, ps: ^Fs_Parts) {
	fs_token_ex(tok, ps, true)
}

fs_token_ex :: proc(tok: int, ps: ^Fs_Parts, is_tstr: bool) {
	text := token_text(tok)
	pos := int(p_tok_pos(tok))
	raw := false
	j := 0
	for j < len(text) && text[j] != '\'' && text[j] != '"' {
		if text[j] == 'r' || text[j] == 'R' {
			raw = true
		}
		j += 1
	}
	if j >= len(text) {
		p_fail(u32(pos), "invalid syntax")
	}
	q := text[j]
	body_start := j + 1
	body_end := len(text) - 1
	if len(text) - j >= 6 && text[j + 1] == q && text[j + 2] == q {
		body_start = j + 3
		body_end = len(text) - 3
	}
	c := Fs_Ctx {
		end = pos + body_end,
		raw = raw,
		is_tstr = is_tstr,
		lx = Lexer{src = source, str_start = pos},
	}
	fs_literal(&c, ps, pos + body_start, false)
}

fs_decode_run :: proc(c: ^Fs_Ctx, ps: ^Fs_Parts, from, to: int) {
	if to > from {
		p_decode_body(&ps.lit, string(source[from:to]), u32(from), c.raw)
	}
}

// Literal text from i0 on, with its fields. At the top level it runs to the end of the body and returns it; in a format spec
// (`in_spec`) it returns the offset of the '}' that ends the spec.
fs_literal :: proc(c: ^Fs_Ctx, ps: ^Fs_Parts, i0: int, in_spec: bool, depth: int = 0) -> int {
	i := i0
	run := i0
	for i < c.end {
		ch := source[i]
		switch ch {
		case '\\':
			j := i + 1
			if j + 1 < c.end && source[j] == '\r' && source[j + 1] == '\n' {
				j += 1
			}
			nxt := source[j] if j < c.end else 0
			if nxt == '{' || nxt == '}' {
				fs_decode_run(c, ps, run, i)
				strings.write_byte(&ps.lit, '\\')
				i += 1
				run = i
			} else if c.raw {
				i += 1
			} else if nxt == 'N' && j + 1 < c.end && source[j + 1] == '{' {
				k := j + 2 // \N{NAME}: the braces belong to the escape (the decoder rejects it)
				for k < c.end && source[k] != '}' && source[k] != '\n' {
					k += 1
				}
				i = k + 1 if k < c.end && source[k] == '}' else k
			} else {
				i = j + 1
			}
		case '{':
			if !in_spec && i + 1 < c.end && source[i + 1] == '{' {
				fs_decode_run(c, ps, run, i)
				strings.write_byte(&ps.lit, '{')
				i += 2
				run = i
			} else {
				fs_decode_run(c, ps, run, i)
				i = fs_field(c, ps, i + 1, depth)
				run = i
			}
		case '}':
			if in_spec {
				fs_decode_run(c, ps, run, i)
				return i
			}
			if i + 1 < c.end && source[i + 1] == '}' {
				fs_decode_run(c, ps, run, i)
				strings.write_byte(&ps.lit, '}')
				i += 2
				run = i
			} else {
				fatal(u32(i), "f-string: single '}' is not allowed")
			}
		case:
			i += 1
		}
	}
	fs_decode_run(c, ps, run, i)
	if in_spec {
		fatal(u32(c.lx.str_start), "f-string: expecting '}'")
	}
	return i
}

// The end of the expression of a field that starts at i0: the offset of the first '}', ':', '!' (not `!=`) or debug '=' that is
// not inside brackets, a string or a comment. Same scan as the lexer's fstring_field.
fs_expr_end :: proc(c: ^Fs_Ctx, i0: int) -> int {
	level := 0
	i := i0
	for i < c.end {
		ch := source[i]
		switch ch {
		case '\'', '"':
			i = scan_plain_string(&c.lx, i)
		case 'a' ..= 'z', 'A' ..= 'Z', '_', 0x80 ..= 0xff:
			j := i
			for j < c.end && is_ident_char(source[j]) {
				j += 1
			}
			quote := at(&c.lx, j)
			if (quote == '"' || quote == '\'') && j - i <= 2 {
				raw_p, f_p, ok := string_prefix(source[i:j])
				if ok {
					if f_p {
						i = scan_fstring(&c.lx, j, raw_p, 1)
					} else {
						i = scan_plain_string(&c.lx, j)
					}
					continue
				}
			}
			i = j
		case '(', '[', '{':
			level += 1
			i += 1
		case ')', ']', '}':
			if level == 0 {
				if ch == '}' {
					return i
				}
				fatal(u32(i), "f-string: unmatched '%c'", rune(ch))
			}
			level -= 1
			i += 1
		case ':':
			if level == 0 {
				return i
			}
			i += 1
		case '!':
			if at(&c.lx, i + 1) == '=' {
				i += 2
			} else if level == 0 {
				return i
			} else {
				i += 1
			}
		case '=':
			if level == 0 {
				prev := source[i - 1] if i > i0 else 0
				if at(&c.lx, i + 1) != '=' && prev != '=' && prev != '!' && prev != '<' && prev != '>' {
					return i
				}
			}
			i += 1
		case '#':
			i = line_end(&c.lx, i)
		case:
			i += 1
		}
	}
	fatal(u32(c.lx.str_start), "f-string: expecting '}'")
}

// Parses source[a:b] as an expression (or a comma list).
fs_parse_expr :: proc(a, b: int) -> u32 {
	saved := tokens
	saved_tok := p_tok
	tokens = lex(source[:b], a, true)
	p_tok = 0
	e := p_parse_exprs()
	if p_kind() != .Endmarker {
		p_unexpected()
	}
	tokens = saved
	p_tok = saved_tok
	return e
}

// A replacement field; i0 is after the '{'. Returns the offset after the matching '}'.
fs_field :: proc(c: ^Fs_Ctx, ps: ^Fs_Parts, i0: int, depth: int) -> int {
	if depth >= MAX_FSTRING_LEVEL {
		fatal(u32(i0), "f-string: expressions nested too deeply")
	}
	e := fs_expr_end(c, i0)
	blank := true
	for k in i0 ..< e {
		if !fs_is_space(source[k]) {
			blank = false
		}
	}
	if blank {
		fatal(u32(i0), "f-string: valid expression required before '%c'", rune(source[e]))
	}
	expr_end := e
	expr := fs_parse_expr(i0, e)
	debug_text := ""
	if source[e] == '=' {
		k := e + 1
		for k < c.end && fs_is_space(source[k]) {
			k += 1
		}
		debug_text = string(source[i0:k])
		e = k
		if e >= c.end || (source[e] != '!' && source[e] != ':' && source[e] != '}') {
			fatal(u32(e), "f-string: expecting '!', or ':', or '}'")
		}
	}
	conv := 0
	if source[e] == '!' {
		switch at(&c.lx, e + 1) {
		case 'r':
			conv = 1
		case 's':
			conv = 2
		case 'a':
			conv = 3
		case:
			fatal(u32(e), "f-string: invalid conversion character: expected 's', 'r', or 'a'")
		}
		e += 2
		for e < c.end && fs_is_space(source[e]) {
			e += 1
		}
		if e >= c.end || (source[e] != ':' && source[e] != '}') {
			fatal(u32(e), "f-string: expecting '}'")
		}
	}
	spec_node := u32(0)
	if e < c.end && source[e] == ':' {
		sp := fs_new_parts()
		spec_ctx := c^
		spec_ctx.is_tstr = false
		e = fs_literal(&spec_ctx, &sp, e + 1, true, depth + 1)
		spec_node = fs_join(&sp, u32(i0))
	}
	if e >= c.end || source[e] != '}' {
		fatal(u32(e), "f-string: expecting '}'")
	}
	if len(debug_text) > 0 {
		strings.write_string(&ps.lit, debug_text)
		if conv == 0 && spec_node == 0 {
			conv = 1 // CPython: `=` without a conversion and without a format spec means !r
		}
	}
	if spec_node == 0 {
		spec_node = p_mk(.Str_Lit, u32(i0), intern(""))
	}
	if c.is_tstr {
		// Flush literal text (even if empty) so len(strings) == len(interpolations) + 1.
		append(&ps.t_strings, p_mk(.Str_Lit, u32(i0), intern(strings.to_string(ps.lit))))
		strings.builder_reset(&ps.lit)
		expr_raw := p_mk(.Str_Lit, u32(i0), intern(string(source[i0:expr_end])))
		conv_node: u32
		switch conv {
		case 1: conv_node = p_mk(.Str_Lit, u32(i0), intern("r"))
		case 2: conv_node = p_mk(.Str_Lit, u32(i0), intern("s"))
		case 3: conv_node = p_mk(.Str_Lit, u32(i0), intern("a"))
		case:   conv_node = p_mk(.None_Lit, u32(i0))
		}
		callee := p_mk(.Name, u32(i0), intern("__canopy_interp"))
		iargs := [4]u32{expr, expr_raw, conv_node, spec_node}
		append(&ps.t_interps, p_mk(.Call, u32(i0), callee, list_add(iargs[:])))
		return e + 1
	}
	fs_flush(ps, u32(i0))
	callee := p_mk(.Name, u32(i0), intern("<format>"))
	args := [3]u32{expr, spec_node, p_int_lit(u32(i0), u64(conv))}
	append(&ps.nodes, p_mk(.Call, u32(i0), callee, list_add(args[:])))
	return e + 1
}
