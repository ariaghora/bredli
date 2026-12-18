# Unmodified CPython 3.15.3 urllib.parse (sentinel(..., repr=...) at Lib/urllib/parse.py:280).
import urllib.parse

parsed = urllib.parse.urlparse("https://example.com:8080/a/b?x=1&y=2#frag")
print("urlparse:", parsed.scheme, parsed.hostname, parsed.port, parsed.path, parsed.query, parsed.fragment)
print("parse_qs:", urllib.parse.parse_qs(parsed.query))
print("quote:", urllib.parse.quote("hello world/foo"))
print("unquote:", urllib.parse.unquote("hello%20world%2Ffoo"))
