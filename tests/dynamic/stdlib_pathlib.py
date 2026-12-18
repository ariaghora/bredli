from pathlib import Path, PurePosixPath

p = PurePosixPath("/usr/local") / "bin" / "python.tar.gz"
print("pure:", str(p), p.name, p.stem, p.suffix, p.suffixes, p.parts)
print("parent:", str(p.parent), [str(x) for x in p.parents])
print("with:", str(p.with_name("canopy.bin")), str(p.with_suffix(".zip")), str(p.with_stem("py")))
print("match:", p.match("*.gz"), p.match("bin/*.gz"), p.match("/etc/*"))
print("rel:", str(p.relative_to("/usr/local")), p.is_absolute(), PurePosixPath("a/b").is_absolute())

base = Path("canopy_pathlib_tmp")
base.mkdir(parents=True, exist_ok=True)
sub = base / "sub"
sub.mkdir()
f1 = base / "hello.txt"
f1.write_text("hello canopy\nline 2\n", encoding="utf-8")
f2 = sub / "data.bin"
f2.write_bytes(b"\x00\x01\x02abc")
f3 = base / "other.log"
f3.write_text("log", encoding="utf-8")

print("exists/types:", base.exists(), base.is_dir(), base.is_file(), f1.exists(), f1.is_file(), f1.is_dir())
print("read_text:", repr(f1.read_text(encoding="utf-8")))
print("read_bytes:", f2.read_bytes())
print("iterdir:", sorted(x.name for x in base.iterdir()))
print("glob:", sorted(x.name for x in base.glob("*.txt")))
print("rglob:", sorted(x.name for x in base.rglob("*")))
print("resolve:", str(base.resolve()).endswith("canopy_pathlib_tmp"))

f1.unlink()
f2.unlink()
f3.unlink()
sub.rmdir()
base.rmdir()
print("cleaned:", base.exists())
