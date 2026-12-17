# dict[str, Union[int, str]] and dict[str, Optional[...]] built in loops and updated in place
from typing import Optional, Union

record: dict[str, Union[int, str]] = {}
for k in ["id", "name", "age"]:
    if k == "name":
        record[k] = "Ann"
    else:
        record[k] = len(k)
print(record)
record["age"] = "unknown"
record["id"] = 99
print(record, record["id"], record["name"])
opt: dict[str, Optional[str]] = {"a": None}
opt["b"] = "bee"
opt["a"] = "ay"
opt["c"] = None
print(opt, len(opt))
for k in opt:
    v = opt[k]
    if v is None:
        print(k, "none")
    else:
        print(k, v.upper())
