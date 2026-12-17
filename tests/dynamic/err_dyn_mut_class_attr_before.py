class Config:
    pass


c = Config()
print(hasattr(c, 'debug'))
Config.debug = 1
print(c.debug)
d = Config()
print(d.level)
Config.level = 2
print('unreachable')
