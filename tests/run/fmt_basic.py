# printf-style `str % args`: the basic conversions with a tuple of arguments
name: str = "world"
count: int = 42
ratio: float = 0.125
print("hello %s" % name)
print("%d items" % count)
print("%s has %d items and ratio %f" % (name, count, ratio))
print("%i %u %d" % (7, 8, -9))
print("%o %x %X" % (64, 255, 255))
print("%e %E" % (12345.678, 0.00012))
print("%g %G %g" % (0.0001, 1e-5, 1234567.0))
print("%c%c%c" % (80, "y", 0x1F600))
print("%r and %s" % ("it's", "it's"))
print("%a" % "héllo \U0001f600")
print("100%% sure" % ())
print("%d" % True, "%s" % True, "%f" % True)
print("%d %d" % (3.99, -3.99))
print("empty: [%s]" % "")
print("" % ())
print("no specs" % ())
