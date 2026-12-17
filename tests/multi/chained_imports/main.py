# multi-file: imports inside imported modules run once in dependency order
print("start")
import first
import second
print("end", first.F, second.G, first.from_second())
