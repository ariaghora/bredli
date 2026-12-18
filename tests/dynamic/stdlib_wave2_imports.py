# Unmodified CPython 3.15.3 stdlib imports unblocked by Wave 2 fixes.
import pickle
import urllib.parse
import email.message
import concurrent.futures

# pickle (0-arg dir() at Lib/pickle.py:189)
data = pickle.dumps({"k": [1, 2, 3], "ok": True})
print("pickle:", pickle.loads(data), "PROTO" in pickle.__all__)

# urllib.parse (sentinel(..., repr=...) at Lib/urllib/parse.py:280)
parsed = urllib.parse.urlparse("https://example.com:8080/a/b?x=1#frag")
print("urlparse:", parsed.scheme, parsed.hostname, parsed.port, parsed.path, parsed.query)

# email.message (import inside class body at Lib/email/message.py:986)
msg = email.message.Message()
msg["Subject"] = "hello"
msg.set_payload("world")
print("email:", msg["Subject"], msg.get_payload(), len(list(msg.walk())))

# concurrent.futures (PEP 810 lazy from + dead `if _interpreters:` pruning)
f = concurrent.futures.Future()
f.set_result(99)
print("futures:", f.result(), concurrent.futures.FIRST_COMPLETED)
