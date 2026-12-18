# Step 2a differential test: runtime errors raised by eval/exec/compile
for label, fn in [
    ("syntax", lambda: eval("1 + * 2")),
    ("indent", lambda: exec("if True:\n1")),
    ("nul", lambda: eval("1\x00+1")),
    ("bad_mode", lambda: compile("1", "f.py", "bogus")),
    ("eval_stmt", lambda: compile("x = 1", "f.py", "eval")),
    ("bad_globals", lambda: exec("x = 1", 123)),
    ("name_err", lambda: eval("missing_var", {})),
    ("unbound", lambda: exec("def f():\n  print(x)\n  x = 1\nf()", {})),
    ("zero_div", lambda: eval("1 // 0")),
]:
    try:
        fn()
        print(label, "OK")
    except Exception as e:
        print(label, type(e).__name__)
