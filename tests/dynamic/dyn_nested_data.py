# nested JSON-like data: dicts of lists of dicts, updates through several subscripts, comprehensions over the data
config = {
    "name": "app",
    "version": [1, 4, 2],
    "debug": False,
    "limits": {"cpu": 0.5, "mem": 512, "tags": ["a", "b"]},
    "servers": [{"host": "h1", "port": 80}, {"host": "h2", "port": 8080, "tls": True}],
    "extra": None,
}
print(config)
print(config["limits"]["tags"][1], config["servers"][1]["port"], len(config["servers"]))
config["servers"][0]["port"] += 1
config["servers"].append({"host": "h3", "port": 1})
config["limits"]["tags"] += ["c"]
for srv in config["servers"]:
    print(srv["host"], srv["port"], "tls" in srv)
    if "tls" in srv:
        print("tls", srv["tls"])
ports = [s["port"] for s in config["servers"]]
print(ports, sum(ports), sum(s["port"] for s in config["servers"]))
print([k for k in config], len(config))
print(config["limits"]["cpu"] * 4, config["version"][0] + config["version"][1] * 10)
print(config["limits"])
