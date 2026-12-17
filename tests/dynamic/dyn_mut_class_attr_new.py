class Config:
    pass


Config.debug = True
Config.level = 3
c = Config()
print(Config.debug, c.debug, c.level)
c.level = 99
print(c.level, Config.level)
Config.level = 4
d = Config()
print(c.level, d.level)
del c.level
print(c.level)
