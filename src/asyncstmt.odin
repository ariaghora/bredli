package main

// ===========================================================================================================
// async / await (F12). See docs/DESIGN.md "Generators".
//
// `async def` is a def flagged Coroutine (and Generator: its body is a resumable frame, src/gen.odin). Calling it returns a coroutine object;
// with a `yield` in the body it returns an async generator object (flag Async_Gen). `await x` is the hidden call `__canopy_await(x)`, which
// the emitter lowers like `yield from` over rt_await_iter(x): the coroutine awaited, or the iterator that x.__await__() returns, is driven
// by the frame, and the value of the expression is its return value. canopy has no event loop: whoever has one drives the outermost
// coroutine with send() / throw() / close() (docs/GAPS.md).
//
//   async with M as t: BODY      the statements of p_with_stmts (src/withstmt.odin) with `await m.__aenter__()` and `await m.__aexit__(...)`
//   async for t in X: BODY       it = aiter(X); go = True
//   else: ELSE                   while go:
//                                    try: v = await anext(it)
//                                    except StopAsyncIteration: go = False
//                                    if go: t = v; BODY             (break / continue / else behave as for a `while`)
//                                else: ELSE
// ===========================================================================================================

@(thread_local) p_in_async: bool // inside the body of an `async def`
@(thread_local) p_async_def: bool // the next def parsed is an `async def`

// `async def`, `async for`, `async with` (the current token is `async`).
p_parse_async :: proc(out: ^[dynamic]u32) {
	pos := p_pos()
	if p_tok_kind(p_tok + 1) != .Name {
		p_fail(pos, "'async' must be followed by def, for or with")
	}
	switch p_tok_text(p_tok + 1) {
	case "def":
		p_advance()
		p_async_def = true
		p_emit_def(out, p_parse_def())
	case "with":
		if !p_in_async {
			p_fail(pos, "'async with' outside async function")
		}
		p_advance()
		p_with_async = true
		p_gen_nested = true
		p_parse_with(out)
	case "for":
		if !p_in_async {
			p_fail(pos, "'async for' outside async function")
		}
		p_advance()
		p_gen_nested = true
		p_parse_async_for(out)
	case:
		p_fail(pos, "'async' must be followed by def, for or with")
	}
}

p_parse_async_for :: proc(out: ^[dynamic]u32) {
	pos := p_pos()
	p_advance() // for
	tpos := p_pos()
	target := p_parse_for_target()
	seq_target := p_is_target_seq(target)
	if seq_target {
		p_check_target(target)
	} else if nodes[target].kind != .Name {
		p_fail(tpos, "the target of a for loop must be a plain name")
	}
	if !p_is_kw(.In) {
		p_fail(p_pos(), "expected 'in'")
	}
	p_advance()
	iter := p_parse_exprs()
	p_loops += 1
	base := len(p_breaks)
	body := p_parse_suite("'async for' statement", pos)
	p_loops -= 1
	it := p_hidden_id()
	go := p_hidden_id()
	v := p_hidden_id()
	append(out, p_assign_node(pos, p_mk(.Name, pos, it), cv_call(pos, "__canopy_aiter", iter)))
	append(out, p_assign_node(pos, p_mk(.Name, pos, go), p_mk(.Bool_Lit, pos, 1)))
	next := cv_call(pos, "__canopy_await", cv_call(pos, "__canopy_anext", p_mk(.Name, pos, it)))
	fetch := make([dynamic]u32, 0, 1, context.temp_allocator)
	append(&fetch, p_assign_node(pos, p_mk(.Name, pos, v), next))
	stop := make([dynamic]u32, 0, 1, context.temp_allocator)
	append(&stop, p_assign_node(pos, p_mk(.Name, pos, go), p_mk(.Bool_Lit, pos, 0)))
	handler := p_mk(.Except_Handler, pos, p_mk(.Name, pos, intern("StopAsyncIteration")), 0, list_add(stop[:]))
	try_node := node_add(Node{kind = .Try, pos = pos, a = list_add(fetch[:]), b = list_add([]u32{handler}), c = 0, d = 0})
	run := make([dynamic]u32, 0, 4, context.temp_allocator)
	p_assign_value(target, p_mk(.Name, tpos, v), &run)
	append(&run, ..list_get(body))
	guard := p_mk(.If, pos, p_mk(.Name, pos, go), list_add(run[:]), 0)
	loop := p_mk(.While, pos, p_mk(.Name, pos, go), list_add([]u32{try_node, guard}))
	p_finish_loop(out, loop, base)
}
