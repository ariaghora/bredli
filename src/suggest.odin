package main

// CPython's "Did you mean" for a keyword argument no parameter has (_Py_CalculateSuggestions in Python/suggestions.c). The same algorithm is
// kw_lev / kw_unexpected in runtime/rt_sig.inc, which the run-time binding of a call through a value uses: Levenshtein distance over the
// bytes where a move costs 2 and a change of ASCII case 1, at most (len + len + 3) * 2 / 6 apart, names longer than 40 bytes are never
// close, the first best name wins.

suggest_lower :: proc(c: u8) -> u8 {
	if c >= 'A' && c <= 'Z' {
		return c + ('a' - 'A')
	}
	return c
}

suggest_distance :: proc(a_in: string, b_in: string, maxc: int) -> int {
	a, b := a_in, b_in
	for len(a) > 0 && len(b) > 0 && a[0] == b[0] {
		a, b = a[1:], b[1:]
	}
	for len(a) > 0 && len(b) > 0 && a[len(a) - 1] == b[len(b) - 1] {
		a, b = a[:len(a) - 1], b[:len(b) - 1]
	}
	if len(a) == 0 || len(b) == 0 {
		return (len(a) + len(b)) * 2
	}
	if len(a) > 40 || len(b) > 40 {
		return maxc + 1
	}
	if len(b) < len(a) {
		a, b = b, a
	}
	if (len(b) - len(a)) * 2 > maxc {
		return maxc + 1
	}
	buf: [40]int
	for i in 0 ..< len(a) {
		buf[i] = (i + 1) * 2
	}
	result := 0
	for bi in 0 ..< len(b) {
		code := b[bi]
		dist := bi * 2
		minimum := max(int)
		result = dist
		for i in 0 ..< len(a) {
			cost := 2
			if code == a[i] {
				cost = 0
			} else if suggest_lower(code) == suggest_lower(a[i]) {
				cost = 1
			}
			sub := dist + cost
			dist = buf[i]
			insdel := min(result, dist) + 2
			result = min(insdel, sub)
			buf[i] = result
			minimum = min(minimum, result)
		}
		if minimum > maxc {
			return maxc + 1
		}
	}
	return result
}

// The name of `names` closest to `bad`, if CPython offers one.
suggest_name :: proc(bad: string, names: []string) -> (string, bool) {
	if len(names) >= 750 {
		return "", false
	}
	best := ""
	found := false
	best_d := max(int)
	for it in names {
		if it == bad {
			continue
		}
		max_d := (len(bad) + len(it) + 3) * 2 / 6
		if best_d - 1 < max_d {
			max_d = best_d - 1
		}
		d := suggest_distance(bad, it, max_d)
		if d > max_d {
			continue
		}
		if !found || d < best_d {
			best, found, best_d = it, true, d
		}
	}
	return best, found
}
