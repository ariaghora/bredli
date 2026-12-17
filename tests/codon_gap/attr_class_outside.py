# codon_gap: add a class attribute from outside the class, read through class and instance
class Config:
    pass


Config.debug = True
Config.level = 3
c = Config()
print(Config.debug, Config.level)
print(c.debug, c.level)
Config.level = 4
print(c.level)
