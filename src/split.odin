package main

import "core:strings"

// Splitting the emitted C into one file per Python module (docs/DESIGN.md, "Faster builds").
//
// emit_c writes the whole program as one C text. split_program cuts that text into top-level items and gives each
// definition (function or variable) to the file of the module whose name it carries (`__canopy_m<N>_` in the C name,
// `canopy_m<N>_` for the module's start-up function; no tag means the main file, module 0). Every file starts with the
// runtime header and then holds, from the declarations of the whole program, exactly those that the file mentions
// (directly or through the types of the others): struct definitions, function prototypes and `extern` variables.
// The `static` of every function and variable is dropped, because another file may use it.
//
// Why this is safe: where an item goes cannot change what the program does, only how much each file holds, and the
// file that is compiled is exactly the text that its cache key hashes (src/cache.odin), so no object is ever reused for
// a different text. The text that emit_c makes has a regular shape, and anything this file does not recognise
// (a preprocessor line other than #include, #pragma, #define and #undef, a typedef, a declaration over several lines,
// a function pointer variable, ...) makes split_program return ok = false: the driver then compiles the program as one
// file, as it always did.

Split_Unit :: struct {
	owner: int, // index of the module whose code this file holds (0: the main file)
	text:  string, // the whole C file
	full_text: string, // the file with every declaration it mentions, when that differs from `text` ("" otherwise)
}

Split_Kind :: enum {
	Type, // a struct definition: only in the declarations
	Proto, // a prototype that has no body here: only in the declarations
	Func, // a function with its body
	Var, // a variable with its definition
}

Split_Item :: struct {
	kind:  Split_Kind,
	name:  string, // the declared name
	owner: int,
	body:  string, // the text that goes into the file of its owner (Func and Var), else ""
	decl:  string, // the declaration that other files see
}

Split_Decl :: struct {
	name:     string,
	text:     string,
	mentions: []string, // the identifiers of `text`
	droppable: bool, // a variable or function of the main file (`py_...`): the file of another module does not need it
}

// The module number in a C name: `py___canopy_m5_x` gives 5, `canopy_m5_init_0` gives 5, and a name without that tag gives 0.
split_tag_owner :: proc(name: string) -> int {
	marker :: "canopy_m"
	at := strings.index(name, marker)
	if at < 0 {
		return 0
	}
	i := at + len(marker)
	n := 0
	digits := 0
	for i < len(name) && name[i] >= '0' && name[i] <= '9' {
		n = n * 10 + int(name[i] - '0')
		digits += 1
		i += 1
		if digits > 9 {
			return 0
		}
	}
	if digits == 0 || i >= len(name) || name[i] != '_' {
		return 0
	}
	if owner, found := ld_tag_owner[n]; found {
		return owner
	}
	return 0
}

split_ident_byte :: proc(c: u8) -> bool {
	return c == '_' || (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || (c >= '0' && c <= '9')
}

// The distinct identifiers of `text` (a word may sit inside a string or a comment: that only adds a declaration).
split_idents :: proc(text: string) -> []string {
	seen := make(map[string]struct{})
	out := make([dynamic]string)
	i := 0
	for i < len(text) {
		c := text[i]
		if split_ident_byte(c) && !(c >= '0' && c <= '9') {
			start := i
			for i < len(text) && split_ident_byte(text[i]) {
				i += 1
			}
			word := text[start:i]
			if word not_in seen {
				seen[word] = {}
				append(&out, word)
			}
		} else if c >= '0' && c <= '9' {
			for i < len(text) && split_ident_byte(text[i]) {
				i += 1
			}
		} else {
			i += 1
		}
	}
	return out[:]
}

// The identifier that ends `text` before trailing spaces ("", when there is none).
split_last_ident :: proc(text: string) -> string {
	end := len(text)
	for end > 0 && text[end - 1] == ' ' {
		end -= 1
	}
	start := end
	for start > 0 && split_ident_byte(text[start - 1]) {
		start -= 1
	}
	if start == end || (text[start] >= '0' && text[start] <= '9') {
		return ""
	}
	return text[start:end]
}

// The name of a variable declared by `head` (`rt_val *py_x`, `const char *const py_x__pn[]`, `rt_val py_x[2]`).
split_var_name :: proc(head: string) -> string {
	end := strings.index_byte(head, '[')
	if end < 0 {
		end = len(head)
	}
	return split_last_ident(head[:end])
}

split_unstatic :: proc(line: string) -> string {
	if strings.has_prefix(line, "static ") {
		return line[len("static "):]
	}
	return line
}

split_add_decl :: proc(pool: ^[dynamic]Split_Decl, by_name: ^map[string][dynamic]int, seen: ^map[string]struct{}, name, text: string, droppable: bool) {
	if text in seen^ {
		return
	}
	seen[text] = {}
	append(pool, Split_Decl{name = name, text = text, mentions = split_idents(text), droppable = droppable})
	if name not_in by_name^ {
		by_name[name] = make([dynamic]int)
	}
	list := &by_name[name]
	append(list, len(pool) - 1)
}

// Cut `c_text` into one file per module. ok = false: the text has a shape that is not handled, compile it as one file.
split_program :: proc(c_text: string) -> (units: []Split_Unit, ok: bool) {
	lines := strings.split_lines(c_text)
	preamble := make([dynamic]string)
	items := make([dynamic]Split_Item)
	front := make([dynamic]string) // `#define` lines and comments that wait for the item they belong to
	i := 0
	for i < len(lines) {
		if (len(items) & 255) == 0 && progress_stage_due() {
			progress_stage_update("splitting C (%d/%d lines)", i, len(lines))
		}
		line := lines[i]
		if line == "" {
			i += 1
			continue
		}
		if strings.has_prefix(line, "#include") || strings.has_prefix(line, "#pragma") {
			if len(items) > 0 || len(front) > 0 {
				return nil, false
			}
			append(&preamble, line)
			i += 1
			continue
		}
		if strings.has_prefix(line, "#define") {
			append(&front, line)
			i += 1
			continue
		}
		if strings.has_prefix(line, "#undef") {
			// the macros of a function end after it
			if len(items) == 0 || items[len(items) - 1].body == "" || len(front) > 0 {
				return nil, false
			}
			last := &items[len(items) - 1]
			last.body = strings.concatenate({last.body, line, "\n"})
			i += 1
			continue
		}
		if strings.has_prefix(line, "#") || strings.has_prefix(line, "}") || line[0] == ' ' || line[0] == '\t' {
			return nil, false
		}
		if strings.has_prefix(line, "/*") {
			if !strings.contains(line, "*/") {
				return nil, false
			}
			append(&front, line)
			i += 1
			continue
		}
		sig := split_unstatic(line)
		end := i // the last line of the item
		is_block := strings.has_suffix(sig, "{")
		if is_block {
			end = i + 1
			for end < len(lines) && !strings.has_prefix(lines[end], "}") {
				end += 1
			}
			if end >= len(lines) {
				return nil, false
			}
		} else if !strings.has_suffix(sig, ";") {
			return nil, false
		}
		item: Split_Item
		switch {
		case is_block && strings.has_prefix(sig, "struct ") && strings.has_suffix(sig, " {") && strings.count(sig, " ") == 2:
			if lines[end] != "};" {
				return nil, false
			}
			item = Split_Item {
				kind = .Type,
				name = sig[len("struct "):len(sig) - 2],
				decl = strings.join(lines[i:end + 1], "\n"),
			}
		case is_block && strings.has_suffix(sig, ") {"):
			p := strings.index_byte(sig, '(')
			if p < 0 || p + 1 >= len(sig) || sig[p + 1] == '*' {
				return nil, false
			}
			name := split_last_ident(sig[:p])
			if name == "" {
				return nil, false
			}
			parts := make([dynamic]string)
			append(&parts, ..front[:])
			append(&parts, sig)
			append(&parts, ..lines[i + 1:end + 1])
			item = Split_Item {
				kind  = .Func,
				name  = name,
				body  = strings.concatenate({strings.join(parts[:], "\n"), "\n"}),
				decl  = strings.concatenate({sig[:len(sig) - 2], ";"}),
			}
			clear(&front)
		case is_block && strings.has_suffix(sig, " = {"):
			head := sig[:len(sig) - len(" = {")]
			name := split_var_name(head)
			if name == "" || strings.contains(head, "(") || !strings.has_suffix(lines[end], ";") {
				return nil, false
			}
			parts := make([dynamic]string)
			append(&parts, ..front[:])
			append(&parts, sig)
			append(&parts, ..lines[i + 1:end + 1])
			item = Split_Item {
				kind = .Var,
				name = name,
				body = strings.concatenate({strings.join(parts[:], "\n"), "\n"}),
				decl = strings.concatenate({"extern ", head, ";"}),
			}
			clear(&front)
		case !is_block:
			p := strings.index_byte(sig, '(')
			eq := strings.index(sig, " = ")
			if eq >= 0 {
				head := sig[:eq]
				name := split_var_name(head)
				if name == "" || strings.contains(head, "(") {
					return nil, false
				}
				parts := make([dynamic]string)
				append(&parts, ..front[:])
				append(&parts, sig)
				item = Split_Item {
					kind = .Var,
					name = name,
					body = strings.concatenate({strings.join(parts[:], "\n"), "\n"}),
					decl = strings.concatenate({"extern ", head, ";"}),
				}
				clear(&front)
			} else if p >= 0 && strings.has_suffix(sig, ");") {
				if p + 1 >= len(sig) || sig[p + 1] == '*' {
					return nil, false
				}
				name := split_last_ident(sig[:p])
				if name == "" {
					return nil, false
				}
				item = Split_Item{kind = .Proto, name = name, decl = sig}
			} else {
				head := sig[:len(sig) - 1]
				name := split_var_name(head)
				if name == "" || p >= 0 {
					return nil, false
				}
				parts := make([dynamic]string)
				append(&parts, ..front[:])
				append(&parts, sig)
				item = Split_Item {
					kind = .Var,
					name = name,
					body = strings.concatenate({strings.join(parts[:], "\n"), "\n"}),
					decl = strings.concatenate({"extern ", head, ";"}),
				}
				clear(&front)
			}
		case:
			return nil, false
		}
		// comments in front of a declaration are dropped; a macro there would change the next item
		for f in front {
			if strings.has_prefix(f, "#") {
				return nil, false
			}
		}
		clear(&front)
		item.owner = split_tag_owner(item.name)
		append(&items, item)
		i = end + 1
	}
	if len(front) > 0 || len(preamble) == 0 {
		return nil, false
	}

	pool := make([dynamic]Split_Decl)
	by_name := make(map[string][dynamic]int)
	seen_decl := make(map[string]struct{})
	owners := make([dynamic]int)
	append(&owners, 0)
	for it in items {
		split_add_decl(&pool, &by_name, &seen_decl, it.name, it.decl, it.owner == 0 && it.kind != .Type && strings.has_prefix(it.name, "py_"))
		if it.kind == .Func || it.kind == .Var {
			found := false
			for o in owners {
				if o == it.owner {
					found = true
				}
			}
			if !found {
				append(&owners, it.owner)
			}
		}
	}
	slice_sort_ints(owners[:])

	out := make([dynamic]Split_Unit)
	if progress_mode != .Off && len(owners) > 1 {
		progress_stage_update("splitting %d modules", len(owners))
	}
	for o, oi in owners {
		if progress_stage_due() {
			progress_stage_update("%d/%d modules", oi + 1, len(owners))
		}
		body := strings.builder_make()
		for it in items {
			if (it.kind == .Func || it.kind == .Var) && it.owner == o {
				strings.write_string(&body, it.body)
			}
		}
		body_text := strings.to_string(body)
		texts: [2]string // 0: every declaration the file mentions; 1: without those of the main file (not for the main file itself)
		for pass in 0 ..< 2 {
		need := make([]bool, len(pool))
		visited := make(map[string]struct{})
		work := make([dynamic]string)
		append(&work, ..split_idents(body_text))
		for len(work) > 0 {
			tok := pop(&work)
			if tok in visited {
				continue
			}
			visited[tok] = {}
			if list, found := by_name[tok]; found {
				for idx in list {
					if !need[idx] && !(pass == 1 && o != 0 && pool[idx].droppable) {
						need[idx] = true
						append(&work, ..pool[idx].mentions)
					}
				}
			}
		}
		file := strings.builder_make()
		for l in preamble {
			strings.write_string(&file, l)
			strings.write_string(&file, "\n")
		}
		strings.write_string(&file, "\n")
		for d, idx in pool {
			if need[idx] {
				strings.write_string(&file, d.text)
				strings.write_string(&file, "\n")
			}
		}
		strings.write_string(&file, "\n")
		strings.write_string(&file, body_text)
		texts[pass] = strings.to_string(file)
		}
		if texts[0] == texts[1] {
			append(&out, Split_Unit{owner = o, text = texts[0]})
		} else {
			append(&out, Split_Unit{owner = o, text = texts[1], full_text = texts[0]})
		}
	}
	return out[:], true
}

slice_sort_ints :: proc(a: []int) {
	for i in 1 ..< len(a) {
		j := i
		for j > 0 && a[j - 1] > a[j] {
			a[j - 1], a[j] = a[j], a[j - 1]
			j -= 1
		}
	}
}
