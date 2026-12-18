import _tokenize
import io
import token
import tokenize


def tok_raw(src, encoding=None, extra_tokens=True):
    if encoding is None:
        it = _tokenize.TokenizerIter(io.StringIO(src).readline, extra_tokens=extra_tokens)
    else:
        it = _tokenize.TokenizerIter(io.BytesIO(src).readline, encoding=encoding, extra_tokens=extra_tokens)
    return list(it)


# 1. Core _tokenize.TokenizerIter parity (extra_tokens=True and False)
cases = [
    ("empty", ""),
    ("only_nl", "\n"),
    ("only_ws_nl", "   \n"),
    ("comment_nl", "# hello\n"),
    ("comment_eof", "# hello"),
    ("simple_nl", "x = 1 + 2\n"),
    ("simple_eof", "x = 1"),
    ("crlf", "a = 1\r\nb = 2\r\n"),
    ("indent_nested", "if a:\n    if b:\n        x = 1\n    y = 2\nz = 3\n"),
    ("indent_eof", "if a:\n    x = 1"),
    ("indent_comments", "if a:\n    # c1\n\n    x = 1\n# c2\n"),
    ("parens_join", "x = (\n    1 +\n    # mid\n    [2, 3]\n)\n"),
    ("backslash_mid", "x = 1 + \\\n    2\n"),
    ("backslash_bol", "\\\nx = 1\n"),
    ("ops", "... .. := **= //= <<= >>= -> != ! @ @= == <= >= << >> ** // += -= *= /= %= &= |= ^= ~ ^ & | < > = + - * / % , : ; . ( ) [ ] { }\n"),
    ("unknown_ops", "a $ ? b\n"),
    ("nums", "0 00_0 1_000 0x1a_F 0x_1 0o7_7 0b10_1 1. .5 1.5e-2 1e+3 1j 1.5j 1e2J\n"),
    ("strings", "'a' \"b\" '''c\nd''' \"\"\"e\nf\"\"\" r'\\n' b'x' rb'y' BR'z' u'w' 'a\\\nb'\n"),
    ("fstrings_basic", "f'hi {x + 1!r:10} {{}} end' f'' f'{{' f'}}' f'{x=}' f'{x = !s:>5}'\n"),
    ("fstrings_spec", "f'{x:}' f'{x:{w}}' f'{x:{w}.{p}f}' f'{x: {w}}' f'{x:{a}{b}}' f'''{x:\n10}'''\n"),
    ("fstrings_nested", 'f"{f\'{1}\'}" f"{f"{2}"}" f"{ {1: 2} }" f"{a[1:2]}" f"{(lambda x: x)(1)}"\n'),
    ("fstrings_multi", "f'''a\n{b}\nc''' f'a\\\nb{x}' f'abc\\N{GREEK SMALL LETTER ALPHA}def' rf'\\N{x}'\n"),
    ("fstrings_comment", "f'{(\n1 +\n# c\n2\n)}'\n"),
    ("tstrings", "t'hi {x!r:10} {{}}' t'' rt'\\n{y}' TR'''m\n{z}'''\n"),
    ("unicode_id", "αβ = '😀' + π_2\n"),
    ("semi", "a = 1; b = 2\n"),
]

for name, src in cases:
    print(name, "T:", tok_raw(src, extra_tokens=True))
    print(name, "F:", tok_raw(src, extra_tokens=False))

print("nums_adjacent_T:", tok_raw("1e 1._2 1a 0x1g\n", extra_tokens=True))
for bad_adj in ["1e\n", "1._2\n", "0x1g\n", "1j_a\n"]:
    try:
        tok_raw(bad_adj, extra_tokens=False)
        print("nums_adj_F", repr(bad_adj), "UNEXPECTED_OK")
    except SyntaxError as e:
        print("nums_adj_F", repr(bad_adj), e.msg, e.offset)

# 2. encoding parameter with bytes readline (UTF-8 and Latin-1)
print("enc_utf8:", tok_raw("# café\nα = 1\n".encode("utf-8"), encoding="utf-8", extra_tokens=True))
print("enc_latin1:", tok_raw("# café\ncafé = 1\n".encode("latin-1"), encoding="latin-1", extra_tokens=True))

# 3. readline terminating with StopIteration vs empty string
it_lines = iter(["a = 1\n", "b = 2\n"])
print("stop_iter:", list(_tokenize.TokenizerIter(lambda: next(it_lines), extra_tokens=True)))
it_cr_t = iter(["a = 1\r", "b = 2\r"])
print("cr T:", list(_tokenize.TokenizerIter(lambda: next(it_cr_t), extra_tokens=True)))
it_cr_f = iter(["a = 1\r", "b = 2\r"])
print("cr F:", list(_tokenize.TokenizerIter(lambda: next(it_cr_f), extra_tokens=False)))

# 4. _tokenize error cases (type, msg, lineno, offset)
err_cases = [
    ("unterm_str_nl", "'hello\n"),
    ("unterm_str_eof", "'hello"),
    ("unterm_triple", '"""hello\nworld'),
    ("unterm_fstr_nl", 'f"hello\n'),
    ("unterm_triple_fstr", 'f"""hello\n'),
    ("unterm_tstr_nl", 't"hello\n'),
    ("lone_rbrace_f", 'f"a } b"\n'),
    ("lone_rbrace_t", 't"a } b"\n'),
    ("bad_dedent", "if True:\n    x = 1\n  y = 2\n"),
    ("tab_err", "if True:\n        x = 1\n\ty = 2\n"),
    ("unclosed_paren", "x = (\n1\n"),
    ("bad_bs", "x = \\ 1\n"),
    ("bad_bs_eof", "x = \\"),
    ("bad_hex", "0x\n"),
    ("bad_bin_digit", "0b2\n"),
    ("bad_oct_digit", "0o8\n"),
    ("bad_dec_under", "1_\n"),
    ("bad_dec_exp", "1e+\n"),
    ("bad_prefix_bf", "fb'a'\n"),
    ("null_byte", "x = \x00\n"),
]
for name, bad in err_cases:
    try:
        tok_raw(bad, extra_tokens=True)
        print("err", name, "UNEXPECTED_OK")
    except Exception as e:
        print("err", name, type(e).__name__, e.msg, e.lineno, e.offset)

# 5. Constructor & argument validation
try:
    _tokenize.TokenizerIter(source=io.StringIO("x=1").readline)
    print("kw_source UNEXPECTED_OK")
except TypeError:
    print("kw_source TypeError")

try:
    list(_tokenize.TokenizerIter("not callable"))
    print("non_callable UNEXPECTED_OK")
except TypeError:
    print("non_callable TypeError")

try:
    list(_tokenize.TokenizerIter(io.BytesIO(b"x=1\n").readline))
    print("bytes_no_enc UNEXPECTED_OK")
except TypeError:
    print("bytes_no_enc TypeError")

try:
    list(_tokenize.TokenizerIter(io.StringIO("x=1\n").readline, encoding="utf-8"))
    print("str_with_enc UNEXPECTED_OK")
except TypeError:
    print("str_with_enc TypeError")

# 6. Unmodified CPython Lib/tokenize.py: generate_tokens, tokenize, detect_encoding, untokenize, TokenInfo
sample = '''# -*- coding: utf-8 -*-
def compute(x, y=1):
    """Multi-line
    docstring."""
    msg = f"val={x!r:>5} {{ok}}"
    total = (
        x +
        # keep comment
        y * 2
    )
    z = total + \\
        3
    return msg, z
'''

gen_toks = list(tokenize.generate_tokens(io.StringIO(sample).readline))
print("gen_len:", len(gen_toks))
print("gen_first:", repr(gen_toks[0]))
print("gen_last:", repr(gen_toks[-1]))
print("exact_types:", [(t.string, token.tok_name[t.exact_type]) for t in gen_toks if t.type == tokenize.OP])

byte_toks = list(tokenize.tokenize(io.BytesIO(sample.encode("utf-8")).readline))
print("byte_len:", len(byte_toks), "enc:", repr(byte_toks[0]))

rt_bytes = tokenize.untokenize(byte_toks)
rt_src = rt_bytes.decode("utf-8")
rt_toks = list(tokenize.generate_tokens(io.StringIO(rt_src).readline))
print("untokenize_roundtrip:", [(t.type, t.string) for t in gen_toks] == [(t.type, t.string) for t in rt_toks])

# detect_encoding: UTF-8 BOM, latin-1 cookie, default utf-8, unknown encoding
enc_bom, lines_bom = tokenize.detect_encoding(io.BytesIO(b"\xef\xbb\xbfx = 1\n").readline)
print("detect_bom:", enc_bom, lines_bom)

enc_lat, lines_lat = tokenize.detect_encoding(io.BytesIO(b"# coding: latin-1\ncaf\xe9 = 1\n").readline)
print("detect_latin1:", enc_lat, lines_lat)
lat_toks = list(tokenize.tokenize(io.BytesIO(b"# coding: latin-1\ncaf\xe9 = 1\n").readline))
print("tok_latin1:", [(t.type, t.string) for t in lat_toks])

enc_def, lines_def = tokenize.detect_encoding(io.BytesIO(b"x = 1\n").readline)
print("detect_default:", enc_def, lines_def)

try:
    tokenize.detect_encoding(io.BytesIO(b"# coding: no-such-codec-xyz\nx = 1\n").readline)
    print("detect_bad UNEXPECTED_OK")
except SyntaxError as e:
    print("detect_bad:", type(e).__name__, str(e))

# tokenize.py error conversion: SyntaxError -> TokenError, IndentationError / TabError preserved
for label, bad in [
    ("tok_unterm_str", '"unterm\n'),
    ("tok_unterm_triple", '"""unterm\nline2'),
    ("tok_unclosed_paren", "x = (\n1\n"),
    ("tok_bad_dedent", "if True:\n    x = 1\n  y = 2\n"),
    ("tok_tab_err", "if True:\n        x = 1\n\ty = 2\n"),
]:
    try:
        list(tokenize.generate_tokens(io.StringIO(bad).readline))
        print(label, "UNEXPECTED_OK")
    except Exception as e:
        print(label, type(e).__name__, e.args)
