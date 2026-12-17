# expect-error: it is a C module in CPython
# The fallback of a try/except ImportError runs the except branch only for a CPython Lib module, whose handler is the
# pure-Python twin of the C module. In the program's own files python3 has the C module, so the try body would succeed
# and the except branch would print something else: that stays a compile error.
try:
    import _json
except ImportError:
    print("no _json")
else:
    print("_json")
