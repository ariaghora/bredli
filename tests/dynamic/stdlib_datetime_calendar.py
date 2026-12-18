# Unmodified CPython 3.15.3 datetime (_pydatetime -> _strptime -> calendar) and calendar.
import datetime
import calendar

d = datetime.date(2026, 12, 19)
print(d.isoformat(), d.weekday(), calendar.day_name[d.weekday()], calendar.month_name[d.month])
dt = datetime.datetime.strptime("2026-12-19 03:30", "%Y-%m-%d %H:%M")
print(dt.year, dt.month, dt.day, dt.hour, dt.minute)
print(calendar.isleap(2024), calendar.isleap(2026), calendar.monthrange(2026, 12))
