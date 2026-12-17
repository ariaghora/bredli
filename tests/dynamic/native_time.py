import time

g = time.gmtime(0)
print('repr:', repr(g))
print('is_tuple:', isinstance(g, tuple), 'len:', len(g), 'eq:', g == (1970, 1, 1, 0, 0, 0, 3, 1, 0))
print('fields:', g.tm_year, g.tm_mon, g.tm_mday, g.tm_hour, g.tm_min, g.tm_sec, g.tm_wday, g.tm_yday, g.tm_isdst)
print('tz:', g.tm_zone, g.tm_gmtoff)
print('index/slice:', g[0], g[-1], g[:6], list(g))

print('asctime:', time.asctime(g))
print('strftime:', time.strftime('%Y-%m-%d %H:%M:%S', g))
parsed = time.strptime('2026-12-17 08:30:45', '%Y-%m-%d %H:%M:%S')
print('strptime:', parsed[:6], parsed.tm_wday, parsed.tm_yday)

lt = time.localtime(1000000000)
print('mktime rt:', int(time.mktime(lt)) == 1000000000)
print('ctime0:', time.ctime(0))
print('tzinfo:', time.timezone, time.altzone, time.daylight, time.tzname)

m0 = time.monotonic_ns()
p0 = time.perf_counter_ns()
c0 = time.process_time_ns()
time.sleep(0)
m1 = time.monotonic_ns()
p1 = time.perf_counter_ns()
c1 = time.process_time_ns()
print('clocks:', m1 >= m0, p1 >= p0, c1 >= c0, time.time() > 0, time.time_ns() > 0, time.monotonic() >= 0)
info = time.get_clock_info('monotonic')
print('clock_info:', info.monotonic, info.adjustable, info.resolution > 0)
