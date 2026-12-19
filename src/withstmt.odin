package main

import "core:fmt"

// ===========================================================================================================
// The with statement (F9). See docs/DESIGN.md "Generators". The parser rewrites it into the statements of PEP 343, so no later stage knows
// `with`, and a `with` inside a generator needs nothing of its own:
//
//     with M as t, N as u:  BODY            ==>     one rewrite per item, the first item outermost:
//
//     m = M                                          the manager (evaluated once)
//     v = __canopy_with_enter(m)                     looks up __exit__ and __enter__ (CPython's TypeError texts), calls __enter__
//     h = False
//     try:
//         t = v                                      the target: a name, an attribute, a subscript or a tuple pattern
//         BODY
//     except BaseException:
//         h = True
//         if __canopy_with_exit(m, __canopy_exc()): pass     __exit__(type, value, None); a true result suppresses the exception
//         else: raise
//     finally:
//         if h: pass
//         else: __canopy_with_exit_none(m)           __exit__(None, None, None) when the body ended normally, by return, break or continue
//
// The parenthesised form `with (M as t, N as u,):` is taken when the matching `)` is followed by `:`. The names m, v, h are hidden locals.
// ===========================================================================================================

P_With_Item :: struct {
	expr, target: u32,
}

// The statements of item k and, inside its try body, those of the items after it.
@(thread_local) p_with_async: bool // the with statement being parsed is an `async with` (set by p_parse_async)

// The hidden call of the with machinery; an `async with` awaits the result of the a-variant.
p_with_call :: proc(pos: u32, is_async: bool, what: string, args: ..u32) -> u32 {
	name := fmt.tprintf("__canopy_with_%s%s", "a" if is_async else "", what)
	call := p_mk(.Call, pos, p_mk(.Name, pos, intern(name)), cv_list(args))
	if is_async {
		return cv_call(pos, "__canopy_await", call)
	}
	return call
}

p_with_stmts :: proc(pos: u32, items: []P_With_Item, k: int, body: u32, is_async: bool) -> [dynamic]u32 {
	it := items[k]
	m := p_hidden_id()
	v := p_hidden_id()
	h := p_hidden_id()
	inner := body
	if k + 1 < len(items) {
		rest := p_with_stmts(pos, items, k + 1, body, is_async)
		inner = list_add(rest[:])
	}
	stmts := make([dynamic]u32, 0, 4, context.temp_allocator)
	append(&stmts, p_assign_node(pos, p_mk(.Name, pos, m), it.expr))
	append(&stmts, p_assign_node(pos, p_mk(.Name, pos, v), p_with_call(pos, is_async, "enter", p_mk(.Name, pos, m))))
	append(&stmts, p_assign_node(pos, p_mk(.Name, pos, h), p_mk(.Bool_Lit, pos, 0)))
	try_body := make([dynamic]u32, 0, 4, context.temp_allocator)
	if it.target != 0 {
		p_assign_value(it.target, p_mk(.Name, pos, v), &try_body)
	}
	append(&try_body, ..list_get(inner))
	exit_call := p_with_call(pos, is_async, "exit", p_mk(.Name, pos, m), cv_call(pos, "__canopy_exc"))
	handler_body := make([dynamic]u32, 0, 2, context.temp_allocator)
	append(&handler_body, p_assign_node(pos, p_mk(.Name, pos, h), p_mk(.Bool_Lit, pos, 1)))
	append(&handler_body, p_mk(.If, pos, exit_call, list_add([]u32{p_mk(.Pass, pos)}), list_add([]u32{p_mk(.Raise, pos)})))
	handler := p_mk(.Except_Handler, pos, p_mk(.Name, pos, intern("BaseException")), 0, list_add(handler_body[:]))
	leave := p_mk(.Expr_Stmt, pos, p_with_call(pos, is_async, "exit_none", p_mk(.Name, pos, m)))
	fin := p_mk(.If, pos, p_mk(.Name, pos, h), list_add([]u32{p_mk(.Pass, pos)}), list_add([]u32{leave}))
	append(&stmts, node_add(Node{kind = .Try, pos = pos, a = list_add(try_body[:]), b = list_add([]u32{handler}), c = 0, d = list_add([]u32{fin})}))
	return stmts
}

// `with` item {',' item} ':' suite, or the parenthesised form.
p_parse_with :: proc(out: ^[dynamic]u32) {
	pos := p_pos()
	p_advance() // with
	is_async := p_with_async
	p_with_async = false
	paren := false
	if p_is_op("(") {
		depth := 0
		k := p_tok
		for p_tok_kind(k) != .Endmarker {
			if p_tok_kind(k) == .Op {
				text := p_tok_text(k)
				if text == "(" || text == "[" || text == "{" {
					depth += 1
				} else if text == ")" || text == "]" || text == "}" {
					depth -= 1
					if depth == 0 {
						break
					}
				}
			}
			k += 1
		}
		paren = p_tok_kind(k + 1) == .Op && p_tok_text(k + 1) == ":"
	}
	if paren {
		p_advance()
	}
	items := make([dynamic]P_With_Item, 0, 2, context.temp_allocator)
	for {
		e := p_parse_expr()
		target: u32
		if p_is_kw(.As) {
			p_advance()
			target = p_parse_or()
			p_check_target(target)
		}
		append(&items, P_With_Item{e, target})
		if p_is_op(",") {
			p_advance()
			if paren && p_is_op(")") {
				break
			}
			continue
		}
		break
	}
	if paren {
		if !p_is_op(")") {
			p_unexpected()
		}
		p_advance()
	}
	body := p_parse_suite("'with' statement", pos)
	stmts := p_with_stmts(pos, items[:], 0, body, is_async)
	append(out, ..stmts[:])
}
