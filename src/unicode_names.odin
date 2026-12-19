package main

import "base:runtime"
import "core:fmt"
import "core:strings"
import "core:sync"
import "core:unicode/utf8"

// Compile-time Unicode character name lookup for `\N{...}` string escapes (Unicode 17.0.0, matching CPython 3.15.3).
// Lazily decodes `src/unicode_names.dat` on the first `\N{...}` escape so files without `\N{...}` pay zero startup cost.

@(private = "file")
UN_DATA :: #load("unicode_names.dat", string)

@(private = "file")
UN_TOK_N1 :: 44
@(private = "file")
UN_TOK_N2_LEADS :: 44
@(private = "file")
UN_TOK_N2_CAP :: UN_TOK_N2_LEADS * 90

@(private = "file")
Un_Algo_Range :: struct {
	lo:     u32,
	hi:     u32,
	prefix: string,
}

@(private = "file")
UN_HANGUL_L := [19]string {
	"G", "GG", "N", "D", "DD", "R", "M", "B", "BB", "S",
	"SS", "", "J", "JJ", "C", "K", "T", "P", "H",
}
@(private = "file")
UN_HANGUL_V := [21]string {
	"A", "AE", "YA", "YAE", "EO", "E", "YEO", "YE", "O", "WA", "WAE",
	"OE", "YO", "U", "WEO", "WE", "WI", "YU", "EU", "YI", "I",
}
@(private = "file")
UN_HANGUL_T := [28]string {
	"", "G", "GG", "GS", "N", "NJ", "NH", "D", "L", "LG",
	"LM", "LB", "LS", "LT", "LP", "LH", "M", "B", "BS", "S",
	"SS", "NG", "J", "C", "K", "T", "P", "H",
}

@(private = "file")
un_inited: bool
@(private = "file")
un_init_mu: sync.Mutex
@(private = "file")
un_cp_map: map[string]rune
@(private = "file")
un_seq_map: map[string]string
@(private = "file")
un_algo_ranges: [dynamic]Un_Algo_Range

@(private = "file")
un_parse_hex :: proc(s: string) -> (u32, bool) {
	if len(s) == 0 || len(s) > 8 {
		return 0, false
	}
	v: u32
	for i := 0; i < len(s); i += 1 {
		c := s[i]
		d: u32
		if c >= '0' && c <= '9' {
			d = u32(c - '0')
		} else if c >= 'A' && c <= 'F' {
			d = u32(c - 'A' + 10)
		} else {
			return 0, false
		}
		v = (v << 4) | d
	}
	return v, true
}

@(private = "file")
un_init :: proc() {
	if sync.atomic_load(&un_inited) {
		return
	}
	sync.mutex_lock(&un_init_mu)
	defer sync.mutex_unlock(&un_init_mu)
	if un_inited {
		return
	}
	saved_alloc := context.allocator
	context.allocator = runtime.heap_allocator()
	defer {
		context.allocator = saved_alloc
		sync.atomic_store(&un_inited, true)
	}

	dec: [128]int
	for i := 0; i < 128; i += 1 {
		dec[i] = -1
	}
	idx := 0
	for c := 33; c < 127; c += 1 {
		if c == '"' || c == '\\' || c == '?' || c == '`' {
			continue
		}
		dec[c] = idx
		idx += 1
	}

	data := UN_DATA
	nl1 := strings.index_byte(data, '\n')
	words_line := data[:nl1]
	rest := data[nl1 + 1:]
	nl2 := strings.index_byte(rest, '\n')
	names_line := rest[:nl2]
	rest = rest[nl2 + 1:]
	nl3 := strings.index_byte(rest, '\n')
	cps_line := rest[:nl3]
	rest = rest[nl3 + 1:]

	// Split word dictionary (slices into UN_DATA, zero copy).
	words := make([dynamic]string, 0, 14000)
	ws := 0
	for i := 0; i <= len(words_line); i += 1 {
		if i == len(words_line) || words_line[i] == ' ' {
			append(&words, words_line[ws:i])
			ws = i + 1
		}
	}

	un_cp_map = make(map[string]rune, 36000)
	un_seq_map = make(map[string]string, 512)
	un_algo_ranges = make([dynamic]Un_Algo_Range, 0, 24)

	// Decode tokenized official names + delta-VLQ codepoints.
	var_buf: strings.Builder
	strings.builder_init(&var_buf, 0, 160)
	ni := 0
	ci := 0
	cur_cp: u32 = 0
	for ni < len(names_line) {
		// Decode delta VLQ codepoint.
		delta: u32 = 0
		mult: u32 = 1
		for ci < len(cps_line) {
			d := dec[cps_line[ci]]
			ci += 1
			if d >= 45 {
				delta += u32(d - 45) * mult
				mult *= 45
			} else {
				delta += u32(d) * mult
				break
			}
		}
		cur_cp += delta

		strings.builder_reset(&var_buf)
		first := true
		for ni < len(names_line) && names_line[ni] != ' ' {
			d0 := dec[names_line[ni]]
			ni += 1
			wid: int
			if d0 < UN_TOK_N1 {
				wid = d0
			} else if d0 < UN_TOK_N1 + UN_TOK_N2_LEADS {
				d1 := dec[names_line[ni]]
				ni += 1
				wid = UN_TOK_N1 + (d0 - UN_TOK_N1) * 90 + d1
			} else {
				d1 := dec[names_line[ni]]
				d2 := dec[names_line[ni + 1]]
				ni += 2
				wid = UN_TOK_N1 + UN_TOK_N2_CAP + (d0 - UN_TOK_N1 - UN_TOK_N2_LEADS) * 8100 + d1 * 90 + d2
			}
			if !first {
				strings.write_byte(&var_buf, ' ')
			}
			first = false
			strings.write_string(&var_buf, words[wid])
		}
		if ni < len(names_line) && names_line[ni] == ' ' {
			ni += 1
		}
		un_cp_map[strings.clone(strings.to_string(var_buf))] = rune(cur_cp)
	}

	// Parse algorithmic ranges (A:), aliases (L:), and named sequences (S:).
	pos := 0
	for pos < len(rest) {
		end := pos
		for end < len(rest) && rest[end] != '\n' {
			end += 1
		}
		line := rest[pos:end]
		pos = end + 1
		if len(line) < 3 {
			continue
		}
		switch line[0] {
		case 'A':
			body := line[2:]
			dash := strings.index_byte(body, '-')
			colon := strings.index_byte(body, ':')
			if dash > 0 && colon > dash {
				lo, ok1 := un_parse_hex(body[:dash])
				hi, ok2 := un_parse_hex(body[dash + 1:colon])
				if ok1 && ok2 {
					append(&un_algo_ranges, Un_Algo_Range{lo = lo, hi = hi, prefix = body[colon + 1:]})
				}
			}
		case 'L':
			body := line[2:]
			tab := strings.index_byte(body, '\t')
			if tab > 0 {
				if cp, ok := un_parse_hex(body[tab + 1:]); ok {
					un_cp_map[body[:tab]] = rune(cp)
				}
			}
		case 'S':
			body := line[2:]
			tab := strings.index_byte(body, '\t')
			if tab > 0 {
				nm := body[:tab]
				cp_list := body[tab + 1:]
				strings.builder_reset(&var_buf)
				s := 0
				for j := 0; j <= len(cp_list); j += 1 {
					if j == len(cp_list) || cp_list[j] == ',' {
						if cp, ok := un_parse_hex(cp_list[s:j]); ok {
							strings.write_rune(&var_buf, rune(cp))
						}
						s = j + 1
					}
				}
				un_seq_map[nm] = strings.clone(strings.to_string(var_buf))
			}
		}
	}
}

@(private = "file")
un_is_hangul_vowel :: proc(c: u8) -> bool {
	return c == 'A' || c == 'E' || c == 'I' || c == 'O' || c == 'U' || c == 'W' || c == 'Y'
}

@(private = "file")
un_parse_hangul :: proc(s: string) -> (rune, bool) {
	if len(s) == 0 || len(s) > 12 {
		return 0, false
	}
	i := 0
	for i < len(s) && !un_is_hangul_vowel(s[i]) {
		i += 1
	}
	l_part := s[:i]
	v_start := i
	for i < len(s) && un_is_hangul_vowel(s[i]) {
		i += 1
	}
	v_part := s[v_start:i]
	t_part := s[i:]
	if len(v_part) == 0 {
		return 0, false
	}
	li, vi, ti := -1, -1, -1
	for name, k in UN_HANGUL_L {
		if name == l_part {
			li = k
			break
		}
	}
	if li < 0 { return 0, false }
	for name, k in UN_HANGUL_V {
		if name == v_part {
			vi = k
			break
		}
	}
	if vi < 0 { return 0, false }
	for name, k in UN_HANGUL_T {
		if name == t_part {
			ti = k
			break
		}
	}
	if ti < 0 { return 0, false }
	return rune(0xAC00 + (li * 21 + vi) * 28 + ti), true
}

@(private = "file")
un_parse_algo_hex :: proc(s: string) -> (u32, bool) {
	if len(s) < 4 || len(s) > 6 {
		return 0, false
	}
	cp, ok := un_parse_hex(s)
	if !ok || cp > 0x10FFFF {
		return 0, false
	}
	// Reject leading zeros (e.g. 04E00) matching CPython.
	chk := fmt.tprintf("%04X", cp)
	if chk != s {
		return 0, false
	}
	return cp, true
}

// Look up a Unicode character name (case-insensitive ASCII, matching CPython 3.15.3 `\N{...}`).
// Writes the resulting UTF-8 sequence into `out` and returns true if found.
unicode_name_write :: proc(out: ^strings.Builder, raw_name: string) -> bool {
	if len(raw_name) == 0 || len(raw_name) >= 160 {
		return false
	}
	buf: [160]u8
	for i := 0; i < len(raw_name); i += 1 {
		c := raw_name[i]
		if c == 0 || c >= 0x80 {
			return false
		}
		if c >= 'a' && c <= 'z' {
			c = c - ('a' - 'A')
		}
		buf[i] = c
	}
	up := string(buf[:len(raw_name)])

	// 1. Hangul algorithmic syllables
	if strings.has_prefix(up, "HANGUL SYLLABLE ") {
		if cp, ok := un_parse_hangul(up[len("HANGUL SYLLABLE "):]); ok {
			encoded, n := utf8.encode_rune(cp)
			strings.write_bytes(out, encoded[:n])
			return true
		}
		return false
	}

	un_init()

	// 2. Hex algorithmic ranges (CJK, Tangut, Khitan, Nushu, Egyptian)
	for r in un_algo_ranges {
		if strings.has_prefix(up, r.prefix) {
			if cp, ok := un_parse_algo_hex(up[len(r.prefix):]); ok && cp >= r.lo && cp <= r.hi {
				encoded, n := utf8.encode_rune(rune(cp))
				strings.write_bytes(out, encoded[:n])
				return true
			}
		}
	}

	// 3. Official names & NameAliases
	if cp, ok := un_cp_map[up]; ok {
		encoded, n := utf8.encode_rune(cp)
		strings.write_bytes(out, encoded[:n])
		return true
	}

	return false
}
