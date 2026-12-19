/* Native core `_tokenize` (C in CPython: Python/Python-tokenize.c + Parser/tokenizer/).
 * Implements `_tokenize.TokenizerIter(source, *, encoding=None, extra_tokens=False)` with
 * CPython 3.15.3 token IDs, tuple layout, indentation, implicit/explicit line joining,
 * strings, f-strings, t-strings, numbers, Unicode identifiers, and SyntaxError/IndentationError/TabError
 * attributes so unmodified CPython Lib/tokenize.py works end-to-end.
 * Decoupled via rt_reg_mod__tokenize() so programs that never import _tokenize link zero bytes of it. */

enum {
    TOK_ENDMARKER = 0,
    TOK_NAME = 1,
    TOK_NUMBER = 2,
    TOK_STRING = 3,
    TOK_NEWLINE = 4,
    TOK_INDENT = 5,
    TOK_DEDENT = 6,
    TOK_LPAR = 7,
    TOK_RPAR = 8,
    TOK_LSQB = 9,
    TOK_RSQB = 10,
    TOK_COLON = 11,
    TOK_COMMA = 12,
    TOK_SEMI = 13,
    TOK_PLUS = 14,
    TOK_MINUS = 15,
    TOK_STAR = 16,
    TOK_SLASH = 17,
    TOK_VBAR = 18,
    TOK_AMPER = 19,
    TOK_LESS = 20,
    TOK_GREATER = 21,
    TOK_EQUAL = 22,
    TOK_DOT = 23,
    TOK_PERCENT = 24,
    TOK_LBRACE = 25,
    TOK_RBRACE = 26,
    TOK_EQEQUAL = 27,
    TOK_NOTEQUAL = 28,
    TOK_LESSEQUAL = 29,
    TOK_GREATEREQUAL = 30,
    TOK_TILDE = 31,
    TOK_CIRCUMFLEX = 32,
    TOK_LEFTSHIFT = 33,
    TOK_RIGHTSHIFT = 34,
    TOK_DOUBLESTAR = 35,
    TOK_PLUSEQUAL = 36,
    TOK_MINEQUAL = 37,
    TOK_STAREQUAL = 38,
    TOK_SLASHEQUAL = 39,
    TOK_PERCENTEQUAL = 40,
    TOK_AMPEREQUAL = 41,
    TOK_VBAREQUAL = 42,
    TOK_CIRCUMFLEXEQUAL = 43,
    TOK_LEFTSHIFTEQUAL = 44,
    TOK_RIGHTSHIFTEQUAL = 45,
    TOK_DOUBLESTAREQUAL = 46,
    TOK_DOUBLESLASH = 47,
    TOK_DOUBLESLASHEQUAL = 48,
    TOK_AT = 49,
    TOK_ATEQUAL = 50,
    TOK_RARROW = 51,
    TOK_ELLIPSIS = 52,
    TOK_COLONEQUAL = 53,
    TOK_EXCLAMATION = 54,
    TOK_OP = 55,
    TOK_TYPE_IGNORE = 56,
    TOK_TYPE_COMMENT = 57,
    TOK_SOFT_KEYWORD = 58,
    TOK_FSTRING_START = 59,
    TOK_FSTRING_MIDDLE = 60,
    TOK_FSTRING_END = 61,
    TOK_TSTRING_START = 62,
    TOK_TSTRING_MIDDLE = 63,
    TOK_TSTRING_END = 64,
    TOK_COMMENT = 65,
    TOK_NL = 66,
    TOK_ERRORTOKEN = 67,
    TOK_ENCODING = 68
};

enum {
    TOK_MAXINDENT = 100,
    TOK_MAXMODES = 256,
    TOK_TABSIZE = 8
};

enum {
    TOK_MODE_REGULAR = 0,
    TOK_MODE_FSTRING = 1,
    TOK_MODE_EXPR = 2,
    TOK_MODE_FORMAT_SPEC = 3
};

typedef struct TokMode {
    int kind;
    int quote;
    int quote_size;
    int raw;
    int is_tstring;
    int curly;
    int paren;
    int emitted_mid;
    int start_line;
    int start_col;
    rt_str start_text;
} TokMode;

typedef struct rt_tok_iter {
    rt_obj base;
    rt_val readline;
    rt_val encoding_val;
    int has_encoding;
    int extra_tokens;
    int done;
    int eof_reached;
    int has_line;
    int any_line_read;
    int lineno;
    rt_str cur_line;
    rt_str last_eof_line;
    int64_t pos;
    int64_t col;
    int atbol;
    int cont_line;
    int blank_line;
    int level;
    int indstack[TOK_MAXINDENT];
    int altindstack[TOK_MAXINDENT];
    int indent;
    int pendin;
    int64_t ws_byte_end;
    int64_t ws_col_end;
    int had_error;
    TokMode modes[TOK_MAXMODES];
    int mode_top;
} rt_tok_iter;

typedef struct TokBuf {
    char *data;
    size_t len;
    size_t cap;
} TokBuf;

static void tb_init(TokBuf *b, size_t init_cap)
{
    size_t cap = init_cap < 64 ? 64 : init_cap;
    b->data = (char *)rt_alloc_atomic(cap);
    b->len = 0;
    b->cap = cap;
}

static void tb_reserve(TokBuf *b, size_t extra)
{
    if (b->len + extra + 1 <= b->cap) return;
    size_t ncap = b->cap * 2;
    while (ncap < b->len + extra + 1) ncap *= 2;
    char *nd = (char *)rt_alloc_atomic(ncap);
    if (b->len > 0) memcpy(nd, b->data, b->len);
    b->data = nd;
    b->cap = ncap;
}

static void tb_put(TokBuf *b, const char *p, size_t n)
{
    if (n == 0) return;
    tb_reserve(b, n);
    memcpy(b->data + b->len, p, n);
    b->len += n;
}

static void tb_putc(TokBuf *b, char c)
{
    tb_reserve(b, 1);
    b->data[b->len++] = c;
}

static rt_str tb_to_str(const TokBuf *b)
{
    return make_str(b->data, b->len);
}

/* ---------- character / UTF-8 classification ---------- */

static int tok_is_ascii_digit(unsigned char c)
{
    return c >= '0' && c <= '9';
}

static int tok_is_hex(unsigned char c)
{
    return (c >= '0' && c <= '9') || (c >= 'a' && c <= 'f') || (c >= 'A' && c <= 'F');
}

static int tok_is_ident_start(uint32_t c)
{
    return c < 0x80u ? (((c | 32u) - 'a') < 26u || c == '_') : (rt_uni_is_ident_start(c) ? 1 : 0);
}

static int tok_is_ident_cont(uint32_t c)
{
    return c < 0x80u ? (((c | 32u) - 'a') < 26u || c == '_' || (c - '0') < 10u) : (rt_uni_is_ident_cont(c) ? 1 : 0);
}

static uint32_t tok_peek_cp(const rt_str *s, int64_t pos, int *step)
{
    unsigned char c = (unsigned char)s->p[pos];
    if (c < 0x80u) {
        *step = 1;
        return (uint32_t)c;
    }
    int n = 1;
    uint32_t cp = u8_decode((const unsigned char *)s->p + pos, &n);
    if (n <= 0 || pos + n > s->len) {
        *step = 1;
        return (uint32_t)c;
    }
    *step = n;
    return cp;
}

/* ---------- exception helpers ---------- */

static rt_str tok_strip_eol(rt_str line)
{
    int64_t n = line.len;
    while (n > 0 && (line.p[n - 1] == '\n' || line.p[n - 1] == '\r')) n--;
    return make_str(line.p, (size_t)n);
}

static _Noreturn void tok_raise_syntax(rt_tok_iter *s, rt_class *cls, const char *msg, int lineno, int offset, rt_str line_text, int has_loc)
{
    s->had_error = 1;
    rt_val msg_v = rt_val_str(make_str(msg, strlen(msg)));
    rt_val fn_v = rt_val_str(RT_STR("<string>"));
    rt_val text_v = has_loc ? rt_val_str(tok_strip_eol(line_text)) : rt_val_none();
    rt_val args[2];
    int64_t nargs = 1;
    args[0] = msg_v;
    if (has_loc) {
        rt_tuple *loc = rt_tuple_new(6);
        loc->items[0] = fn_v;
        loc->items[1] = rt_val_int(lineno);
        loc->items[2] = rt_val_int(offset);
        loc->items[3] = text_v;
        loc->items[4] = (cls == &rt_exc_SyntaxError) ? rt_val_int(lineno) : rt_val_none();
        loc->items[5] = (cls == &rt_exc_SyntaxError) ? rt_val_int(offset) : rt_val_none();
        args[1] = rt_val_tuple(loc);
        nargs = 2;
    }
    rt_val e = rt_exc_make(cls, nargs, args);
    ntab_put((ntab **)&rt_val_obj_ptr(e)->extra, rt_name_c("msg"), msg_v);
    ntab_put((ntab **)&rt_val_obj_ptr(e)->extra, rt_name_c("lineno"), rt_val_int(lineno));
    ntab_put((ntab **)&rt_val_obj_ptr(e)->extra, rt_name_c("offset"), rt_val_int(offset));
    ntab_put((ntab **)&rt_val_obj_ptr(e)->extra, rt_name_c("text"), text_v);
    ntab_put((ntab **)&rt_val_obj_ptr(e)->extra, rt_name_c("filename"), fn_v);
    rt_raise_val(e);
}

static _Noreturn void tok_raise_unterm(rt_tok_iter *s, const char *kind, int triple, int start_line, int start_col, rt_str start_text, int detected_line)
{
    char msg[160];
    snprintf(msg, sizeof msg, "unterminated %s%s literal (detected at line %d)",
             triple ? "triple-quoted " : "", kind, detected_line);
    tok_raise_syntax(s, &rt_exc_SyntaxError, msg, start_line, start_col, start_text, 1);
}

/* ---------- tuple construction ---------- */

static rt_val tok_make_tuple(int type, rt_str text, int srow, int64_t scol, int erow, int64_t ecol, rt_str line)
{
    rt_tuple *st = rt_tuple_new(2);
    st->items[0] = rt_val_int(srow);
    st->items[1] = rt_val_int(scol);
    rt_tuple *en = rt_tuple_new(2);
    en->items[0] = rt_val_int(erow);
    en->items[1] = rt_val_int(ecol);
    rt_tuple *res = rt_tuple_new(5);
    res->items[0] = rt_val_int(type);
    res->items[1] = rt_val_str(text);
    res->items[2] = rt_val_tuple(st);
    res->items[3] = rt_val_tuple(en);
    res->items[4] = rt_val_str(line);
    return rt_val_tuple(res);
}

/* ---------- operator tables ---------- */

static int tok_one_char(unsigned char c)
{
    switch (c) {
    case '(': return TOK_LPAR;
    case ')': return TOK_RPAR;
    case '[': return TOK_LSQB;
    case ']': return TOK_RSQB;
    case ':': return TOK_COLON;
    case ',': return TOK_COMMA;
    case ';': return TOK_SEMI;
    case '+': return TOK_PLUS;
    case '-': return TOK_MINUS;
    case '*': return TOK_STAR;
    case '/': return TOK_SLASH;
    case '|': return TOK_VBAR;
    case '&': return TOK_AMPER;
    case '<': return TOK_LESS;
    case '>': return TOK_GREATER;
    case '=': return TOK_EQUAL;
    case '.': return TOK_DOT;
    case '%': return TOK_PERCENT;
    case '{': return TOK_LBRACE;
    case '}': return TOK_RBRACE;
    case '~': return TOK_TILDE;
    case '^': return TOK_CIRCUMFLEX;
    case '@': return TOK_AT;
    case '!': return TOK_EXCLAMATION;
    default:  return TOK_OP;
    }
}

static int tok_two_char(unsigned char c1, unsigned char c2)
{
    switch (c1) {
    case '=': if (c2 == '=') return TOK_EQEQUAL; break;
    case '!': if (c2 == '=') return TOK_NOTEQUAL; break;
    case '<':
        if (c2 == '=') return TOK_LESSEQUAL;
        if (c2 == '<') return TOK_LEFTSHIFT;
        break;
    case '>':
        if (c2 == '=') return TOK_GREATEREQUAL;
        if (c2 == '>') return TOK_RIGHTSHIFT;
        break;
    case '+': if (c2 == '=') return TOK_PLUSEQUAL; break;
    case '-':
        if (c2 == '=') return TOK_MINEQUAL;
        if (c2 == '>') return TOK_RARROW;
        break;
    case '*':
        if (c2 == '*') return TOK_DOUBLESTAR;
        if (c2 == '=') return TOK_STAREQUAL;
        break;
    case '/':
        if (c2 == '/') return TOK_DOUBLESLASH;
        if (c2 == '=') return TOK_SLASHEQUAL;
        break;
    case '|': if (c2 == '=') return TOK_VBAREQUAL; break;
    case '%': if (c2 == '=') return TOK_PERCENTEQUAL; break;
    case '&': if (c2 == '=') return TOK_AMPEREQUAL; break;
    case '^': if (c2 == '=') return TOK_CIRCUMFLEXEQUAL; break;
    case '@': if (c2 == '=') return TOK_ATEQUAL; break;
    case ':': if (c2 == '=') return TOK_COLONEQUAL; break;
    default: break;
    }
    return TOK_OP;
}

static int tok_three_char(unsigned char c1, unsigned char c2, unsigned char c3)
{
    if (c1 == '.' && c2 == '.' && c3 == '.') return TOK_ELLIPSIS;
    if (c3 == '=') {
        if (c1 == '<' && c2 == '<') return TOK_LEFTSHIFTEQUAL;
        if (c1 == '>' && c2 == '>') return TOK_RIGHTSHIFTEQUAL;
        if (c1 == '*' && c2 == '*') return TOK_DOUBLESTAREQUAL;
        if (c1 == '/' && c2 == '/') return TOK_DOUBLESLASHEQUAL;
    }
    return TOK_OP;
}

/* ---------- line reading ---------- */

static int tok_call_readline(rt_val readline_fn, rt_val *out)
{
    rt_try tr;
    rt_try_push(&tr);
    if (RT_SETJMP(tr.jb) == 0) {
        *out = rt_call_kw(readline_fn, NULL, 0, NULL, NULL, 0);
        rt_try_pop(&tr);
        return 1;
    } else {
        rt_val exc = rt_try_caught(&tr);
        if (rt_exc_match(exc, &rt_exc_StopIteration)) {
            *out = rt_val_none();
            return 0;
        }
        rt_raise_again(exc);
    }
}

static int tok_read_line(rt_tok_iter *s)
{
    if (s->eof_reached) {
        s->has_line = 0;
        return 0;
    }
    rt_val rv = rt_val_none();
    if (!tok_call_readline(s->readline, &rv)) {
        s->eof_reached = 1;
        s->has_line = 0;
        return 0;
    }
    rt_str line;
    if (s->has_encoding) {
        if (!rt_val_is_bytes(rv)) {
            rt_fail_fmt("TypeError", "readline() returned a non-bytes object: '%s'", tag_name(rv));
        }
        if (rt_val_bytes_ptr(rv)->len == 0) {
            s->eof_reached = 1;
            s->has_line = 0;
            return 0;
        }
        rt_val darg = s->encoding_val;
        rt_val sv = rt_bytes_decode_val(rv, &darg, 1);
        line = *rt_val_str_ptr(sv);
    } else {
        if (!rt_val_is_str(rv)) {
            rt_fail_fmt("TypeError", "readline() returned a non-str object: '%s'", tag_name(rv));
        }
        line = *rt_val_str_ptr(rv);
        if (line.len == 0) {
            s->eof_reached = 1;
            s->has_line = 0;
            return 0;
        }
    }
    s->lineno++;
    s->any_line_read = 1;
    const void *nul = memchr(line.p, '\0', (size_t)line.len);
    if (nul != NULL) {
        size_t pref = (size_t)((const char *)nul - line.p);
        tok_raise_syntax(s, &rt_exc_SyntaxError, "source code cannot contain null bytes",
                         s->lineno, 0, make_str(line.p, pref), 1);
    }
    s->cur_line = line;
    s->pos = 0;
    s->col = 0;
    s->has_line = 1;
    return 1;
}

/* ---------- mode stack helpers ---------- */

static TokMode *tok_mode_cur(rt_tok_iter *s)
{
    return &s->modes[s->mode_top];
}

static TokMode *tok_mode_push(rt_tok_iter *s, int kind)
{
    if (s->mode_top + 1 >= TOK_MAXMODES) {
        tok_raise_syntax(s, &rt_exc_SyntaxError, "too many nested f-strings",
                         s->lineno, (int)s->col + 1, s->cur_line, 1);
    }
    s->mode_top++;
    TokMode *m = &s->modes[s->mode_top];
    memset(m, 0, sizeof *m);
    m->kind = kind;
    return m;
}

static void tok_mode_pop(rt_tok_iter *s)
{
    if (s->mode_top > 0) s->mode_top--;
}

static int tok_at_closing_quote(const rt_tok_iter *s, int quote, int quote_size)
{
    if (s->pos >= s->cur_line.len) return 0;
    if (quote_size == 1) return (unsigned char)s->cur_line.p[s->pos] == (unsigned char)quote;
    return s->pos + 2 < s->cur_line.len &&
           (unsigned char)s->cur_line.p[s->pos] == (unsigned char)quote &&
           (unsigned char)s->cur_line.p[s->pos + 1] == (unsigned char)quote &&
           (unsigned char)s->cur_line.p[s->pos + 2] == (unsigned char)quote;
}

/* ---------- string scanning ---------- */

static rt_val tok_scan_string(rt_tok_iter *s, int64_t prefix_start_pos, int64_t prefix_start_col, int quote, int quote_size)
{
    int start_row = s->lineno;
    int64_t start_col = prefix_start_col;
    rt_str start_line_str = s->cur_line;
    TokBuf text_buf;
    TokBuf line_buf;
    tb_init(&text_buf, 64);
    tb_init(&line_buf, (size_t)s->cur_line.len + 16);
    tb_put(&line_buf, s->cur_line.p, (size_t)s->cur_line.len);
    int multiline = 0;

    /* Copy prefix + opening quote(s) */
    int64_t open_end = s->pos + quote_size;
    tb_put(&text_buf, s->cur_line.p + prefix_start_pos, (size_t)(open_end - prefix_start_pos));
    s->pos = open_end;
    s->col += quote_size;

    for (;;) {
        if (s->pos >= s->cur_line.len) {
            if (quote_size == 1) {
                tok_raise_unterm(s, "string", 0, start_row, (int)start_col + 1, start_line_str, s->lineno);
            }
            if (!tok_read_line(s)) {
                tok_raise_unterm(s, "string", 1, start_row, (int)start_col + 1, start_line_str, s->lineno);
            }
            multiline = 1;
            tb_put(&line_buf, s->cur_line.p, (size_t)s->cur_line.len);
            continue;
        }
        unsigned char c = (unsigned char)s->cur_line.p[s->pos];
        if (c == '\\') {
            tb_putc(&text_buf, '\\');
            s->pos++;
            s->col++;
            if (s->pos >= s->cur_line.len) {
                if (!tok_read_line(s)) {
                    tok_raise_unterm(s, "string", quote_size == 3, start_row, (int)start_col + 1, start_line_str, s->lineno);
                }
                multiline = 1;
                tb_put(&line_buf, s->cur_line.p, (size_t)s->cur_line.len);
                continue;
            }
            unsigned char nc = (unsigned char)s->cur_line.p[s->pos];
            if (nc == '\r' || nc == '\n') {
                tb_putc(&text_buf, (char)nc);
                s->pos++;
                s->col++;
                if (nc == '\r' && s->pos < s->cur_line.len && s->cur_line.p[s->pos] == '\n') {
                    tb_putc(&text_buf, '\n');
                    s->pos++;
                    s->col++;
                }
                if (s->pos >= s->cur_line.len) {
                    if (!tok_read_line(s)) {
                        tok_raise_unterm(s, "string", quote_size == 3, start_row, (int)start_col + 1, start_line_str, s->lineno);
                    }
                    multiline = 1;
                    tb_put(&line_buf, s->cur_line.p, (size_t)s->cur_line.len);
                }
                continue;
            }
            int step = 1;
            (void)tok_peek_cp(&s->cur_line, s->pos, &step);
            tb_put(&text_buf, s->cur_line.p + s->pos, (size_t)step);
            s->pos += step;
            s->col++;
            continue;
        }
        if (c == '\r' || c == '\n') {
            if (quote_size == 1) {
                tok_raise_unterm(s, "string", 0, start_row, (int)start_col + 1, start_line_str, s->lineno);
            }
            tb_putc(&text_buf, (char)c);
            s->pos++;
            s->col++;
            if (c == '\r' && s->pos < s->cur_line.len && s->cur_line.p[s->pos] == '\n') {
                tb_putc(&text_buf, '\n');
                s->pos++;
                s->col++;
            }
            continue;
        }
        if (tok_at_closing_quote(s, quote, quote_size)) {
            tb_put(&text_buf, s->cur_line.p + s->pos, (size_t)quote_size);
            s->pos += quote_size;
            s->col += quote_size;
            rt_str lstr = multiline ? tb_to_str(&line_buf) : s->cur_line;
            return tok_make_tuple(TOK_STRING, tb_to_str(&text_buf), start_row, start_col, s->lineno, s->col, lstr);
        }
        int step = 1;
        (void)tok_peek_cp(&s->cur_line, s->pos, &step);
        tb_put(&text_buf, s->cur_line.p + s->pos, (size_t)step);
        s->pos += step;
        s->col++;
    }
}

/* ---------- f-string / t-string scanning ---------- */

static rt_val tok_scan_fstring_mode(rt_tok_iter *s)
{
    TokMode *m = tok_mode_cur(s);
    int mid_tok = m->is_tstring ? TOK_TSTRING_MIDDLE : TOK_FSTRING_MIDDLE;
    int end_tok = m->is_tstring ? TOK_TSTRING_END : TOK_FSTRING_END;
    const char *kind_name = m->is_tstring ? "t-string" : "f-string";

    if (!s->has_line || s->pos >= s->cur_line.len) {
        if (!tok_read_line(s)) {
            tok_raise_unterm(s, kind_name, m->quote_size == 3, m->start_line, m->start_col, m->start_text, s->lineno);
        }
    }

    /* Closing quote */
    if (tok_at_closing_quote(s, m->quote, m->quote_size)) {
        int srow = s->lineno;
        int64_t scol = s->col;
        rt_str qstr = make_str(s->cur_line.p + s->pos, (size_t)m->quote_size);
        s->pos += m->quote_size;
        s->col += m->quote_size;
        tok_mode_pop(s);
        return tok_make_tuple(end_tok, qstr, srow, scol, s->lineno, s->col, s->cur_line);
    }

    unsigned char c0 = (unsigned char)s->cur_line.p[s->pos];
    if (c0 == '{') {
        if (s->pos + 1 < s->cur_line.len && s->cur_line.p[s->pos + 1] == '{') {
            int srow = s->lineno;
            int64_t scol = s->col;
            s->pos += 2;
            s->col += 2;
            return tok_make_tuple(mid_tok, RT_STR("{"), srow, scol, srow, scol + 1, s->cur_line);
        }
        int srow = s->lineno;
        int64_t scol = s->col;
        s->pos++;
        s->col++;
        s->level++;
        TokMode parent = *m;
        TokMode *em = tok_mode_push(s, TOK_MODE_EXPR);
        em->quote = parent.quote;
        em->quote_size = parent.quote_size;
        em->raw = parent.raw;
        em->is_tstring = parent.is_tstring;
        em->start_line = parent.start_line;
        em->start_col = parent.start_col;
        em->start_text = parent.start_text;
        em->curly = 1;
        em->paren = 0;
        return tok_make_tuple(s->extra_tokens ? TOK_OP : TOK_LBRACE, RT_STR("{"), srow, scol, srow, scol + 1, s->cur_line);
    }
    if (c0 == '}') {
        if (s->pos + 1 < s->cur_line.len && s->cur_line.p[s->pos + 1] == '}') {
            int srow = s->lineno;
            int64_t scol = s->col;
            s->pos += 2;
            s->col += 2;
            return tok_make_tuple(mid_tok, RT_STR("}"), srow, scol, srow, scol + 1, s->cur_line);
        }
        char emsg[64];
        snprintf(emsg, sizeof emsg, "%s: single '}' is not allowed", kind_name);
        tok_raise_syntax(s, &rt_exc_SyntaxError, emsg, s->lineno, (int)s->col + 1, s->cur_line, 1);
    }

    /* Literal FSTRING_MIDDLE / TSTRING_MIDDLE text */
    int start_row = s->lineno;
    int64_t start_col = s->col;
    TokBuf text_buf;
    TokBuf line_buf;
    tb_init(&text_buf, 64);
    tb_init(&line_buf, (size_t)s->cur_line.len + 16);
    tb_put(&line_buf, s->cur_line.p, (size_t)s->cur_line.len);
    int multiline = 0;

    for (;;) {
        if (s->pos >= s->cur_line.len) {
            if (m->quote_size == 1) {
                tok_raise_unterm(s, kind_name, 0, m->start_line, m->start_col, m->start_text, s->lineno);
            }
            if (!tok_read_line(s)) {
                tok_raise_unterm(s, kind_name, 1, m->start_line, m->start_col, m->start_text, s->lineno);
            }
            multiline = 1;
            tb_put(&line_buf, s->cur_line.p, (size_t)s->cur_line.len);
            continue;
        }
        if (tok_at_closing_quote(s, m->quote, m->quote_size)) {
            break;
        }
        unsigned char c = (unsigned char)s->cur_line.p[s->pos];
        if (c == '{') {
            if (s->pos + 1 < s->cur_line.len && s->cur_line.p[s->pos + 1] == '{') {
                tb_putc(&text_buf, '{');
                s->pos++;
                s->col++;
                int erow = s->lineno;
                int64_t ecol = s->col;
                s->pos++;
                s->col++;
                rt_str lstr = multiline ? tb_to_str(&line_buf) : s->cur_line;
                return tok_make_tuple(mid_tok, tb_to_str(&text_buf), start_row, start_col, erow, ecol, lstr);
            }
            break;
        }
        if (c == '}') {
            if (s->pos + 1 < s->cur_line.len && s->cur_line.p[s->pos + 1] == '}') {
                tb_putc(&text_buf, '}');
                s->pos++;
                s->col++;
                int erow = s->lineno;
                int64_t ecol = s->col;
                s->pos++;
                s->col++;
                rt_str lstr = multiline ? tb_to_str(&line_buf) : s->cur_line;
                return tok_make_tuple(mid_tok, tb_to_str(&text_buf), start_row, start_col, erow, ecol, lstr);
            }
            break;
        }
        if (c == '\\') {
            tb_putc(&text_buf, '\\');
            s->pos++;
            s->col++;
            if (s->pos >= s->cur_line.len) {
                if (!tok_read_line(s)) {
                    tok_raise_unterm(s, kind_name, m->quote_size == 3, m->start_line, m->start_col, m->start_text, s->lineno);
                }
                multiline = 1;
                tb_put(&line_buf, s->cur_line.p, (size_t)s->cur_line.len);
                continue;
            }
            unsigned char nc = (unsigned char)s->cur_line.p[s->pos];
            if (nc == '\r' || nc == '\n') {
                tb_putc(&text_buf, (char)nc);
                s->pos++;
                s->col++;
                if (nc == '\r' && s->pos < s->cur_line.len && s->cur_line.p[s->pos] == '\n') {
                    tb_putc(&text_buf, '\n');
                    s->pos++;
                    s->col++;
                }
                if (s->pos >= s->cur_line.len) {
                    if (!tok_read_line(s)) {
                        tok_raise_unterm(s, kind_name, m->quote_size == 3, m->start_line, m->start_col, m->start_text, s->lineno);
                    }
                    multiline = 1;
                    tb_put(&line_buf, s->cur_line.p, (size_t)s->cur_line.len);
                }
                continue;
            }
            if (!m->raw && nc == 'N' && s->pos + 1 < s->cur_line.len && s->cur_line.p[s->pos + 1] == '{') {
                tb_put(&text_buf, "N{", 2);
                s->pos += 2;
                s->col += 2;
                while (s->pos < s->cur_line.len) {
                    unsigned char uc = (unsigned char)s->cur_line.p[s->pos];
                    if (uc == '\r' || uc == '\n') break;
                    if (uc == '}') {
                        tb_putc(&text_buf, '}');
                        s->pos++;
                        s->col++;
                        break;
                    }
                    int step = 1;
                    (void)tok_peek_cp(&s->cur_line, s->pos, &step);
                    tb_put(&text_buf, s->cur_line.p + s->pos, (size_t)step);
                    s->pos += step;
                    s->col++;
                }
                break;
            }
            /* Note: backslash does NOT escape '{' or '}' in f-strings/t-strings. */
            if (nc != '{' && nc != '}') {
                int step = 1;
                (void)tok_peek_cp(&s->cur_line, s->pos, &step);
                tb_put(&text_buf, s->cur_line.p + s->pos, (size_t)step);
                s->pos += step;
                s->col++;
            }
            continue;
        }
        if (c == '\r' || c == '\n') {
            if (m->quote_size == 1) {
                tok_raise_unterm(s, kind_name, 0, m->start_line, m->start_col, m->start_text, s->lineno);
            }
            tb_putc(&text_buf, (char)c);
            s->pos++;
            s->col++;
            if (c == '\r' && s->pos < s->cur_line.len && s->cur_line.p[s->pos] == '\n') {
                tb_putc(&text_buf, '\n');
                s->pos++;
                s->col++;
            }
            if (s->pos >= s->cur_line.len) {
                if (!tok_read_line(s)) {
                    tok_raise_unterm(s, kind_name, 1, m->start_line, m->start_col, m->start_text, s->lineno);
                }
                multiline = 1;
                tb_put(&line_buf, s->cur_line.p, (size_t)s->cur_line.len);
            }
            continue;
        }
        int step = 1;
        (void)tok_peek_cp(&s->cur_line, s->pos, &step);
        tb_put(&text_buf, s->cur_line.p + s->pos, (size_t)step);
        s->pos += step;
        s->col++;
    }

    rt_str lstr = multiline ? tb_to_str(&line_buf) : s->cur_line;
    return tok_make_tuple(mid_tok, tb_to_str(&text_buf), start_row, start_col, s->lineno, s->col, lstr);
}

static rt_val tok_scan_format_spec_mode(rt_tok_iter *s)
{
    TokMode *m = tok_mode_cur(s);
    int mid_tok = m->is_tstring ? TOK_TSTRING_MIDDLE : TOK_FSTRING_MIDDLE;
    const char *kind_name = m->is_tstring ? "t-string" : "f-string";

    if (!s->has_line || s->pos >= s->cur_line.len) {
        if (!tok_read_line(s)) {
            tok_raise_syntax(s, &rt_exc_SyntaxError, "unexpected EOF in multi-line statement",
                             s->lineno > 0 ? s->lineno : 1, 0, RT_STR(""), 0);
        }
    }

    unsigned char c0 = (unsigned char)s->cur_line.p[s->pos];
    if (c0 == '}') {
        if (!m->emitted_mid) {
            m->emitted_mid = 1;
            return tok_make_tuple(mid_tok, RT_STR(""), s->lineno, s->col, s->lineno, s->col, s->cur_line);
        }
        int srow = s->lineno;
        int64_t scol = s->col;
        s->pos++;
        s->col++;
        tok_mode_pop(s); /* pop FORMAT_SPEC */
        tok_mode_pop(s); /* pop enclosing EXPR */
        if (s->level > 0) s->level--;
        return tok_make_tuple(s->extra_tokens ? TOK_OP : TOK_RBRACE, RT_STR("}"), srow, scol, srow, scol + 1, s->cur_line);
    }
    if (c0 == '{') {
        if (s->pos + 1 < s->cur_line.len && s->cur_line.p[s->pos + 1] == '{' && !m->emitted_mid) {
            m->emitted_mid = 1;
            return tok_make_tuple(mid_tok, RT_STR(""), s->lineno, s->col, s->lineno, s->col, s->cur_line);
        }
        int srow = s->lineno;
        int64_t scol = s->col;
        m->emitted_mid = 0;
        s->pos++;
        s->col++;
        s->level++;
        TokMode parent = *m;
        TokMode *em = tok_mode_push(s, TOK_MODE_EXPR);
        em->quote = parent.quote;
        em->quote_size = parent.quote_size;
        em->raw = parent.raw;
        em->is_tstring = parent.is_tstring;
        em->start_line = parent.start_line;
        em->start_col = parent.start_col;
        em->start_text = parent.start_text;
        em->curly = 1;
        em->paren = 0;
        return tok_make_tuple(s->extra_tokens ? TOK_OP : TOK_LBRACE, RT_STR("{"), srow, scol, srow, scol + 1, s->cur_line);
    }

    int start_row = s->lineno;
    int64_t start_col = s->col;
    TokBuf text_buf;
    TokBuf line_buf;
    tb_init(&text_buf, 32);
    tb_init(&line_buf, (size_t)s->cur_line.len + 16);
    tb_put(&line_buf, s->cur_line.p, (size_t)s->cur_line.len);
    int multiline = 0;

    for (;;) {
        if (s->pos >= s->cur_line.len) {
            if (!tok_read_line(s)) {
                tok_raise_syntax(s, &rt_exc_SyntaxError, "unexpected EOF in multi-line statement",
                                 s->lineno > 0 ? s->lineno : 1, 0, RT_STR(""), 0);
            }
            multiline = 1;
            tb_put(&line_buf, s->cur_line.p, (size_t)s->cur_line.len);
            continue;
        }
        unsigned char c = (unsigned char)s->cur_line.p[s->pos];
        if (c == '{' || c == '}') break;
        if (c == '\r' || c == '\n') {
            if (m->quote_size == 1) {
                char emsg[96];
                snprintf(emsg, sizeof emsg, "%s: newlines are not allowed in format specifiers for single quoted %ss", kind_name, kind_name);
                tok_raise_syntax(s, &rt_exc_SyntaxError, emsg, s->lineno, (int)s->col + 1, s->cur_line, 1);
            }
            tb_putc(&text_buf, (char)c);
            s->pos++;
            s->col++;
            if (c == '\r' && s->pos < s->cur_line.len && s->cur_line.p[s->pos] == '\n') {
                tb_putc(&text_buf, '\n');
                s->pos++;
                s->col++;
            }
            if (s->pos >= s->cur_line.len) {
                if (!tok_read_line(s)) {
                    tok_raise_syntax(s, &rt_exc_SyntaxError, "unexpected EOF in multi-line statement",
                                     s->lineno > 0 ? s->lineno : 1, 0, RT_STR(""), 0);
                }
                multiline = 1;
                tb_put(&line_buf, s->cur_line.p, (size_t)s->cur_line.len);
            }
            continue;
        }
        if (c == '\\') {
            tb_putc(&text_buf, '\\');
            s->pos++;
            s->col++;
            if (s->pos < s->cur_line.len) {
                unsigned char nc = (unsigned char)s->cur_line.p[s->pos];
                if (nc == '\r' || nc == '\n') {
                    tb_putc(&text_buf, (char)nc);
                    s->pos++;
                    s->col++;
                    if (nc == '\r' && s->pos < s->cur_line.len && s->cur_line.p[s->pos] == '\n') {
                        tb_putc(&text_buf, '\n');
                        s->pos++;
                        s->col++;
                    }
                    if (s->pos >= s->cur_line.len) {
                        if (!tok_read_line(s)) {
                            tok_raise_syntax(s, &rt_exc_SyntaxError, "unexpected EOF in multi-line statement",
                                             s->lineno > 0 ? s->lineno : 1, 0, RT_STR(""), 0);
                        }
                        multiline = 1;
                        tb_put(&line_buf, s->cur_line.p, (size_t)s->cur_line.len);
                    }
                } else if (nc != '{' && nc != '}') {
                    int step = 1;
                    (void)tok_peek_cp(&s->cur_line, s->pos, &step);
                    tb_put(&text_buf, s->cur_line.p + s->pos, (size_t)step);
                    s->pos += step;
                    s->col++;
                }
            }
            continue;
        }
        int step = 1;
        (void)tok_peek_cp(&s->cur_line, s->pos, &step);
        tb_put(&text_buf, s->cur_line.p + s->pos, (size_t)step);
        s->pos += step;
        s->col++;
    }

    m->emitted_mid = 1;
    rt_str lstr = multiline ? tb_to_str(&line_buf) : s->cur_line;
    return tok_make_tuple(mid_tok, tb_to_str(&text_buf), start_row, start_col, s->lineno, s->col, lstr);
}

/* ---------- number scanning ---------- */

static int tok_scan_dec_digits(rt_tok_iter *s)
{
    int count = 0;
    while (s->pos < s->cur_line.len) {
        unsigned char c = (unsigned char)s->cur_line.p[s->pos];
        if (tok_is_ascii_digit(c)) {
            s->pos++;
            s->col++;
            count++;
        } else if (c == '_') {
            if (s->pos + 1 < s->cur_line.len && tok_is_ascii_digit((unsigned char)s->cur_line.p[s->pos + 1])) {
                s->pos += 2;
                s->col += 2;
                count++;
            } else {
                tok_raise_syntax(s, &rt_exc_SyntaxError, "invalid decimal literal",
                                 s->lineno, (int)s->col + 1, s->cur_line, 1);
            }
        } else {
            break;
        }
    }
    return count;
}

static rt_val tok_scan_number(rt_tok_iter *s)
{
    int srow = s->lineno;
    int64_t start_pos = s->pos;
    int64_t start_col = s->col;
    unsigned char c0 = (unsigned char)s->cur_line.p[s->pos];

    if (c0 == '0' && s->pos + 1 < s->cur_line.len) {
        unsigned char c1 = (unsigned char)s->cur_line.p[s->pos + 1];
        if (c1 == 'x' || c1 == 'X') {
            s->pos += 2;
            s->col += 2;
            int digits = 0;
            int prev_under = 0;
            while (s->pos < s->cur_line.len) {
                unsigned char c = (unsigned char)s->cur_line.p[s->pos];
                if (tok_is_hex(c)) {
                    s->pos++;
                    s->col++;
                    digits++;
                    prev_under = 0;
                } else if (c == '_') {
                    if (prev_under) {
                        tok_raise_syntax(s, &rt_exc_SyntaxError, "invalid hexadecimal literal",
                                         s->lineno, (int)s->col + 1, s->cur_line, 1);
                    }
                    s->pos++;
                    s->col++;
                    prev_under = 1;
                } else {
                    break;
                }
            }
            if (digits == 0 || prev_under) {
                tok_raise_syntax(s, &rt_exc_SyntaxError, "invalid hexadecimal literal",
                                 s->lineno, (int)s->col, s->cur_line, 1);
            }
            if (!s->extra_tokens && s->pos < s->cur_line.len) {
                int nstep = 1;
                if (tok_is_ident_start(tok_peek_cp(&s->cur_line, s->pos, &nstep))) {
                    tok_raise_syntax(s, &rt_exc_SyntaxError, "invalid hexadecimal literal",
                                     s->lineno, (int)s->col, s->cur_line, 1);
                }
            }
            return tok_make_tuple(TOK_NUMBER, make_str(s->cur_line.p + start_pos, (size_t)(s->pos - start_pos)),
                                  srow, start_col, s->lineno, s->col, s->cur_line);
        }
        if (c1 == 'b' || c1 == 'B') {
            s->pos += 2;
            s->col += 2;
            int digits = 0;
            int prev_under = 0;
            while (s->pos < s->cur_line.len) {
                unsigned char c = (unsigned char)s->cur_line.p[s->pos];
                if (c == '0' || c == '1') {
                    s->pos++;
                    s->col++;
                    digits++;
                    prev_under = 0;
                } else if (c >= '2' && c <= '9') {
                    char emsg[64];
                    snprintf(emsg, sizeof emsg, "invalid digit '%c' in binary literal", (char)c);
                    tok_raise_syntax(s, &rt_exc_SyntaxError, emsg, s->lineno, (int)s->col + 1, s->cur_line, 1);
                } else if (c == '_') {
                    if (prev_under) {
                        tok_raise_syntax(s, &rt_exc_SyntaxError, "invalid binary literal",
                                         s->lineno, (int)s->col + 1, s->cur_line, 1);
                    }
                    s->pos++;
                    s->col++;
                    prev_under = 1;
                } else {
                    break;
                }
            }
            if (digits == 0 || prev_under) {
                tok_raise_syntax(s, &rt_exc_SyntaxError, "invalid binary literal",
                                 s->lineno, (int)s->col, s->cur_line, 1);
            }
            if (!s->extra_tokens && s->pos < s->cur_line.len) {
                int nstep = 1;
                if (tok_is_ident_start(tok_peek_cp(&s->cur_line, s->pos, &nstep))) {
                    tok_raise_syntax(s, &rt_exc_SyntaxError, "invalid binary literal",
                                     s->lineno, (int)s->col, s->cur_line, 1);
                }
            }
            return tok_make_tuple(TOK_NUMBER, make_str(s->cur_line.p + start_pos, (size_t)(s->pos - start_pos)),
                                  srow, start_col, s->lineno, s->col, s->cur_line);
        }
        if (c1 == 'o' || c1 == 'O') {
            s->pos += 2;
            s->col += 2;
            int digits = 0;
            int prev_under = 0;
            while (s->pos < s->cur_line.len) {
                unsigned char c = (unsigned char)s->cur_line.p[s->pos];
                if (c >= '0' && c <= '7') {
                    s->pos++;
                    s->col++;
                    digits++;
                    prev_under = 0;
                } else if (c == '8' || c == '9') {
                    char emsg[64];
                    snprintf(emsg, sizeof emsg, "invalid digit '%c' in octal literal", (char)c);
                    tok_raise_syntax(s, &rt_exc_SyntaxError, emsg, s->lineno, (int)s->col + 1, s->cur_line, 1);
                } else if (c == '_') {
                    if (prev_under) {
                        tok_raise_syntax(s, &rt_exc_SyntaxError, "invalid octal literal",
                                         s->lineno, (int)s->col + 1, s->cur_line, 1);
                    }
                    s->pos++;
                    s->col++;
                    prev_under = 1;
                } else {
                    break;
                }
            }
            if (digits == 0 || prev_under) {
                tok_raise_syntax(s, &rt_exc_SyntaxError, "invalid octal literal",
                                 s->lineno, (int)s->col, s->cur_line, 1);
            }
            if (!s->extra_tokens && s->pos < s->cur_line.len) {
                int nstep = 1;
                if (tok_is_ident_start(tok_peek_cp(&s->cur_line, s->pos, &nstep))) {
                    tok_raise_syntax(s, &rt_exc_SyntaxError, "invalid octal literal",
                                     s->lineno, (int)s->col, s->cur_line, 1);
                }
            }
            return tok_make_tuple(TOK_NUMBER, make_str(s->cur_line.p + start_pos, (size_t)(s->pos - start_pos)),
                                  srow, start_col, s->lineno, s->col, s->cur_line);
        }
    }

    if (c0 == '.') {
        s->pos++;
        s->col++;
        (void)tok_scan_dec_digits(s);
    } else {
        (void)tok_scan_dec_digits(s);
        if (s->pos < s->cur_line.len && s->cur_line.p[s->pos] == '.') {
            s->pos++;
            s->col++;
            if (s->pos < s->cur_line.len && tok_is_ascii_digit((unsigned char)s->cur_line.p[s->pos])) {
                (void)tok_scan_dec_digits(s);
            }
        }
    }

    /* Optional exponent */
    if (s->pos < s->cur_line.len && (s->cur_line.p[s->pos] == 'e' || s->cur_line.p[s->pos] == 'E')) {
        int64_t save_pos = s->pos;
        int64_t save_col = s->col;
        s->pos++;
        s->col++;
        int had_sign = 0;
        if (s->pos < s->cur_line.len && (s->cur_line.p[s->pos] == '+' || s->cur_line.p[s->pos] == '-')) {
            had_sign = 1;
            s->pos++;
            s->col++;
        }
        if (s->pos < s->cur_line.len && tok_is_ascii_digit((unsigned char)s->cur_line.p[s->pos])) {
            (void)tok_scan_dec_digits(s);
        } else if (had_sign) {
            tok_raise_syntax(s, &rt_exc_SyntaxError, "invalid decimal literal",
                             s->lineno, (int)s->col, s->cur_line, 1);
        } else {
            s->pos = save_pos;
            s->col = save_col;
        }
    }

    /* Optional imaginary suffix */
    int is_imag = 0;
    if (s->pos < s->cur_line.len && (s->cur_line.p[s->pos] == 'j' || s->cur_line.p[s->pos] == 'J')) {
        s->pos++;
        s->col++;
        is_imag = 1;
    }
    if (!s->extra_tokens && s->pos < s->cur_line.len) {
        int nstep = 1;
        if (tok_is_ident_start(tok_peek_cp(&s->cur_line, s->pos, &nstep))) {
            tok_raise_syntax(s, &rt_exc_SyntaxError, is_imag ? "invalid imaginary literal" : "invalid decimal literal",
                             s->lineno, (int)s->col, s->cur_line, 1);
        }
    }

    return tok_make_tuple(TOK_NUMBER, make_str(s->cur_line.p + start_pos, (size_t)(s->pos - start_pos)),
                          srow, start_col, s->lineno, s->col, s->cur_line);
}

/* ---------- string prefix classification ---------- */

static int tok_is_str_prefix_char(unsigned char c)
{
    unsigned char lo = (unsigned char)(c | 32u);
    return lo == 'r' || lo == 'b' || lo == 'u' || lo == 'f' || lo == 't';
}

static int tok_check_string_prefix(rt_tok_iter *s, int64_t start_pos, int64_t start_col,
                                   int *out_raw, int *out_fstr, int *out_tstr, int *out_plen)
{
    int64_t p = start_pos;
    int64_t lim = s->cur_line.len;
    int seen_r = 0, seen_b = 0, seen_u = 0, seen_f = 0, seen_t = 0;
    int plen = 0;

    while (p < lim && plen < 3 && tok_is_str_prefix_char((unsigned char)s->cur_line.p[p])) {
        unsigned char lo = (unsigned char)((unsigned char)s->cur_line.p[p] | 32u);
        if (lo == 'r') { if (seen_r) return 0; seen_r = 1; }
        else if (lo == 'b') { if (seen_b) return 0; seen_b = 1; }
        else if (lo == 'u') { if (seen_u) return 0; seen_u = 1; }
        else if (lo == 'f') { if (seen_f) return 0; seen_f = 1; }
        else if (lo == 't') { if (seen_t) return 0; seen_t = 1; }
        p++;
        plen++;
    }
    if (plen == 0 || p >= lim) return 0;
    unsigned char q = (unsigned char)s->cur_line.p[p];
    if (q != '\'' && q != '"') return 0;

    /* Check incompatible prefix combinations (match CPython 3.15.3) */
    if (seen_b && seen_f) {
        tok_raise_syntax(s, &rt_exc_SyntaxError, "'b' and 'f' prefixes are incompatible",
                         s->lineno, (int)start_col + 1, s->cur_line, 1);
    }
    if (seen_b && seen_t) {
        tok_raise_syntax(s, &rt_exc_SyntaxError, "'b' and 't' prefixes are incompatible",
                         s->lineno, (int)start_col + 1, s->cur_line, 1);
    }
    if (seen_f && seen_t) {
        tok_raise_syntax(s, &rt_exc_SyntaxError, "'f' and 't' prefixes are incompatible",
                         s->lineno, (int)start_col + 1, s->cur_line, 1);
    }
    if (seen_u && plen > 1) {
        return 0;
    }
    if (plen > 2) return 0;

    *out_raw = seen_r;
    *out_fstr = seen_f;
    *out_tstr = seen_t;
    *out_plen = plen;
    return 1;
}

/* ---------- main token producer ---------- */

static rt_val tok_emit_pending_indent(rt_tok_iter *s)
{
    if (s->pendin > 0) {
        s->pendin--;
        if (s->extra_tokens) {
            return tok_make_tuple(TOK_INDENT, make_str(s->cur_line.p, (size_t)s->ws_byte_end),
                                  s->lineno, 0, s->lineno, s->ws_col_end, s->cur_line);
        }
        return tok_make_tuple(TOK_INDENT, RT_STR(""), s->lineno, -1, s->lineno, -1, s->cur_line);
    }
    s->pendin++;
    if (s->extra_tokens) {
        return tok_make_tuple(TOK_DEDENT, RT_STR(""), s->lineno, s->ws_col_end, s->lineno, s->ws_col_end, s->cur_line);
    }
    return tok_make_tuple(TOK_DEDENT, RT_STR(""), s->lineno, -1, s->lineno, -1, s->cur_line);
}

static rt_val tok_next_token(rt_tok_iter *s)
{
    if (s->done || s->had_error) {
        rt_fail("StopIteration", "");
    }

    for (;;) {
        TokMode *cm = tok_mode_cur(s);
        if (cm->kind == TOK_MODE_FSTRING) {
            return tok_scan_fstring_mode(s);
        }
        if (cm->kind == TOK_MODE_FORMAT_SPEC) {
            return tok_scan_format_spec_mode(s);
        }

        if (s->pendin != 0) {
            return tok_emit_pending_indent(s);
        }

        if (!s->has_line) {
            if (!tok_read_line(s)) {
                /* EOF handling */
                if (s->level > 0 || s->mode_top > 0 || s->cont_line) {
                    int err_line = s->lineno > 0 ? s->lineno : 1;
                    int err_off = s->cont_line ? (int)s->col : 0;
                    tok_raise_syntax(s, &rt_exc_SyntaxError, "unexpected EOF in multi-line statement",
                                     err_line, err_off, RT_STR(""), 0);
                }
                if (s->indent > 0) {
                    s->indent--;
                    if (s->extra_tokens) {
                        int erow = s->lineno + 1;
                        return tok_make_tuple(TOK_DEDENT, RT_STR(""), erow, 0, erow, 0, RT_STR(""));
                    }
                    return tok_make_tuple(TOK_DEDENT, RT_STR(""), s->lineno, -1, s->lineno, -1, s->last_eof_line);
                }
                s->done = 1;
                if (!s->extra_tokens && !s->any_line_read) {
                    rt_fail("StopIteration", "");
                }
                if (s->extra_tokens) {
                    int erow = s->lineno + 1;
                    return tok_make_tuple(TOK_ENDMARKER, RT_STR(""), erow, 0, erow, 0, RT_STR(""));
                }
                return tok_make_tuple(TOK_ENDMARKER, RT_STR(""), s->lineno, -1, s->lineno, -1, s->last_eof_line);
            }
        }

        /* Beginning of logical line: indentation & blank/comment lines */
        if (s->atbol && s->level == 0 && !s->cont_line) {
            int icol = 0;
            int ialtcol = 0;
            while (s->pos < s->cur_line.len) {
                unsigned char c = (unsigned char)s->cur_line.p[s->pos];
                if (c == ' ') {
                    icol++;
                    ialtcol++;
                    s->pos++;
                    s->col++;
                } else if (c == '\t') {
                    icol = (icol / TOK_TABSIZE + 1) * TOK_TABSIZE;
                    ialtcol++;
                    s->pos++;
                    s->col++;
                } else if (c == '\f') {
                    icol = 0;
                    ialtcol = 0;
                    s->pos++;
                    s->col++;
                } else {
                    break;
                }
            }
            s->ws_byte_end = s->pos;
            s->ws_col_end = s->col;

            if (s->pos >= s->cur_line.len) {
                int64_t scol = s->col;
                rt_str lstr = s->cur_line;
                s->has_line = 0;
                s->last_eof_line = RT_STR("");
                if (s->extra_tokens) {
                    return tok_make_tuple(TOK_NL, RT_STR(""), s->lineno, scol, s->lineno, scol + 1, lstr);
                }
                continue;
            }

            unsigned char c = (unsigned char)s->cur_line.p[s->pos];
            if (c == '#') {
                s->blank_line = 1;
                s->last_eof_line = RT_STR("");
                if (s->extra_tokens) {
                    int64_t cstart_pos = s->pos;
                    int64_t cstart_col = s->col;
                    while (s->pos < s->cur_line.len && s->cur_line.p[s->pos] != '\n' && s->cur_line.p[s->pos] != '\r') {
                        int step = 1;
                        (void)tok_peek_cp(&s->cur_line, s->pos, &step);
                        s->pos += step;
                        s->col++;
                    }
                    s->atbol = 0; /* let the trailing EOL emit NL */
                    return tok_make_tuple(TOK_COMMENT, make_str(s->cur_line.p + cstart_pos, (size_t)(s->pos - cstart_pos)),
                                          s->lineno, cstart_col, s->lineno, s->col, s->cur_line);
                }
                s->has_line = 0;
                continue;
            }
            if (c == '\r' || c == '\n') {
                int64_t nl_pos = s->pos;
                int64_t scol = s->col;
                int64_t ecol = scol + 1;
                if (c == '\r') {
                    s->pos++;
                    s->col++;
                    if (s->pos < s->cur_line.len && s->cur_line.p[s->pos] == '\n') {
                        s->pos++;
                        s->col++;
                        ecol = scol + 2;
                    } else {
                        ecol = scol + 2;
                    }
                } else {
                    s->pos++;
                    s->col++;
                }
                rt_str nl_str = make_str(s->cur_line.p + nl_pos, (size_t)(s->pos - nl_pos));
                rt_str lstr = s->cur_line;
                s->has_line = 0;
                s->last_eof_line = RT_STR("");
                if (s->extra_tokens) {
                    return tok_make_tuple(TOK_NL, nl_str, s->lineno, scol, s->lineno, ecol, lstr);
                }
                continue;
            }
            if (c == '\\') {
                /* Line continuation on an otherwise blank line */
                s->pos++;
                s->col++;
                if (s->pos >= s->cur_line.len) {
                    tok_raise_syntax(s, &rt_exc_SyntaxError, "unexpected EOF in multi-line statement",
                                     s->lineno, (int)s->col, RT_STR(""), 0);
                }
                unsigned char nc = (unsigned char)s->cur_line.p[s->pos];
                if (nc == '\r') {
                    s->pos++;
                    s->col++;
                    if (s->pos < s->cur_line.len && s->cur_line.p[s->pos] == '\n') {
                        s->pos++;
                        s->col++;
                    }
                } else if (nc == '\n') {
                    s->pos++;
                    s->col++;
                } else {
                    tok_raise_syntax(s, &rt_exc_SyntaxError, "unexpected character after line continuation character",
                                     s->lineno, (int)s->col + 1, s->cur_line, 1);
                }
                if (s->pos < s->cur_line.len) {
                    tok_raise_syntax(s, &rt_exc_SyntaxError, "unexpected character after line continuation character",
                                     s->lineno, (int)s->col + 1, s->cur_line, 1);
                }
                s->has_line = 0;
                s->cont_line = 1;
                s->atbol = 0;
                s->blank_line = 1;
                continue;
            }

            /* Real code starts on this line: compute INDENT / DEDENT */
            s->atbol = 0;
            s->blank_line = 0;
            s->last_eof_line = s->cur_line;

            if (icol == s->indstack[s->indent]) {
                if (ialtcol != s->altindstack[s->indent]) {
                    tok_raise_syntax(s, &rt_exc_TabError, "inconsistent use of tabs and spaces in indentation",
                                     s->lineno, (int)tok_strip_eol(s->cur_line).len + 1, s->cur_line, 1);
                }
            } else if (icol > s->indstack[s->indent]) {
                if (s->indent + 1 >= TOK_MAXINDENT) {
                    tok_raise_syntax(s, &rt_exc_IndentationError, "too many levels of indentation",
                                     s->lineno, (int)s->col + 1, s->cur_line, 1);
                }
                if (ialtcol <= s->altindstack[s->indent]) {
                    tok_raise_syntax(s, &rt_exc_TabError, "inconsistent use of tabs and spaces in indentation",
                                     s->lineno, (int)tok_strip_eol(s->cur_line).len + 1, s->cur_line, 1);
                }
                s->indent++;
                s->indstack[s->indent] = icol;
                s->altindstack[s->indent] = ialtcol;
                s->pendin++;
            } else {
                while (s->indent > 0 && icol < s->indstack[s->indent]) {
                    s->indent--;
                    s->pendin--;
                }
                if (icol != s->indstack[s->indent]) {
                    tok_raise_syntax(s, &rt_exc_IndentationError, "unindent does not match any outer indentation level",
                                     s->lineno, (int)tok_strip_eol(s->cur_line).len + 1, s->cur_line, 1);
                }
                if (ialtcol != s->altindstack[s->indent]) {
                    tok_raise_syntax(s, &rt_exc_TabError, "inconsistent use of tabs and spaces in indentation",
                                     s->lineno, (int)tok_strip_eol(s->cur_line).len + 1, s->cur_line, 1);
                }
            }

            if (s->pendin != 0) {
                return tok_emit_pending_indent(s);
            }
        }

        /* Skip horizontal whitespace */
        while (s->pos < s->cur_line.len) {
            unsigned char c = (unsigned char)s->cur_line.p[s->pos];
            if (c == ' ' || c == '\t' || c == '\f') {
                s->pos++;
                s->col++;
            } else {
                break;
            }
        }

        /* End of physical line (without newline char, e.g. last line before EOF) */
        if (s->pos >= s->cur_line.len) {
            int64_t scol = s->col;
            rt_str lstr = s->cur_line;
            s->has_line = 0;
            s->cont_line = 0;
            if (s->level > 0 || s->blank_line) {
                s->atbol = (s->level == 0) ? 1 : 0;
                if (s->extra_tokens) {
                    return tok_make_tuple(TOK_NL, RT_STR(""), s->lineno, scol, s->lineno, scol + 1, lstr);
                }
                continue;
            }
            s->atbol = 1;
            s->blank_line = 1;
            s->last_eof_line = lstr;
            if (s->extra_tokens) {
                return tok_make_tuple(TOK_NEWLINE, RT_STR(""), s->lineno, scol, s->lineno, scol + 1, lstr);
            }
            return tok_make_tuple(TOK_NEWLINE, RT_STR(""), s->lineno, scol, s->lineno, scol, lstr);
        }

        unsigned char c = (unsigned char)s->cur_line.p[s->pos];

        /* Comment */
        if (c == '#') {
            int64_t cstart_pos = s->pos;
            int64_t cstart_col = s->col;
            while (s->pos < s->cur_line.len && s->cur_line.p[s->pos] != '\n' && s->cur_line.p[s->pos] != '\r') {
                int step = 1;
                (void)tok_peek_cp(&s->cur_line, s->pos, &step);
                s->pos += step;
                s->col++;
            }
            if (s->extra_tokens) {
                return tok_make_tuple(TOK_COMMENT, make_str(s->cur_line.p + cstart_pos, (size_t)(s->pos - cstart_pos)),
                                      s->lineno, cstart_col, s->lineno, s->col, s->cur_line);
            }
            continue;
        }

        /* Explicit line continuation */
        if (c == '\\') {
            s->pos++;
            s->col++;
            if (s->pos >= s->cur_line.len) {
                tok_raise_syntax(s, &rt_exc_SyntaxError, "unexpected EOF in multi-line statement",
                                 s->lineno, (int)s->col + 1, RT_STR(""), 0);
            }
            unsigned char nc = (unsigned char)s->cur_line.p[s->pos];
            if (nc == '\r') {
                s->pos++;
                s->col++;
                if (s->pos < s->cur_line.len && s->cur_line.p[s->pos] == '\n') {
                    s->pos++;
                    s->col++;
                }
            } else if (nc == '\n') {
                s->pos++;
                s->col++;
            } else {
                tok_raise_syntax(s, &rt_exc_SyntaxError, "unexpected character after line continuation character",
                                 s->lineno, (int)tok_strip_eol(s->cur_line).len + 1, s->cur_line, 1);
            }
            if (s->pos < s->cur_line.len) {
                tok_raise_syntax(s, &rt_exc_SyntaxError, "unexpected character after line continuation character",
                                 s->lineno, (int)tok_strip_eol(s->cur_line).len + 1, s->cur_line, 1);
            }
            s->has_line = 0;
            s->cont_line = 1;
            continue;
        }

        /* Newline (\r\n, \n, \r) */
        if (c == '\r' || c == '\n') {
            int64_t nl_pos = s->pos;
            int64_t scol = s->col;
            int is_cr = (c == '\r');
            int64_t ecol_extra = scol + 1;
            if (is_cr) {
                s->pos++;
                s->col++;
                if (s->pos < s->cur_line.len && s->cur_line.p[s->pos] == '\n') {
                    s->pos++;
                    s->col++;
                }
                ecol_extra = scol + 2;
            } else {
                s->pos++;
                s->col++;
            }
            rt_str nl_str = make_str(s->cur_line.p + nl_pos, (size_t)(s->pos - nl_pos));
            rt_str lstr = s->cur_line;
            s->has_line = 0;
            s->cont_line = 0;
            if (s->level > 0 || s->blank_line) {
                s->atbol = (s->level == 0) ? 1 : 0;
                if (s->extra_tokens) {
                    return tok_make_tuple(TOK_NL, nl_str, s->lineno, scol, s->lineno, ecol_extra, lstr);
                }
                continue;
            }
            s->atbol = 1;
            s->blank_line = 1;
            s->last_eof_line = lstr;
            if (s->extra_tokens) {
                return tok_make_tuple(TOK_NEWLINE, nl_str, s->lineno, scol, s->lineno, ecol_extra, lstr);
            }
            if (is_cr) {
                return tok_make_tuple(TOK_NEWLINE, RT_STR("\r"), s->lineno, scol, s->lineno, scol + 1, lstr);
            }
            return tok_make_tuple(TOK_NEWLINE, RT_STR(""), s->lineno, scol, s->lineno, scol, lstr);
        }

        /* From here on we have a real code token on this logical line */
        s->cont_line = 0;
        s->blank_line = 0;
        s->last_eof_line = s->cur_line;

        /* String literal without prefix */
        if (c == '\'' || c == '"') {
            int64_t spos = s->pos;
            int64_t scol = s->col;
            int qsize = (s->pos + 2 < s->cur_line.len &&
                         (unsigned char)s->cur_line.p[s->pos + 1] == c &&
                         (unsigned char)s->cur_line.p[s->pos + 2] == c) ? 3 : 1;
            return tok_scan_string(s, spos, scol, (int)c, qsize);
        }

        /* Number literal: [0-9] or .[0-9] */
        if (tok_is_ascii_digit(c) || (c == '.' && s->pos + 1 < s->cur_line.len && tok_is_ascii_digit((unsigned char)s->cur_line.p[s->pos + 1]))) {
            return tok_scan_number(s);
        }

        /* Identifier or prefixed string / f-string / t-string */
        int step = 1;
        uint32_t cp = tok_peek_cp(&s->cur_line, s->pos, &step);
        if (tok_is_ident_start(cp)) {
            int64_t start_pos = s->pos;
            int64_t start_col = s->col;
            int raw = 0, is_fstr = 0, is_tstr = 0, plen = 0;
            if (cp < 0x80u && tok_check_string_prefix(s, start_pos, start_col, &raw, &is_fstr, &is_tstr, &plen)) {
                s->pos += plen;
                s->col += plen;
                unsigned char q = (unsigned char)s->cur_line.p[s->pos];
                int qsize = (s->pos + 2 < s->cur_line.len &&
                             (unsigned char)s->cur_line.p[s->pos + 1] == q &&
                             (unsigned char)s->cur_line.p[s->pos + 2] == q) ? 3 : 1;
                if (is_fstr || is_tstr) {
                    int srow = s->lineno;
                    rt_str start_text = s->cur_line;
                    s->pos += qsize;
                    s->col += qsize;
                    TokMode *fm = tok_mode_push(s, TOK_MODE_FSTRING);
                    fm->quote = (int)q;
                    fm->quote_size = qsize;
                    fm->raw = raw;
                    fm->is_tstring = is_tstr;
                    fm->start_line = srow;
                    fm->start_col = (int)start_col + 1;
                    fm->start_text = start_text;
                    return tok_make_tuple(is_tstr ? TOK_TSTRING_START : TOK_FSTRING_START,
                                          make_str(s->cur_line.p + start_pos, (size_t)(plen + qsize)),
                                          srow, start_col, s->lineno, s->col, s->cur_line);
                }
                return tok_scan_string(s, start_pos, start_col, (int)q, qsize);
            }
            /* Regular NAME */
            s->pos += step;
            s->col++;
            while (s->pos < s->cur_line.len) {
                int nstep = 1;
                uint32_t ncp = tok_peek_cp(&s->cur_line, s->pos, &nstep);
                if (!tok_is_ident_cont(ncp)) break;
                s->pos += nstep;
                s->col++;
            }
            return tok_make_tuple(TOK_NAME, make_str(s->cur_line.p + start_pos, (size_t)(s->pos - start_pos)),
                                  s->lineno, start_col, s->lineno, s->col, s->cur_line);
        }

        /* Operators and delimiters */
        int srow = s->lineno;
        int64_t start_pos = s->pos;
        int64_t start_col = s->col;
        int exact_type = TOK_OP;
        int tok_bytes = step;
        int tok_cols = 1;

        if (cp < 0x80u) {
            if (s->pos + 2 < s->cur_line.len) {
                int t3 = tok_three_char((unsigned char)s->cur_line.p[s->pos],
                                        (unsigned char)s->cur_line.p[s->pos + 1],
                                        (unsigned char)s->cur_line.p[s->pos + 2]);
                if (t3 != TOK_OP) {
                    exact_type = t3;
                    tok_bytes = 3;
                    tok_cols = 3;
                }
            }
            if (exact_type == TOK_OP && s->pos + 1 < s->cur_line.len) {
                int t2 = tok_two_char((unsigned char)s->cur_line.p[s->pos],
                                      (unsigned char)s->cur_line.p[s->pos + 1]);
                if (t2 != TOK_OP) {
                    exact_type = t2;
                    tok_bytes = 2;
                    tok_cols = 2;
                }
            }
            if (exact_type == TOK_OP) {
                exact_type = tok_one_char(c);
                tok_bytes = 1;
                tok_cols = 1;
            }
        }

        s->pos += tok_bytes;
        s->col += tok_cols;

        /* Track bracket nesting and f-string expression / format-spec transitions */
        if (exact_type == TOK_LPAR || exact_type == TOK_LSQB) {
            s->level++;
            if (cm->kind == TOK_MODE_EXPR) cm->paren++;
        } else if (exact_type == TOK_RPAR || exact_type == TOK_RSQB) {
            if (s->level > 0) s->level--;
            if (cm->kind == TOK_MODE_EXPR && cm->paren > 0) cm->paren--;
        } else if (exact_type == TOK_LBRACE) {
            s->level++;
            if (cm->kind == TOK_MODE_EXPR) cm->curly++;
        } else if (exact_type == TOK_RBRACE) {
            if (s->level > 0) s->level--;
            if (cm->kind == TOK_MODE_EXPR) {
                cm->curly--;
                if (cm->curly <= 0) tok_mode_pop(s);
            }
        } else if (exact_type == TOK_COLON) {
            if (cm->kind == TOK_MODE_EXPR && cm->curly == 1 && cm->paren == 0) {
                TokMode parent = *cm;
                TokMode *sm = tok_mode_push(s, TOK_MODE_FORMAT_SPEC);
                sm->quote = parent.quote;
                sm->quote_size = parent.quote_size;
                sm->raw = parent.raw;
                sm->is_tstring = parent.is_tstring;
                sm->start_line = parent.start_line;
                sm->start_col = parent.start_col;
                sm->start_text = parent.start_text;
                sm->emitted_mid = 0;
            }
        }

        int out_type = s->extra_tokens ? TOK_OP : exact_type;
        return tok_make_tuple(out_type, make_str(s->cur_line.p + start_pos, (size_t)tok_bytes),
                              srow, start_col, s->lineno, s->col, s->cur_line);
    }
}

/* ---------- TokenizerIter Python class binding ---------- */

static rt_class tok_iter_class;

static rt_tok_iter *tok_self(rt_val *a, int64_t n, const char *meth)
{
    if (n < 1 || !rt_val_is_obj(a[0]) || !rt_class_is_subclass(rt_val_obj_ptr(a[0])->cls, &tok_iter_class)) {
        rt_fail_fmt("TypeError", "descriptor '%s' requires a '_tokenize.TokenizerIter' object", meth);
    }
    return (rt_tok_iter *)rt_val_obj_ptr(a[0]);
}

static rt_val tok_init(rt_val *a, int64_t n)
{
    /* rt_sig: nparams=2 (self, source posonly), nkwonly=2 (encoding, extra_tokens) */
    (void)n;
    rt_tok_iter *s = tok_self(a, 1, "__init__");
    s->readline = a[1];
    s->has_encoding = 0;
    s->encoding_val = rt_val_none();
    if (!rt_val_is_dummy(a[2]) && !rt_val_is_none(a[2])) {
        if (!rt_val_is_str(a[2])) {
            rt_fail_fmt("TypeError", "TokenizerIter() argument 'encoding' must be str or None, not %s", tag_name(a[2]));
        }
        s->has_encoding = 1;
        s->encoding_val = a[2];
    }
    s->extra_tokens = (!rt_val_is_dummy(a[3])) ? (rt_val_truthy(a[3]) ? 1 : 0) : 0;
    s->done = 0;
    s->eof_reached = 0;
    s->has_line = 0;
    s->any_line_read = 0;
    s->lineno = 0;
    s->cur_line = RT_STR("");
    s->last_eof_line = RT_STR("");
    s->pos = 0;
    s->col = 0;
    s->atbol = 1;
    s->cont_line = 0;
    s->blank_line = 1;
    s->level = 0;
    s->indent = 0;
    s->indstack[0] = 0;
    s->altindstack[0] = 0;
    s->pendin = 0;
    s->ws_byte_end = 0;
    s->ws_col_end = 0;
    s->had_error = 0;
    s->mode_top = 0;
    memset(&s->modes[0], 0, sizeof s->modes[0]);
    s->modes[0].kind = TOK_MODE_REGULAR;
    return rt_val_none();
}

static rt_val tok_iter(rt_val *a, int64_t n)
{
    if (n != 1) rt_fail("TypeError", "__iter__() takes no arguments");
    (void)tok_self(a, n, "__iter__");
    return a[0];
}

static rt_val tok_next(rt_val *a, int64_t n)
{
    if (n != 1) rt_fail("TypeError", "__next__() takes no arguments");
    rt_tok_iter *s = tok_self(a, n, "__next__");
    return tok_next_token(s);
}

static const char *const tok_init_pnames[] = { "self", "source", "encoding", "extra_tokens" };
static const uint8_t tok_init_kwdef[2] = { 1, 1 };
static const rt_sig tok_init_sig = { .nposonly = 2, .nkwonly = 2, .varargs = 0, .varkw = 0, .kwhasdef = tok_init_kwdef };
static rt_func tokf_init = {
    .fn = tok_init, .name = "TokenizerIter.__init__", .nparams = 2, .pnames = tok_init_pnames, .sig = &tok_init_sig
};
static rt_func tokf_iter = { .fn = tok_iter, .name = "TokenizerIter.__iter__", .nparams = -1 };
static rt_func tokf_next = { .fn = tok_next, .name = "TokenizerIter.__next__", .nparams = -1 };

#define TOK_SLOT(label, fobj) RT_SLOT_FN(label, fobj)
static rt_slot tok_iter_slots[] = {
    TOK_SLOT("__init__", tokf_init),
    TOK_SLOT("__iter__", tokf_iter),
    TOK_SLOT("__next__", tokf_next),
};
#undef TOK_SLOT

static rt_class tok_iter_class = {
    .name = "TokenizerIter", .slots = tok_iter_slots, .nslots = 3, .size = sizeof(rt_tok_iter)
};

static void nm_build__tokenize(rt_obj *m)
{
    nm_set(m, "TokenizerIter", rt_val_class(&tok_iter_class));
}

void rt_reg_mod__tokenize(void) { rt_native_register("_tokenize", nm_build__tokenize); }
